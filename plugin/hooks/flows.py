"""Inspect a project’s hand-written flow map. Code can suggest places, never intent."""
from collections import defaultdict, deque
import json
import os
from pathlib import Path
import re
import tempfile
import unicodedata

import store


def names(value):
    return [value] if isinstance(value, str) else value


def unique(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"Repeated key {key!r}")
        obj[key] = value
    return obj


def validate(data):
    """Allow partial maps, but reject mistakes that would silently lose edges."""
    def require(ok, at, expected):
        if not ok:
            raise ValueError(f"{at} needs {expected}")

    def word(value):
        """Something to read. Joiners inside a word are fine, signs that turn the text around or break the line are not."""
        if not isinstance(value, str):
            return False
        kinds = [unicodedata.category(c) for c in value]
        return any(k not in ("Cf", "Zs") for k in kinds) and not {"Cc", "Cs", "Zl", "Zp"} & set(kinds) \
            and not re.search("[\u202a-\u202e\u2066-\u2069]", value)

    def fields(obj, at, *props):
        require(isinstance(obj, dict), at, "an object")
        for key in props:
            if key in obj:
                require(word(obj[key]), f"{at}.{key}", "words or ?")
        for key in ("receives", "carries"):
            if key in obj:
                items = names(obj[key])
                require(isinstance(items, list) and all(map(word, items)), f"{at}.{key}", "a name or list of names")

    def items(obj, key, ids=False):
        group = obj.get(key, {})
        require(isinstance(group, dict), key, "an object")
        for name, entry in group.items():
            require(word(name), key, "nonempty names")
            if ids:
                require("/" not in name and not name.startswith(("@", "journey:")) and name != "?",
                        name, "a simple identifier without / or reserved prefixes")
            yield name, entry

    fields(data, "flows.json")
    data.setdefault("journeys", {})
    data.setdefault("flows", {})
    for key, journey in items(data, "journeys", True):
        fields(journey, key, "goal")
        members = journey.get("flows", [])
        require(isinstance(members, list) and all(map(word, members)), key, "a list of flow names")
    for key, flow in items(data, "flows", True):
        fields(flow, key, "goal")
        for label, first in items(flow, "starts"):
            require(word(first), label, "a step name")
        for name, step in items(flow, "steps", True):
            fields(step, f"{key}/{name}", "screen", "file", "keeps", "result", "stop")
            for label, spec in items(step, "go"):
                if not word(spec):
                    fields(spec, label, "to", "back to", "when")
    exceptions = data.get("exceptions", [])
    require(isinstance(exceptions, list), "exceptions", "a list")
    for ex in exceptions:
        fields(ex, "exception", "at", "why")
        require(ex.get("at") and ex.get("why") not in (None, "?"), "exception", "at and why")
    return data


def walk(edges, seeds):
    seen = set(seeds)
    queue = deque(seen)
    while queue:
        for child in edges[queue.popleft()]:
            if child not in seen:
                seen.add(child)
                queue.append(child)
    return seen


def closed_groups(edges, reverse, trapped):
    """Iterative Kosaraju. Only terminal components need a new way out."""
    order, seen = [], set()
    for first in trapped:
        stack = [(first, False)]
        while stack:
            node, done = stack.pop()
            if done:
                order.append(node)
            elif node not in seen:
                seen.add(node)
                stack.append((node, True))
                stack.extend((dst, False) for dst in edges[node] if dst in trapped)
    while order:
        first = order.pop()
        if first not in seen:
            continue
        group, stack = set(), [first]
        while stack:
            node = stack.pop()
            if node in seen:
                seen.remove(node)
                group.add(node)
                stack.extend(reverse[node])
        if all(dst in group for node in group for dst in edges[node]):
            yield group


def owner(node):
    return node.partition("/")[0]


def resolve(flows, key, to):
    """A bare flow is unambiguous if all its ways in land on the same step."""
    if to in flows[key].get("steps", {}):
        return f"{key}/{to}"
    if "/" in to:
        flow, _, step = to.partition("/")
        return to if step in flows.get(flow, {}).get("steps", {}) else None
    flow = flows.get(to, {})
    entries = {step if "/" in step else f"{to}/{step}" for step in flow.get("starts", {}).values()}
    if len(entries) == 1:
        entry = entries.pop()
        if owner(entry) == to and entry.partition("/")[2] in flow.get("steps", {}):
            return entry
    return None


def check(data):
    flows, journeys = data["flows"], data["journeys"]
    issues, links = [], set()
    nodes = {f"{key}/{name}": step for key, flow in flows.items() for name, step in flow.get("steps", {}).items()}
    edges, reverse = {n: {} for n in nodes}, {n: [] for n in nodes}
    starts, parent, pending, transfers = [], {}, [], []
    unknown, results, safe, callers = set(), set(), set(), set()
    members = defaultdict(set)
    incomplete = set()
    missing_starts = set()

    def report(kind, at, message):
        issues.append(dict(kind=kind, at=at, text=message))

    for journey, info in journeys.items():
        where = "journey:" + journey
        if not info.get("flows"):
            report("Open", where, "Which flows belong here?")
        for key in info.get("flows", []):
            members[key].add(journey)
            if key not in flows:
                incomplete.add(journey)
                report("Open", where, f"Describe the flow {key}.")
    if not flows:
        report("Open", "", "Describe the first flow and its ways in.")
    for key, flow in flows.items():
        if not members[key]:
            report("No superflow", key, "Which superflow does this belong to?")
        if flow.get("goal") in (None, "?"):
            report("Open", key, "What is the goal?")
        if not flow.get("starts") or not flow.get("steps"):
            missing_starts.add(key)
            incomplete.update(members[key])
            report("Open", key, "Describe the steps and the ways in.")
        for start, first in flow.get("starts", {}).items():
            node = first if "/" in first else f"{key}/{first}"
            if node not in nodes or owner(node) != key:
                missing_starts.add(key)
                report("Open", key, f"From {start}, where does {first} lead?")
                incomplete.update(members[key])
                continue
            starts.append((start, node))
            parent.setdefault(node, (None, start))

    for ex in data.get("exceptions", []):
        at = ex["at"]
        matches = [n for n in nodes if n == at or n.partition("/")[2] == at]
        if len(matches) == 1:
            safe.add(matches[0])
        else:
            report("Open", "", f"Name the allowed end {at} as flow/step.")

    for node, step in nodes.items():
        key = owner(node)
        for field, pool in (("result", results), ("stop", safe)):
            if step.get(field) == "?":
                unknown.add(node)
                pending.append((node, f"describe the {field}."))
            elif step.get(field):
                pool.add(node)
        if not step or step.get("screen") == "?":
            unknown.add(node)
            pending.append((node, "describe this step."))
        for label, value in step.get("go", {}).items():
            spec = value if isinstance(value, dict) else {"to": value}
            to = spec.get("to", "?")
            if "when" in spec:
                label += f" (when {spec['when']})"
            if to in ("@exit", "@caller"):
                safe.add(node)
                if to == "@caller":
                    callers.add(node)
                continue
            dst = resolve(flows, key, to)
            if not dst:
                unknown.add(node)
                hint = "Name a specific flow/step." if to in flows else "Where does it lead?"
                pending.append((node, f"{label} → {to}. {hint}"))
                continue
            edges[node].setdefault(dst, label)
            reverse[dst].append(node)
            if owner(dst) != key:
                transfers.append((node, label, dst, spec))

    # A return continues only the particular call that made it. Do not add
    # a global edge from a shared sign-in step to every caller's next step.
    local = {n: [src for src in reverse[n] if owner(src) == owner(n)] for n in nodes}
    can_return = walk(local, callers)
    for node, label, dst, spec in transfers:
        back = spec.get("back to")
        if dst in can_return and back and back != "@caller":
            target = resolve(flows, owner(node), back)
            if target and owner(target) == owner(node):
                edges[node].setdefault(target, f"{label} → {dst} → return")
                reverse[target].append(node)

    # Multi-source BFS keeps the first shortest path, including the actual action.
    queue = deque(parent)
    while queue:
        node = queue.popleft()
        for dst, label in edges[node].items():
            if dst not in parent:
                parent[dst] = (node, label)
                queue.append(dst)

    def route(node):
        parts = []
        while node in parent:
            prev, label = parent[node]
            parts.extend((nodes[node].get("screen", node), label))
            node = prev
        return "From " + " → ".join(reversed(parts)) if parts else "No known entry"

    for node, message in pending:
        report("Open", node, f"{route(node)} → {message}")
    has_gap = not unknown.isdisjoint(parent)
    for node in nodes:
        if node not in parent:
            partial = owner(node) in missing_starts or has_gap
            report("Open" if partial else "Unreachable", node, "No known way here from any start.")

    maybe = walk(reverse, unknown)
    can_end = walk(reverse, safe | results) | maybe
    rank = {n: i for i, n in enumerate(parent)}
    trapped = parent.keys() - can_end
    groups = closed_groups(edges, reverse, trapped)
    for node in sorted((min(group, key=rank.get) for group in groups), key=rank.get):
        reason = "this loop has no way out." if edges[node] else "there is no way on or safe way out."
        report("Trap", node, f"{route(node)}, {reason}")

    # A detour's success (e.g. signing in) cannot fulfil the caller's own goal.
    outcomes = defaultdict(set)
    for node in results:
        outcomes[owner(node)].add(node)
    # An alert may exist solely to lead into another flow. Check the actual
    # destination, not just whether a result is listed somewhere in that flow.
    # Returning detours and local stops do not qualify as onward handoffs.
    productive = walk(reverse, results)
    blocked = (nodes.keys() - productive) | safe | unknown
    for node, _, dst, spec in transfers:
        if spec.get("back to") or dst not in productive:
            blocked.add(node)
    incomplete_paths = walk(local, blocked)
    successful, unfinished = {}, set()
    for start, node in starts:
        key = owner(node)
        if not outcomes[key]:
            if node not in incomplete_paths or node in maybe:
                continue
            unfinished.add(key)
        if key not in successful:
            successful[key] = {n for n in walk(reverse, outcomes[key]) if owner(n) == key}
        if node not in successful[key] and node not in maybe:
            report("No success", node, f"From {start} → {nodes[node].get('screen', node)}, no result in {key} is possible.")
    open_flows = set(map(owner, unknown))
    for key in flows:
        if key in unfinished and key not in open_flows:
            report("No result", key, "This flow has no result of its own.")

    def returns_to(first, expected):
        # Stop at the first step back in the caller. Landing at Home and
        # making the person navigate from scratch is a broken return.
        seen, stack = set(), [first]
        while stack:
            step = stack.pop()
            if step == expected:
                return True
            if step not in seen and owner(step) != owner(expected):
                seen.add(step)
                stack.extend(edges[step])
        return False

    for node, label, dst, spec in transfers:
        if node not in parent:
            continue
        src, key = owner(node), owner(dst)
        links.add((src, key))
        received = set(names(flows[key].get("receives", []))) | set(names(nodes[dst].get("receives", [])))
        for item in names(spec.get("carries", [])):
            if item == "?" or "?" in received:
                report("Open", node, f"{route(node)} → {label}. What reaches {dst}?")
            elif item not in received:
                report("Not received", node, f"{route(node)} → {label}, nobody at {dst} receives {item}.")
        back = spec.get("back to")
        if back:
            target = node if back == "@caller" else resolve(flows, src, back)
            if not target or owner(target) != src:
                report("Open", node, f"{route(node)} → {label}. Where should {back} return?")
            elif dst not in can_return and dst not in maybe and not returns_to(dst, target):
                report("No return", node, f"{route(node)} → {label} → {dst}, there is no return to {back}.")
        elif dst not in can_end:
            report("No return", node, f"{route(node)} → {label} → {dst}, there is no way back or on.")

    # Check the whole superflow network as well as individual islands.
    # Membership is structural. Only a written handoff shows a transition.
    network = {key: set() for key in journeys}

    def connect(group):
        if len(group) > 1:
            first = min(group)
            for other in group - {first}:
                network[first].add(other)
                network[other].add(first)

    for key in flows:
        connect(members[key])
        if key in open_flows:
            incomplete.update(members[key])
    for src, dst in links:
        if members[src] and members[dst]:
            connect(members[src] | members[dst])
    seen = set()
    for key, journey in journeys.items():
        if key in seen or not journey.get("flows") or len(journeys) == 1:
            continue
        group = walk(network, [key])
        seen.update(group)
        if len(group) == len(journeys) or group & incomplete:
            continue
        kind = "Open" if incomplete else "Isolated superflow"
        if len(group) == 1:
            report(kind, "journey:" + key, "No shared flow or handoff joins another superflow.")
        elif len(group) < len(journeys) - 1:
            report(kind, "journey:" + key, f"No connection from {', '.join(sorted(group))} to the other superflows.")
    if len(journeys) == 1:
        report("Note", "", "Only one superflow is mapped. Where does it meet the next?")
    if len(flows) == 1:
        report("Note", "", "Only one flow is mapped. Check its detours.")
    return issues, sorted(links)


def map_html(data, issues, links):
    """Build the map as readable HTML. Only the connector routing needs JavaScript."""
    from html import escape

    def esc(value):
        return escape(str(value))

    flows, journeys = data["flows"], data["journeys"]
    rows = [(key, j.get("goal", ""), list(dict.fromkeys(j.get("flows", [])))) for key, j in journeys.items()]
    missing = [key for key in flows if not any(key in names for _, _, names in rows)]
    if missing:
        rows.append((None, "Flows outside the listed superflows", missing))
    # Synthetic ids keep user input out of selectors, fragments and script.
    boxes = [{key: f"f{i}-{n}" for n, key in enumerate(names) if key in flows}
             for i, (_, _, names) in enumerate(rows)]

    # List each actual transfer in words on every copy, even if the lines are hidden.
    payloads = {link: [] for link in links}
    for src, flow in flows.items():
        for step in flow.get("steps", {}).values():
            for action in step.get("go", {}).values():
                spec = action if isinstance(action, dict) else {"to": action}
                dst = resolve(flows, src, spec.get("to", "?"))
                pair = (src, dst.partition("/")[0]) if dst else None
                if pair in payloads:
                    carries = spec.get("carries", [])
                    payload = ", ".join(carries) if isinstance(carries, list) else carries
                    if payload not in payloads[pair]:
                        payloads[pair].append(payload)
    copies = {key: [group[key] for group in boxes if key in group] for key in flows}

    def dest(key, row):
        return min(((abs(i - row), group[key]) for i, group in enumerate(boxes) if key in group),
                   default=(0, ""))[1]

    def target(key, row=0):
        if key.startswith("journey:"):
            return next((f"j{i}" for i, r in enumerate(rows) if r[0] == key[8:]), "")
        return dest(key.partition("/")[0], row)

    def jump(key, row=0):
        label = {"@caller": "Return to caller", "@exit": "Leave the app", "?": "Open"}.get(key, key)
        anchor = target(key, row)
        return f'<a href="#{anchor}">{esc(label)}</a>' if anchor else esc(label)

    def note(issue):
        kind = issue["kind"]
        tone = "open" if kind.casefold() in ("open", "note") else "fault"
        return f'<span class="{tone}">{esc(kind)}</span>'

    def field(label, value):
        if isinstance(value, list):
            value = ", ".join(map(str, value))
        return f'<p><b>{esc(label)}</b> {esc(value)}</p>' if value else ""

    out = [_FLOW_STYLE]
    add = out.append
    add('<header><h1><svg aria-hidden="true" width="42" height="38" viewBox="0 0 42 38">'
        '<path d="M7 7h12q4 0 4 4v15q0 4 4 4h8M23 18h12" fill="none" stroke="currentColor" stroke-width="2.5"/>'
        '<rect x="1" y="1" width="12" height="12" rx="3" fill="#006b60"/><circle cx="35" cy="18" r="5"/>'
        '<circle cx="35" cy="30" r="5" fill="#006b60"/></svg>Flow map</h1><dl>')
    for label, count in (("Superflows", len(journeys)), ("Flows", len(flows)), ("Handoffs", len(payloads))):
        add(f'<div><dt>{label}</dt><dd>{count}</dd></div>')
    add('</dl></header><p class="guide">Open a flow to inspect its steps and see what passes to the next flow.</p>')
    faults = [x for x in issues if x["kind"] not in ("Note", "Open")]
    points = [x for x in issues if x["kind"] == "Open"]
    notes = [x for x in issues if x["kind"] == "Note"]
    for group, style, title in ((faults, "faults", "Faults"), (points, "open-points", "Open questions"),
                                (notes, "notes", "Notes")):
        if not group:
            continue
        tag, head = ("details", "summary") if group is points else ("div", "h2")
        add(f'<{tag} class="index {style}"><{head}>{title} ({len(group)})</{head}>')
        for issue in group:
            add(f'<p>{note(issue)} {jump(issue["at"])} {esc(issue["text"])}</p>')
        add(f'</{tag}>')
    add('<div id="atlas"><svg id="wires" aria-hidden="true"><defs>')
    for name, color in (("arrow", "#527b79"), ("focus", "#006559")):
        add(f'<marker id="{name}" markerWidth="7" markerHeight="8" refX="7" refY="4" orient="auto" '
            f'markerUnits="userSpaceOnUse"><path d="M0 0L7 4 0 8Z" fill="{color}"/></marker>')
    add('</defs>')
    for src, end in payloads:
        a, b = copies[src], copies[end]
        add(f'<path data-from="{a[0]}" data-to="{b[0]}" '
            f'data-sources="{" ".join(a)}" data-targets="{" ".join(b)}"/>')
    add('</svg>')
    for i, (name, goal, names) in enumerate(rows):
        label = esc(name) if name is not None else "Unassigned"
        number = f'{i+1:02}' if name is not None else "—"
        add(f'<section id="j{i}"><h2><small>{number}</small>{label}</h2><p>{esc(goal)}</p>')
        for issue in issues:
            if issue["at"] == f"journey:{name}":
                add(f'<p>{note(issue)} {esc(issue["text"])}</p>')
        add('<div class="grid">')
        for key in names:
            if key not in flows:
                add(f'<p class="unknown">{esc(key)} · Missing flow</p>')
                continue
            flow = flows[key]
            steps = flow.get("steps", {})
            local = [x for x in issues if x["at"].partition("/")[0] == key]
            add(f'<details id="{boxes[i][key]}"><summary><strong>{esc(key)}</strong>'
                f'<span class="goal">{esc(flow.get("goal", ""))}</span>'
                f'<span class="count">{len(steps)} step{"s" if len(steps) != 1 else ""}</span>')
            for (src, end), variants in payloads.items():
                if src == key:
                    for value in variants or [""]:
                        payload = " with " + esc(value) if value else ""
                        add(f'<span class="handoff">Goes on to {esc(end)}{payload}.</span>')
            tags = dict.fromkeys((note(x), x["at"].partition("/")[2]) for x in local)
            for tag, where in tags:
                add(f'<span class="flag">{tag} {esc(where)}</span>')
            add('</summary><div class="body">')
            for issue in local:
                add(f'<p>{note(issue)} {esc(issue["at"])} · {esc(issue["text"])}</p>')
            for ex in data.get("exceptions", []):
                if ex["at"].partition("/")[0] == key:
                    add(field("Allowed end · " + ex["at"], ex["why"]))
            add(field("Receives", flow.get("receives")))
            for start, first in flow.get("starts", {}).items():
                add(field("Start", f"{start} → {first}"))
            for step, info in steps.items():
                add(f'<h3>{esc(step)}</h3>')
                for prop in ("screen", "result", "stop", "keeps", "receives", "file"):
                    add(field(prop.title(), info.get(prop)))
                for action, spec in info.get("go", {}).items():
                    spec = spec if isinstance(spec, dict) else {"to": spec}
                    to = spec.get("to", "?")
                    end = esc(to) if to in steps else jump(to, i)
                    add(f'<div class="move"><b>{esc(action)}</b> → {end}')
                    for prop in ("when", "carries", "back to"):
                        add(field(prop.capitalize(), spec.get(prop)))
                    add('</div>')
            if not steps:
                add('<p>No steps recorded.</p>')
            add('</div></details>')
        add('</div></section>')
    return "".join(out) + _FLOW_SCRIPT


_FLOW_STYLE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Flow map</title><style>
*{box-sizing:border-box}body{margin:0;background:#f6f8f7;color:#182a33;font:1rem/1.45 system-ui,sans-serif;
font-variant-numeric:tabular-nums;overflow-wrap:anywhere;-webkit-font-smoothing:antialiased}
main{max-width:90rem;margin:auto;padding:clamp(1.25rem,4vw,3.5rem) 0 4rem;--rail:clamp(28px,4vw,58px)}
header,.index,.guide{margin-inline:var(--rail)}header,h1,h2,dl{display:flex;align-items:center;gap:1rem;flex-wrap:wrap}
header{justify-content:space-between}h1,h2,h3,p,dl,dd{margin:0}h1{font-size:clamp(2rem,4vw,3rem);letter-spacing:-.045em}
dl{gap:clamp(.9rem,3vw,2.5rem)}dl div{display:flex;flex-direction:column-reverse}
dt,.guide,section>p,.goal,.count{color:#495e66}dt,.count,small{font-size:.82rem}dd{font-size:1.45rem;font-weight:650}
.guide{margin-top:.85rem;margin-bottom:1.35rem;font-size:.94rem}
.index{margin-block:.7rem;padding:0 1rem;border:1px solid #cfdae0;background:white;border-radius:9px}
.index h2{padding:.75rem 0;font-size:1rem;font-weight:650;letter-spacing:0}
.notes{background:transparent;border:none;padding:0}.notes h2{padding:.25rem 0}
details.index:not([open])>p{display:none}
.index p{padding:.8rem 0;border-top:1px solid #e4e9eb}.index summary{font-weight:650}
#atlas{position:relative;isolation:isolate;margin-top:1.5rem;padding-inline:var(--rail)}
#wires{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:-1}
#wires>path{fill:none;stroke:#527b79;stroke-width:1.6;stroke-linejoin:round;marker-end:url(#arrow)}
#wires>path.on{stroke:#006559;stroke-width:2.8;marker-end:url(#focus)}
#wires.active>path:not(.on){opacity:.24}
section{padding:1.4rem 0 2rem;border-top:1px solid #bfcfce}
h2{gap:.75rem;font-size:1.38rem;letter-spacing:-.025em}small{font-family:ui-monospace,monospace;color:#006559;letter-spacing:.04em}
section>p{margin-top:.3rem}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,15rem),1fr));
align-items:start;gap:44px 42px;margin-top:34px}
.grid details,.unknown{min-width:0;background:white;border:1px solid #a7babd;border-radius:10px;scroll-margin:2rem}
.grid details[open],.grid details:target{border-color:#006559}
summary{position:relative;min-height:46px;padding:.75rem 2.4rem .75rem 0;cursor:pointer;list-style:none;border-radius:9px}
summary::-webkit-details-marker{display:none}summary:after{position:absolute;content:"";right:1.06rem;top:1.02rem;
border:solid #36625f;border-width:0 2px 2px 0;width:.48rem;height:.48rem;transform:rotate(45deg)}
details[open]>summary:after{transform:translateY(3px) rotate(225deg)}
.grid summary,.unknown{padding:1rem}.grid summary:after{top:1.34rem}.grid strong{display:block;font-size:1.09rem;padding-right:1.5rem}
.goal,.count,.flag{display:block}.goal{font-size:.94rem;margin:.3rem 0 .8rem}
.handoff{display:block;margin-top:.5rem;color:#005e56;font-size:.89rem;font-weight:550}
.flag{font-size:.84rem;margin-top:.5rem}.open,.fault{display:inline-block;font-size:.8rem;font-weight:650;
padding:.13rem .45rem;background:#fce6e0;color:#913017;border-radius:4px}.open{color:#805008;background:#fff1c8}
.body{padding:0 1rem 1rem;font-size:.9rem}.body p,.move{margin-top:.65rem}.move p{margin-top:.18rem;color:#465963}
h3{font-size:1rem;border-top:1px solid #d6e0df;margin-top:1rem;padding-top:.85rem;color:#005951}
a{color:#005e56;text-underline-offset:3px}a:focus-visible,summary:focus-visible{outline:3px solid #172b38;outline-offset:3px}
summary:hover,details[open]>summary{background:#e8f4f0}details[open]>summary{border-radius:9px 9px 0 0}
@media(max-width:40rem){#wires{display:none}.grid{gap:1rem;margin-top:1rem}}
@media(prefers-reduced-motion:no-preference){summary,#wires>path{transition:background-color .14s ease-out,opacity .14s ease-out}}
@media print{body{background:white}details{break-inside:avoid}}
</style></head><body><main>"""


_FLOW_SCRIPT = """</div></main><script>
const atlas=document.getElementById('atlas'), wires=document.getElementById('wires');
const edges=Array.from(wires.querySelectorAll('[data-from]'));
const boxes=Array.from(atlas.querySelectorAll('details'));
const candidates=edges.map(e=>[e.dataset.sources.split(' '),e.dataset.targets.split(' ')]);
let current=null;
function draw(){
  const origin=atlas.getBoundingClientRect(), W=origin.width, rects=new Map();
  for(const box of boxes){
    const b=box.getBoundingClientRect(), x=b.left-origin.left;
    rects.set(box.id,{id:box.id,x,y:b.top-origin.top,r:x+b.width,c:x+b.width/2,m:b.top+b.height/2});
  }
  edges.forEach((edge,i)=>{
    const [sources,targets]=candidates[i];
    let a,b,best=Infinity;
    for(const source of sources)for(const target of targets){
      const p=rects.get(source), q=rects.get(target), distance=(p.c-q.c)**2+(p.m-q.m)**2;
      if(distance<best){a=p;b=q;best=distance}
    }
    edge.dataset.from=a.id;edge.dataset.to=b.id;
    const lane=i%5, side=a.c+b.c<W ? 1:-1, rail=(side===1?0:W)+side*(5+lane*4);
    const y=a.y-10-lane*4, z=b.y-10-lane*4;
    let d;
    if(a.y===b.y && a!==b && Math.abs(a.c-b.c)<a.r-a.x+65){
      const right=a.c<b.c, line=a.y+(right?24:36);
      d='M'+(right?a.r:a.x)+' '+line+' H'+(right?b.x-1:b.r+1);
    }else{
      const x=a.c-16, end=b.c+16;
      d='M'+x+' '+a.y+' V'+y+(a.y===b.y?'':' H'+rail+' V'+z)+' H'+end+' V'+(b.y-1);
    }
    edge.setAttribute('d',d);
  });
  if(current)highlight(current);
}
function highlight(box){
  current=box;
  const selected=edges.filter(e=>box && (e.dataset.from===box.id || e.dataset.to===box.id));
  wires.classList.toggle('active',!!selected.length);
  for(const e of edges)e.classList.toggle('on',selected.includes(e));
  for(const e of selected)wires.append(e);
}
for(const box of boxes){
  box.addEventListener('mouseenter',()=>highlight(box));
  box.addEventListener('mouseleave',()=>highlight(document.activeElement.closest('#atlas details')));
  box.addEventListener('focusin',()=>highlight(box));
  box.addEventListener('focusout',()=>highlight(null));
  box.addEventListener('toggle',draw);
}
document.addEventListener('click',event=>{
  const link=event.target.closest('a[href^="#"]');
  if(!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey)return;
  const box=document.getElementById(link.hash.slice(1));
  if(box && box.matches('details')){
    box.open=true;
    box.querySelector('summary').focus({preventScroll:true});
  }
});
if(window.ResizeObserver){
  const observer=new ResizeObserver(draw);
  for(const el of [atlas,...boxes])observer.observe(el);
}
window.addEventListener('resize',draw);draw();
</script></body></html>"""


def dart_routes(path, text, emit):
    """Inventory possible destinations. Guards and return stacks need a trace."""
    if not path.endswith(".dart") or not re.search(r'GoRoute|go_router|\b(?:context|router|goRouter|_router|navigationShell|shell)\s*\.', text):
        return
    # A local helper may forward its first String parameter into GoRoute(path: ...).
    helpers, internal, forwarded = set(), set(), set()
    for m in re.finditer(r'\bGoRoute\s+(\w+)\s*\(\s*String\s+(\w+)\b[^;]{0,300}?'
                         r'(?:=>|return)\s*(GoRoute)\s*\([^;()]{0,150}?\bpath\s*:\s*\2\s*(?=[,)])', text):
        helpers.add(m[1])
        internal.update((m.start(1), m.start(3)))
        redirect = re.match(r'\s*,\s*(redirect)\s*:\s*redirect\s*[,)]', text[m.end():m.end() + 100])
        if redirect:
            forwarded.add(m.end() + redirect.start(1))
    tokens = list(re.finditer(r"""'''[\s\S]*?'''|"{3}[\s\S]*?"{3}|'(?:\\.|[^'\\\n])*'|"(?:\\.|[^"\\\n])*"|\w+|=>|\S""", text))
    words = [m[0] for m in tokens] + [""] * 5

    def literal(i):
        value = words[i]
        if (len(value) > 2 and value[0] in "'\"" and words[i + 1] in (",", ")")
                and not re.search(r'[$\\\n]', value)):
            return value[1:-1]

    stack, places = [], []
    for i, token in enumerate(tokens):
        word = words[i]
        if word in (")", "]", "}"):
            if stack:
                stack.pop()
        elif word in ("(", "[", "{"):
            frame = None
            if word == "(" and i and tokens[i - 1].start() not in internal:
                name = words[i - 1]
                if name == "GoRoute" or name in helpers:
                    parent = next((p for p in reversed(stack) if p), None)
                    frame = {"line": 1 + text.count("\n", 0, token.start()), "parent": parent, "path": literal(i + 1) if name in helpers else None}
                    places.append(frame)
            stack.append(frame)
        elif word == "path" and stack and stack[-1] and words[i + 1] == ":":
            stack[-1]["path"] = literal(i + 2)
        elif word == "redirect" and words[i + 1] == ":":
            if token.start() in forwarded:
                continue  # A forwarded argument, checked where the helper is called.
            arrow = next((j for j in range(i + 2, min(i + 20, len(tokens)))
                          if words[j] in ("=>", "{", ";")), None) if words[i + 2] == "(" else None
            target = literal(arrow + 1) if arrow and words[arrow] == "=>" else None
            emit("go_router", "call" if target else "open", target or "conditional redirect",
                 1 + text.count("\n", 0, token.start()))
        elif word == "." and i and (words[i - 1] in ("context", "router", "goRouter", "_router")
                                    or (words[i - 1] in ("shell", "navigationShell") and words[i + 1] == "goBranch")
                                    or words[max(0, i - 6):i] == ["GoRouter", ".", "of", "(", "context", ")"]):
            method = words[i + 1]
            if not re.fullmatch(r'(?:go|push|pushReplacement|replace)(?:Named)?|pop|goBranch', method):
                continue
            j = i + 2
            if words[j] == "<":
                j = next((k + 1 for k in range(j, min(j + 12, len(tokens))) if words[k] == ">"), j)
            if words[j] == "(":
                value = literal(j + 1) if method not in ("pop", "goBranch") else None
                emit("go_router", "call" if value else "open", value or method + " target depends on state",
                     1 + text.count("\n", 0, token.start()))
    for place in places:
        value, parent = place["path"], place["parent"]
        if parent and value:
            value = parent["path"].rstrip("/") + "/" + value.lstrip("/") if parent["path"] else None
            place["path"] = value
        emit("go_router", "place" if value else "open", value or "dynamic route path", place["line"])


def native_routes(path, text, emit):
    """Collect literal destinations and calls. Unresolved expressions stay open."""
    swift = path.endswith(".swift")
    if not swift and not path.endswith((".kt", ".kts")):
        return
    framework = "SwiftUI" if swift else "Compose"
    names = "NavigationStack|NavigationLink|navigationDestination" if swift else "composable|navigate"
    quoted = r'"""[\s\S]*?"""|"(?:[^"\\]|\\.)*"'
    typed = r"[A-Z]\w*(?:\.\w+)*"
    line, last = 1, 0
    for site in re.finditer(quoted + rf"|\b({names})\b(?=\s*[(<{{])", text):
        api = site[1]
        if not api or re.search(r"\b(?:fun|func)\s+$", text[max(0, site.start()-32):site.start()]):
            continue
        line += text.count("\n", last, site.start())
        last = site.start()
        tail = text[site.end():site.end()+512].lstrip()
        kind = "call" if api in ("navigate", "NavigationLink") else "place"
        name = None
        if api == "NavigationStack":
            # A stack may start with a container or arbitrary conditional content.
            root = re.match(r"(?:\([^()]*\)\s*)?\{\s*(" + typed + r"(?:View|Screen))\s*\(", tail)
            if root and root[1] not in ("ScrollView", "TabView", "EmptyView", "AnyView", "ProgressView"):
                name = root[1]
        elif api == "navigationDestination":
            dest = re.match(r"\(\s*for\s*:\s*(" + typed + r")\.self\s*[,)]", tail)
            if dest and dest[1] not in ("String", "Int", "UUID", "Bool"):
                name = dest[1]
        elif not swift and tail.startswith("<"):
            generic = re.match(r"<\s*(" + typed + r")\s*>\s*[(\{]", tail)
            name = generic and generic[1]
        else:
            if swift:
                start = re.match(r'\(\s*(?:(?:"(?:[^"\\]|\\.)*"|\w+)\s*,\s*)?(?:destination|value)\s*:\s*', tail)
                if not start:
                    start = re.match(r'(?:\(\s*"(?:[^"\\]|\\.)*"\s*\)\s*)?\{\s*', tail)
            else:
                start = re.match(r"\(\s*(?:route\s*=\s*)?", tail)
            if start:
                arg = tail[start.end():]
                literal = re.match(r'"([^"\\\n]+)"\s*[,)]', arg)
                symbol = re.match(r"(" + typed + (r"|\.\w+" if swift else "") + r")\s*(?=[(,)])", arg)
                if literal and (swift or "$" not in literal[1]):
                    name = literal[1]
                elif symbol and (swift or symbol[1].split(".")[-1][0].isupper()):
                    name = symbol[1]
        emit(framework, kind if name else "open", name or f"Check {api} destination", line)


def js_routes(path, text, emit, frameworks):
    """A URL template is a place. A link or call is only a possible transition."""
    expo, web, native = "Expo Router", "Next.js", "React Navigation"
    file = Path(path)
    frameworks = set(frameworks)
    if (web in frameworks and "pages" in file.parts[:-1] and "app" not in file.parts[:-1]
            and file.suffix in (".js", ".jsx", ".ts", ".tsx")):
        segments = list(file.parts[file.parts.index("pages") + 1:-1])
        if segments[:1] != ["api"] and file.stem not in ("_app", "_document", "_error"):
            if file.stem != "index":
                segments.append(file.stem)
            emit(web, "place", "/" + "/".join(segments), 1)
    if "app" in file.parts[:-1] and file.suffix in (".js", ".jsx", ".ts", ".tsx"):
        parts = file.parts[len(file.parts) - file.parts[::-1].index("app"):-1]
        stem = file.stem
        if stem == "page" and expo not in frameworks:
            frameworks.add(web)
            if not any(p.startswith("_") for p in parts):
                if any(p.startswith(("@", "(.")) for p in parts):
                    emit(web, "open", "parallel or intercepted page depends on navigation context", 1)
                else:
                    emit(web, "place", "/" + "/".join(p for p in parts if not p.startswith("(")), 1)
        elif (expo in frameworks and web not in frameworks and stem != "_layout" and "+" not in stem
              and not stem.endswith((".d", ".ios", ".android", ".native", ".web"))
              and re.search(r"\bexport\s+(?:default\b|\{\s*(?:\w+\s+as\s+)?default\b)", text)):
            segments = [p for p in parts if not p.startswith("(")]
            if stem != "index":
                segments.append(stem)
            emit(expo, "place", "/" + "/".join(segments), 1)

    router = next((f for f in (expo, web) if f in frameworks), None)
    if web in frameworks and expo in frameworks:
        router = web if re.search(r"""['"]next/(?:navigation|link)['"]""", text) else expo if "expo-router" in text else None
    has_config = re.search(r"\bcreate\w*Navigator\s*\(", text)
    if has_config and not router:
        frameworks.add(native)
    if not router and native not in frameworks:
        return
    quoted = r"""'(?:\\.|[^'\\\n])*'|"(?:\\.|[^"\\\n])*"|`(?:\\.|[^`\\])*`"""
    # Consume strings so examples and labels inside them do not turn into calls.
    pattern = (quoted + r"|(?P<action>\b(?:router\.(?:navigate|push|replace|dismissTo|back)|"
               r"(?:navigation|CommonActions|StackActions)\.(?:navigate|push|replace|jumpTo|goBack)|"
               r"redirect|permanentRedirect))\s*\(\s*"
               r"|<(?P<tag>Link|Redirect|(?:\w+\.)?Screen)\b[^<>]{0,600}?\b(?P<attr>name|href)\s*=\s*")
    literal = re.compile(r"(?:\{\s*)?(?:\{?\s*(?:pathname|name)\s*:\s*)?(" + quoted + r")")
    for m in re.finditer(pattern, text):
        action, tag = m["action"], m["tag"]
        if not action and not tag:
            continue
        screen = tag and tag.endswith("Screen")
        if tag and m["attr"] != ("name" if screen else "href"):
            continue
        if screen or (action and action.startswith(("navigation.", "CommonActions.", "StackActions."))):
            if native not in frameworks or (screen and router == expo and "@react-navigation/" not in text):
                continue
            framework = native
        else:
            if not router or (action in ("redirect", "permanentRedirect") and router != web):
                continue
            framework = router
        line = text.count("\n", 0, m.start()) + 1
        # Quoted literals only. A quoted prefix followed by + id is still computed.
        token = literal.match(text, m.end())
        if token and "\\" not in token[1] and "${" not in token[1] and re.match(
                r"(?:\s|[/>}])" if tag and not token[0].startswith("{") else r"\s*[,})]", text[token.end():token.end() + 128]):
            emit(framework, "place" if screen else "call", token[1][1:-1], line)
        else:
            emit(framework, "open", (action or tag) + " needs runtime context", line)

    if native in frameworks and has_config:
        # Static React Navigation config. Read only top-level keys in each screens object.
        tokens = re.compile(quoted + r"|[{}\[\]()]|\.\.\.|[\w$]+")
        for group in re.finditer(quoted + r"|\bscreens\s*:\s*\{", text):
            if not group[0].startswith("screens"):
                continue
            depth = 0
            for token in tokens.finditer(text, group.end()):
                word = token[0]
                offset = token.start()
                if word in ("{", "[", "("):
                    if not depth and word == "[":
                        emit(native, "open", "computed screen name", text.count("\n", 0, offset) + 1)
                    depth += 1
                elif word in ("}", "]", ")"):
                    if not depth:
                        break
                    depth -= 1
                elif not depth:
                    if word == "...":
                        emit(native, "open", "spread screen config", text.count("\n", 0, offset) + 1)
                    elif re.match(r"\s*:", text[token.end():token.end() + 128]):
                        emit(native, "place", word.strip("'\""), text.count("\n", 0, offset) + 1)


def suggest(root, folder, data):
    """Collect route candidates without executing project code or inferring links between screens."""
    import time
    import parts

    deadline = time.monotonic() + 0.6
    if folder != root and root not in folder.parents:
        raise ValueError("Choose a folder inside this project.")
    covered = {step.get("file") for flow in data.get("flows", {}).values() for step in flow.get("steps", {}).values()}
    steps, missing, calls, opened = {}, [], [], []
    limits = ["Places and calls are leads only. Check guards, computed routes, external entries and Back by hand.",
              "Skipped hidden folders, dependencies, generated files, tests and symbolic links."]
    packages = {}
    skip = parts.SKIP_DIRS | {"generated", "tests", "test", "androidTest", "integration_test"}
    quoted = r"""'{3}[\s\S]*?'{3}|"{3}[\s\S]*?"{3}|'(?:\\.|[^'\\\n])*'|"(?:\\.|[^"\\\n])*"|`(?:\\.|[^`\\])*`"""
    comments = re.compile(quoted + r"|(?P<comment>//[^\n]*|/\*[\s\S]*?(?:\*/|\Z))")

    def blank(m):
        return re.sub(r"[^\n]", " ", m[0]) if m["comment"] else m[0]

    def read(file):
        try:
            if file.is_symlink() or not file.is_file():
                return
            with file.open("rb") as source:
                raw = source.read(parts.MAX_BYTES + 1)
            if len(raw) <= parts.MAX_BYTES:
                return raw.decode("utf-8-sig")
            why = "over size limit"
        except (OSError, UnicodeError):
            why = "could not read as UTF-8"
        opened.append({"file": file.relative_to(root).as_posix(), "why": why})

    def package(directory):
        if directory not in packages:
            manifest = directory / "package.json"
            if not manifest.is_symlink() and not manifest.exists():
                packages[directory] = package(directory.parent) if directory != root else set()
            else:
                try:
                    spec = json.loads(read(manifest) or "{}")
                    packages[directory] = {key for section in ("dependencies", "devDependencies", "peerDependencies")
                                           for key in spec.get(section, {})}
                except (AttributeError, TypeError, ValueError, RecursionError):
                    opened.append({"file": manifest.relative_to(root).as_posix(), "why": "invalid package.json"})
                    packages[directory] = set()
        return packages[directory]

    def emit(framework, kind, name, line):
        where = f"{path}:{line}"
        if kind == "place":
            steps[f"place-{len(steps) + 1}"] = {"screen": name, "file": where, "go": {"?": "?"}}
            if where not in covered:
                missing.append(where)
        elif kind == "call":
            calls.append({"framework": framework, "file": where, "target": name})
        else:
            opened.append({"framework": framework, "file": where, "why": name})

    def inventory():
        def inaccessible(error):
            limits.append(f"Could not list {Path(error.filename).relative_to(root).as_posix()}.")
        for here, dirs, files in os.walk(folder, onerror=inaccessible):
            directory = Path(here)
            if directory != root and (directory / ".git").exists():
                dirs.clear()
                limits.append(f"Skipped nested checkout {directory.relative_to(root).as_posix()}.")
                continue
            dirs[:] = sorted(d for d in dirs if d not in skip and not d.startswith(".") and not (directory / d).is_symlink())
            if time.monotonic() >= deadline:
                limits.append("Stopped at the time limit. Try a smaller folder.")
                return
            for name in sorted(files):
                if time.monotonic() >= deadline:
                    limits.append("Stopped at the time limit. Try a smaller folder.")
                    return
                if name.startswith(".") or parts.SKIP_FILES.search(name):
                    continue
                if name.endswith((".dart", ".kt", ".kts", ".swift", ".js", ".ts", ".jsx", ".tsx", ".cjs", ".mjs")):
                    yield directory / name

    imports = re.compile(r"""\b(?:from\s*|import\s*(?:\(\s*)?|require\s*\(\s*)['"]([^'"\n]+)['"]""")
    for file in inventory():
        path = file.relative_to(root).as_posix()
        text = read(file)
        if text is None:
            continue
        if path.endswith(".dart") and not re.search(
                r"GoRoute\b|\b(?:context|router|goRouter|_router|navigationShell|shell)\s*\.\s*"
                r"(?:(?:go|push|replace)\w*|pop)\b|\bGoRouter\s*\.\s*of|\bredirect\s*:", text):
            continue
        if "//" in text or "/*" in text:
            text = comments.sub(blank, text)
        if path.endswith(".dart"):
            dart_routes(path, text, emit)
        elif path.endswith((".swift", ".kt", ".kts")):
            native_routes(path, text, emit)
        else:
            modules = package(file.parent).union(imports.findall(text))
            frameworks = {framework for prefix, framework in (("next", "Next.js"), ("expo-router", "Expo Router"),
                                                              ("@react-navigation", "React Navigation"))
                          if any(m == prefix or m.startswith(prefix + "/") for m in modules)}
            js_routes(path, text, emit, frameworks)
    flow = {"goal": "?", "starts": {"?": "?"}, "steps": steps}
    return {"journeys": {}, "flows": {"suggested": flow} if steps else {}, "missing": sorted(set(missing)),
            "calls": calls, "open": opened, "limitations": limits}


def next_flow(data, issues):
    flows = data["flows"]
    for journey, info in data["journeys"].items():
        for name in info.get("flows", []):
            if name not in flows:
                return f"Describe {name} in {journey}. What brings someone here and what do they get?"
    for issue in issues:
        key = owner(issue["at"])
        if issue["kind"] == "Open" and key in flows:
            return f"{key} · {issue['text']}"
    if not flows:
        return "Start with the first flow. What brings someone here and what do they get?"
    for issue in issues:
        if issue["kind"] in ("Open", "No superflow"):
            return " · ".join(filter(None, (issue["at"], issue["text"])))
    return "No open flow. Walk the mapped starts in the product."


def run(args):
    folder = Path(getattr(args, "folder", ".")).resolve()
    if not folder.is_dir():
        raise SystemExit(f"No such folder: {folder}")
    root = Path(store.project_root(str(folder)))
    if root == folder and Path.cwd() in folder.parents and not any((folder / f).exists() for f in (".git", ".prodesign")):
        root = Path.cwd()
    path = root / ".prodesign" / "flows.json"
    try:
        if path.parent.is_symlink() or path.is_symlink():
            raise ValueError("Use a local map file without symbolic links.")
        data = {}
        if path.exists():
            data = validate(json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique))
        elif args.step != "suggest":
            print(f"No .prodesign/flows.json yet. Run {store.command()} flows suggest for places in the code.")
            print("Write journeys and flows in that file. Give each flow a goal, starts and steps.")
            print(f"Mark result or stop, use ? for unknown targets, then run {store.command()} flows check.")
            return
        if args.step == "suggest":
            print(json.dumps(suggest(root, folder, data), indent=2, ensure_ascii=False))
            return
        issues, links = check(data)
        if args.step == "next":
            print(next_flow(data, issues))
        elif args.step == "map":
            page = path.with_suffix(".html")
            html = map_html(data, issues, links)
            with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
                try:
                    out.write(html.encode("utf-8"))
                    out.close()
                    os.replace(out.name, page)
                finally:
                    Path(out.name).unlink(missing_ok=True)
            print(page)
        else:
            counts = ((data["flows"], "flow"), (data["journeys"], "superflow"), (links, "handoff"))
            print(" · ".join(f"{len(group)} {name}{'' if len(group) == 1 else 's'}" for group, name in counts))
            for issue in issues:
                print(" · ".join(filter(None, (issue["kind"], issue["at"], issue["text"]))))
            print("Checked the written map. Conditions are possible paths. Walk each one in the app.")
    except (ValueError, OSError, RecursionError) as exc:
        raise SystemExit(f"Could not read the project or write the map at {path}: {exc}") from None


def add(commands):
    parser = commands.add_parser("flows", help="trace user flows and look for dead ends")
    sub = parser.add_subparsers(dest="step", required=True)
    parser.set_defaults(run=run)
    sub.add_parser("check", help="check the paths in .prodesign/flows.json")
    sub.add_parser("next", help="show one flow to describe next")
    sub.add_parser("map", help="draw an offline map in .prodesign/flows.html")
    scan = sub.add_parser("suggest", help="list places and calls in code without changing the map")
    scan.add_argument("folder", nargs="?", default=".")
