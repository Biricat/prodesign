#!/usr/bin/env python3
"""Stops a second version of a component the project already has.

Clear duplicates are held. Unclear ones are mentioned once. Runs as a hook in
Claude Code and Codex. Any internal failure lets the change through.
"""
import json
import os
import re
import shlex
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import intent_gate  # noqa: E402
import memory  # noqa: E402
import parts  # noqa: E402
import store  # noqa: E402

COMMAND = store.command()
REASON_FILE = "new-part.txt"
NEW = {"started": 0, "told": [], "allowed": []}
MOST_TOLD = 6  # per session

HELD = """prodesign is holding this change. {name} would be a second version of something this project already has:

{existing}

Choose one:
1. Use the existing one as it is.
2. If it is the same job with one more variation, extend the existing one.
3. Only if neither can work, write one line in {reason}: "{name}: why the existing one does not fit". Then try again.

If the user asked for {name} by name, do not drop it: build it on top of the existing one, and tell them.

To see more: {command} parts "{job}\""""


def existing_line(part):
    line = f"{part['name']} in {part['path']}:{part['line']}, used {part['uses']} times"
    if part["props"]:
        line += f", takes {', '.join(part['props'][:8])}"
    return line + (f"\n  For example: {part['example'][:140]}" if part["example"] else "")


def alike(one, other):
    first, second = set(one["shape"]), set(other["shape"])
    return len(first & second) / len(first | second) if min(len(first), len(second)) >= 8 else 0


def takes_anything(part):
    """A wrapper with an unexpected name, such as Tap around a button."""
    return not parts.job_of(part["name"]) and bool(
        {"children", "label"} & set(part["props"]) or part["path"].endswith(".swift") or {"child", "content"} & set(part["props"]))


def judge(project, path, old, new, current=""):
    """(clear duplicates, unclear ones). Each is (new part, existing part or note)."""
    after, before = parts.facts(path, new), parts.facts(path, old + "\n" + current)
    known_here = {p["name"] for p in before["parts"]}
    reach = [p for p in project.reach(path) if p != path]
    others = [p for p in project.parts(reach) if p["shared"]]
    clear, unclear = [], []

    for part in after["parts"]:
        name = part["name"]
        if name in known_here or parts.words(name)[-1:] and set(parts.words(name)) <= parts.PAGE_NAMES:
            continue
        job = parts.job_of(name, part["control"])
        same_name = [o for o in others if parts.words(o["name"]) == parts.words(name)]
        general = [o for o in others if job and o["job"] == job and (parts.is_plain(o["name"]) or takes_anything(o))]
        firm = [o for o in general if not parts.job_of(o["name"]) or parts.same_job(name, o["name"])]
        built_on = next((o for o in same_name + general if o["name"] in part["shape"]), None)
        if built_on:  # extending the existing one is what we want
            continue
        if same_name and (part["exported"] or parts.is_plain(name)):
            clear.append((part, same_name[0]))
        elif firm and parts.is_plain(name) and parts.family(path) != ".swift":  # Swift apps keep several styles
            clear.append((part, firm[0]))
        elif general and parts.is_plain(name):
            unclear.append((part, general[0]))
        else:
            twin = max(others, key=lambda o: alike(part, o), default=None)
            if twin and alike(part, twin) >= 0.7:
                unclear.append((part, twin))
            elif general and part["control"]:
                unclear.append((part, general[0]))

    if not clear and not unclear and not parts.SHARED_FOLDER.search(path):
        for control, count in after["raw"].items():
            if count <= before["raw"].get(control, 0) or any(p["control"] == control for p in after["parts"]):
                continue
            general = [o for o in others if o["job"] == control and parts.is_plain(o["name"])]
            if general:
                unclear.append(({"name": f"a plain {control}"}, general[0]))
    return clear, unclear


def typed_values(project, path, old, new):
    """Typed-in colours and times that already have a name in this project."""
    after, before = parts.facts(path, new), parts.facts(path, old)
    names = {}
    for name, value in project.values(project.reach(path)).items():
        names.setdefault((value["kind"], value["value"]), name)
    found = [(c, names[("colour", c)]) for c in after["typed"] if c not in before["typed"] and ("colour", c) in names]
    found += [(f"{t}ms", names[("time", t)]) for t in set(after["times"]) - set(before["times"]) if ("time", t) in names]
    return found


def odd_times(project, path, old, new):
    """A new timing in a project that already moves at a few of its own."""
    used = parts.Counter(t for p in project.reach(path) if p != path for t in project.files[p]["times"])
    usual = [t for t, n in used.most_common(3) if n >= 4]
    added = set(parts.facts(path, new)["times"]) - set(parts.facts(path, old)["times"])
    odd = sorted(t for t in added if 60 <= t <= 1200 and t not in used)
    return (odd, usual) if odd and usual else ([], [])


def shell_writes(command, paths):
    """Keep literal writes separate. Other commands in the shell can mention unrelated UI."""
    for match in intent_gate.HEREDOC.finditer(command):
        before = command[command.rfind("\n", 0, match.start()) + 1:match.start()]
        header = re.split(r";|&&|\|\|", before)[-1] + " " + re.split(r";|&&|\|\|", match[3], 1)[0]
        for target in sorted(intent_gate.shell_targets(header) & paths.keys()):
            yield paths[target], "", match[4]
    targets = {name.strip("\"'"): path for name, path in paths.items()}
    for line in intent_gate.HEREDOC.sub("", command).splitlines():
        if not re.search(r"\b(?:echo|printf)\b", line):
            continue
        try:
            args = shlex.shlex(line, posix=True, punctuation_chars=";&|>")
            args.whitespace_split = True
            words = []
            for token in args:
                if token in (";", "&&", "||", "&"):
                    words = []
                elif token in (">", ">>", "|"):
                    if token == "|" and next(args, "") != "tee":
                        break
                    name = next(args, "")
                    if name == "-a":
                        name = next(args, "")
                    if name in targets and words and words[0] in ("echo", "printf"):
                        yield targets[name], "", "\n".join(words[1:])
                    words = []
                else:
                    words.append(token)
        except ValueError:  # incomplete or multiline quoting
            continue


def additions(event):
    """Use the same project paths as the intent check for patch and shell edits."""
    tool, data = event.get("tool_name"), event.get("tool_input") or {}
    if tool not in ("Bash", "apply_patch"):
        yield from memory.added_text(event)
        return
    command = str(data.get("command") or data.get("input") or "")
    paths = intent_gate.ui_paths(tool, event.get("cwd") or ".", command, "")
    if not intent_gate.is_patch(tool, command):
        if paths:
            yield from shell_writes(command, paths)
        return
    for path, old, new in memory.added_text(event):
        if path in paths or not intent_gate.UI_FILE.search(path):
            yield path, old, new


def changes(event, root):
    """Like memory.added_text, with paths inside the project and shell-written files named."""
    for path, old, new in additions(event):
        full = os.path.realpath(os.path.join(event.get("cwd") or ".", path))
        inside = os.path.relpath(full, root)
        if inside.startswith(("..", store.FOLDER + os.sep)) or parts.SKIP_FILES.search(inside):
            continue
        yield inside, old, new, parts.CODE.search(inside) and store_read(full)


def store_read(path):
    try:
        with open(path, errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def excuse(folder, state, name):
    path = os.path.join(folder, REASON_FILE) if folder else ""
    try:
        if os.path.getmtime(path) < state["started"]:
            return ""
    except OSError:
        return ""
    return next((l.strip() for l in store_read(path).splitlines() if re.match(rf"\W*{re.escape(name)}\W+\w", l)), "")


def main():
    event = json.load(sys.stdin)
    name, cwd = event.get("hook_event_name"), event.get("cwd") or "."
    path = store.session_file(event, "parts")
    state = store.load_state(path, NEW)
    state["started"] = state["started"] or time.time() - 1

    if name == "SessionStart":
        project = parts.Project(cwd)
        shared = [p for p in project.parts() if p["shared"]]
        if len(shared) >= 3:
            memory.context(name, f"This project has {len(shared)} shared components. Before making a new one, look: "
                                 f"{COMMAND} parts \"<what it is, such as button>\"")
    elif name == "PreToolUse":
        root, mode = parts.project_root(cwd), store.settings(cwd)["components"]
        if mode == "off":
            return
        todo = [c for c in changes(event, root) if parts.CODE.search(c[0]) or parts.VALUES.search(c[0])]
        if not todo:
            return
        project, notes = parts.Project(cwd), []
        for file, old, new, current in todo:
            clear, unclear = judge(project, file, old, new, current or "")
            if mode == "remind":
                clear, unclear = [], clear + unclear
            for part, existing in clear:
                folder = store.find(cwd)
                reason = excuse(folder, state, part["name"])
                if part["name"] in state["allowed"]:
                    continue
                if reason:
                    state["allowed"].append(part["name"])
                    store.log(folder, "agent", "Made a new component although one exists. " + reason)
                    continue
                folder = store.create(cwd)
                print(json.dumps({"hookSpecificOutput": {
                    "hookEventName": name, "permissionDecision": "deny",
                    "permissionDecisionReason": HELD.format(
                        name=part["name"], existing=existing_line(existing), command=COMMAND,
                        reason=os.path.join(folder, REASON_FILE), job=existing["job"] or existing["name"])}}))
                store.save_state(path, state)
                return
            for part, existing in unclear:
                key = existing["name"] if part["name"].startswith("a plain") else f"{part['name']}:{existing['name']}"
                if key not in state["told"]:
                    notes.append((key, f"{part['name']} in {file} may repeat {existing_line(existing)}\n"
                                       "  Use it if it does the same job. Keep them apart if they only look alike."))
            typed = [(v, n) for v, n in typed_values(project, file, old, new) if f"value:{n}" not in state["told"]]
            if typed:
                notes.append((f"value:{typed[0][1]}", "Already named in this project: " + ", ".join(
                    f"{value} is {named}" for value, named in typed[:5]) + ". Use the name, so it changes everywhere at once."))
                state["told"] += [f"value:{n}" for _, n in typed[1:]]
            odd, usual = odd_times(project, file, old, new)
            if odd and "times" not in state["told"]:
                notes.append(("times", f"This project mostly moves at {', '.join(f'{t}ms' for t in usual)}. You typed {', '.join(f'{t}ms' for t in odd[:3])}. "
                                       "Use one of its own, unless this movement has a reason to differ."))
        room = MOST_TOLD - len([t for t in state["told"] if not t.startswith("value:")])
        notes = notes[:max(min(room, 2), 0)]
        if notes:
            state["told"] += [key for key, _ in notes]
            memory.context(name, "prodesign noticed, for you to judge:\n" + "\n".join("- " + text for _, text in notes))
    store.save_state(path, state)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # a broken check must never block someone's work
        print(f"prodesign component check skipped: {error}", file=sys.stderr)
    sys.exit(0)
