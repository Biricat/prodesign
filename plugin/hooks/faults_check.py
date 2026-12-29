#!/usr/bin/env python3
"""Sends work back when this session's UI changes brought in a fault that can be proven,
or a fact that neither the user nor the project gave.

Remembers how each file looked before the session touched it, so old faults are
never blamed on the agent. Runs as a hook in Claude Code and Codex. Any internal
failure lets the agent finish.
"""
import hashlib
import json
import os
import re
import shlex
import shutil
import sys
import tempfile
from types import SimpleNamespace
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import areas  # noqa: E402
import claims  # noqa: E402
import evidence  # noqa: E402
import faults  # noqa: E402
import feel  # noqa: E402
import intent_gate  # noqa: E402
import look  # noqa: E402
import parts  # noqa: E402
import parts_check  # noqa: E402
import render  # noqa: E402
import shape  # noqa: E402
import states  # noqa: E402
import store  # noqa: E402
import walk  # noqa: E402

UI = re.compile(r"\.(?:html?|css|scss|tsx|jsx|vue|svelte|astro|swift|dart|kt)$")
NEW = {"before": {}, "done": "", "sent": 0, "told": [], "said": [], "taken": None, "seen": None, "light": "", "asked_phone": False, "result": "", "tries": 0}
MOST_SENT = 2  # per user message
MAX_PAGES = 3
REWORK = 300  # words and symbols: once a page was seen, fixing what was found is not a reason to start over


def fingerprint(root, files):
    return hashlib.sha256("".join(f + parts_check.store_read(os.path.join(root, f)) for f in sorted(files)).encode()).hexdigest()


def checked_changes(root, before):
    """Changes to check, and plain pages they affect. Ask Git once for both."""
    candidates = []
    if any(f.endswith(".css") for f in before):
        for folder in sorted({os.path.dirname(f) for f in before} | {""}):
            full = os.path.join(root, folder)
            for name in sorted(os.listdir(full))[:200] if os.path.isdir(full) else []:
                if name.endswith((".html", ".htm")):
                    candidates.append(os.path.join(folder, name))
    ignored = store.ignored(root, set(before).union(candidates))
    changed = {f: old for f, old in before.items() if f not in ignored
               and os.path.exists(os.path.join(root, f)) and parts_check.store_read(os.path.join(root, f)) != (old or "")}
    pages = [f for f in changed if f.endswith((".html", ".htm"))]
    sheets = [os.path.basename(f) for f in changed if f.endswith(".css")]
    if sheets and len(pages) < MAX_PAGES:
        folders = {os.path.dirname(f) for f in changed} | {""}
        for page in candidates:
            if page not in ignored and page not in pages and os.path.dirname(page) in folders:
                text = parts_check.store_read(os.path.join(root, page))
                if any(s in text for s in sheets):
                    pages.append(page)
    return changed, [p for p in pages if "{{" not in parts_check.store_read(os.path.join(root, p))][:MAX_PAGES]


def as_it_was(root, before):
    """A stand-in for the project before this session: links to everything, with the old files put back."""
    mirror = tempfile.mkdtemp(prefix="prodesign-before-")
    folders = {""}
    for path in before:
        while path:
            path = os.path.dirname(path)
            folders.add(path)
    for folder in sorted(folders, key=len):
        os.makedirs(os.path.join(mirror, folder), exist_ok=True)
        real = os.path.join(root, folder)
        for name in os.listdir(real) if os.path.isdir(real) else []:
            inner = os.path.normpath(os.path.join(folder, name))
            if inner not in folders and inner not in before:
                os.symlink(os.path.join(real, name), os.path.join(mirror, inner))
    for path, text in before.items():
        if text is not None:
            with open(os.path.join(mirror, path), "w") as f:
                f.write(text)
    return mirror


def key(fault):
    return fault["rule"], fault["text"] or fault["where"]


def contrast(fault):
    """So that text which was too pale and got paler counts as new."""
    found = re.match(r"contrast ([\d.]+)", fault["detail"])
    return float(found.group(1)) if found else 0


def new_on_pages(root, pages, before, cached=None):
    found, mirror = [], None
    try:
        for page in pages:
            now = cached[page] if cached and page in cached else render.measure("file://" + os.path.join(root, page))
            if not now["proven"]:
                continue  # nothing to compare
            old_file = None
            if page not in before or before[page] is not None:
                if mirror is None:
                    mirror = as_it_was(root, before)
                old_file = os.path.join(mirror, page)
            old = {}
            for fault in render.measure("file://" + old_file)["proven"] if old_file and os.path.exists(old_file) else []:
                old[key(fault)] = min(contrast(fault), old.get(key(fault), 99))
            found += [{**f, "kind": "proven", "where": f"{page} {f['where']}"} for f in now["proven"] if key(f) not in old or contrast(f) < old[key(f)] - 0.1]
    finally:
        if mirror:
            shutil.rmtree(mirror, ignore_errors=True)
    return found


def since_seen(root, changed, state):
    """How much of how it looks has changed since someone last opened a picture of it."""
    size = 0
    for file, old in changed.items():
        text = parts_check.store_read(os.path.join(root, file))
        if UI.search(file) and parts.is_interface(file, text):
            size += intent_gate.change_size((state["seen"] or {}).get(file, old or ""), text)
    return size


OPEN = ("It shows how it looks, its other moments such as waiting and failing, and how it answers a press. Open the pictures it names: taking "
        "them is not looking at them. Then fix everything in one go.")


def to_see(root, cwd, changed, wanted, state, pages):
    """What to say when a sizeable change was never seen by anyone."""
    if wanted["look"] == "off" or since_seen(root, changed, state) <= (REWORK if state["seen"] else intent_gate.FREE_SIZE):
        return ""
    if pages:
        return f"Nobody has seen this page since it changed. Run: {store.command()} see {pages[0]}\n{OPEN}" if render.browser() else ""
    shown = [f for f in changed if UI.search(f)]
    project = parts.Project(cwd)
    if any(faults.is_web(project, f) for f in shown):
        return (f"Nobody has seen this since it changed. If the app can run here, start it and use: {store.command()} see <address of the page>\n"
                f"{OPEN}\nIf it cannot, tell the user plainly that nobody has seen it.")
    if state["asked_phone"]:
        return ""
    for kind, code in (("iphone", (".swift", ".tsx", ".jsx", ".dart")), ("android", (".kt", ".tsx", ".jsx", ".dart"))):
        if any(f.endswith(code) for f in shown) and look.connected(kind, wanted[kind]):
            state["asked_phone"] = True  # once a session: building for a phone takes time
            return ("Nobody has seen this on a phone, and one is connected. Tell the user so, and offer to look: they put the app on it, open "
                    f"the screen, and say when you may take a picture. Only then: {store.command()} look {kind} --said \"<their exact words>\"\n"
                    "Never take a picture of their phone before that. It shows whatever is on it.")
    return ""


def router_major(text, locked=False):
    """Read a direct constraint or a resolved version, never an upper bound or another package's version."""
    section = "packages" if locked else "dependencies"
    block = re.search(rf"^{section}:[^\n]*\n((?:[ \t].*\n|\n)*)", text + "\n", re.M)
    if not block:
        return 0
    entry = re.search(r"^( +)go_router:[ \t]*([^#\n]*)((?:\n\1 +.*)*)", block[1], re.M)
    if not entry:
        return 0
    value = entry[2].strip()
    if locked or not value:
        version = re.search(r"^ +version: *(.*)", entry[3], re.M)
        value = version[1] if version else ""
    major = re.match(r"""['"]? *(?:\^|>=?)? *(\d{1,4})\b""", value)
    return int(major[1]) if major else 0


def router_code(text):
    """SDK hosts and GoRoute builders. Keep nested routes' named arguments separate."""
    hosts, routes = set(), set()
    if not any(word in text for word in ("GoRoute", "MaterialApp", "CupertinoApp")):
        return hosts, routes
    tokens = [t for t in re.findall(r"""//[^\n]*|/\*.*?\*/|'''[\s\S]*?'''|"{3}.*?"{3}|'(?:\\.|[^'\\])*'|"(?:\\.|[^"\\])*"|\w+|\S""",
                                   text, re.S) if not t.startswith(("//", "/*"))]
    imports, stack = {}, []
    for i, word in enumerate(tokens):
        if word == "import" and i + 1 < len(tokens):
            prefix = tokens[i + 3] if i + 3 < len(tokens) and tokens[i + 2] == "as" else ""
            imports.setdefault(prefix, set()).add(tokens[i + 1].strip("'\""))
        if word in ("(", "{", "["):
            stack.append(None)
            if word != "(" or not i or tokens[i - 1] not in ("GoRoute", "MaterialApp", "CupertinoApp", "router"):
                continue
            at = i - 3 if i >= 3 and tokens[i - 2:i] == [".", "router"] else i - 1
            prefix = tokens[at - 2] if at >= 2 and tokens[at - 1] == "." else ""
            packages = imports.get(prefix, ())
            if tokens[at] == "GoRoute" and "package:go_router/go_router.dart" in packages:
                stack[-1] = {}
            for ui in ("Material", "Cupertino"):
                if tokens[at] == ui + "App" and f"package:flutter/{ui.lower()}.dart" in packages:
                    hosts.add(ui)
        elif stack and word in (")", "}", "]"):
            args = stack.pop()
            if args and "builder" in args and "pageBuilder" not in args:
                routes.add((args.get("path"), tuple(tokens[args["builder"]:args.get("end", i)])))
        elif stack and stack[-1] is not None:
            args = stack[-1]
            if word == ":" and i and tokens[i - 1] == "path" and i + 1 < len(tokens):
                args["path"] = tokens[i + 1]
            if word == ":" and i and tokens[i - 1] in ("builder", "pageBuilder"):
                args[tokens[i - 1]] = i + 1
            if word == "," and "builder" in args:
                args.setdefault("end", i)
    return hosts, routes


def app_sources(lib):
    """Stay inside one package and cap both the walk and each read."""
    budget = 500
    for folder, dirs, files in os.walk(lib):
        if "pubspec.yaml" in files or ".git" in dirs or ".git" in files:
            dirs.clear()
            continue
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in parts.SKIP_DIRS and not (Path(folder) / d).is_symlink())
        budget -= 1
        for name in sorted(files):
            if not name.endswith(".dart") or parts.SKIP_FILES.search(name):
                continue
            if budget <= 0:
                return
            budget -= 1
            path = Path(folder) / name
            if not path.is_symlink() and path.is_file():
                try:
                    with path.open(errors="replace") as source:
                        yield path, source.read(parts.MAX_BYTES)
                except OSError:
                    continue
        if budget <= 0:
            return


def router_hint(root, changed, texts):
    """Only look for the other half of a split app after a relevant edit in that package."""
    packages = {}
    for file, old in changed.items():
        if not file.endswith((".dart", "pubspec.yaml")):
            continue
        path = Path(root) / file
        if path.name == "pubspec.yaml":
            if router_major(texts[file]) >= 18 > router_major(old or ""):
                packages.setdefault(path.parent, None)
        elif file.endswith(".dart") and "lib" in Path(file).parts:
            hosts, routes = router_code(texts[file])
            if not hosts and not routes:
                continue
            before_hosts, before_routes = router_code(old or "")
            if hosts - before_hosts or routes - before_routes:
                package = next(parent.parent for parent in path.parents if parent.name == "lib")
                packages[package] = file if routes - before_routes else packages.get(package)
    for package, route in packages.items():
        spec, lock, lib = package / "pubspec.yaml", package / "pubspec.lock", package / "lib"
        if spec.is_symlink() or lib.is_symlink() or not spec.is_file():
            continue
        declared = router_major(parts_check.store_read(spec))
        locked = router_major(parts_check.store_read(lock), True) if not lock.is_symlink() and lock.is_file() else 0
        if max(declared, locked) < 18:
            continue
        hosts = set()
        for path, text in app_sources(lib):
            found, routes = router_code(text)
            hosts.update(found)
            if routes and not route:
                route = path.relative_to(root)
            if route and hosts:
                ui = sorted(hosts)[0]
                return (f"Check iPhone Back in {route}. With go_router 18 or later, a GoRoute builder under Flutter's {ui}App "
                        f"can lose the edge swipe. Use pageBuilder to return {ui}Page(key: state.pageKey, child: ...). "
                        "Cancel a slow swipe, then complete one. The first should keep the draft and the second should go back one screen.")
    return ""


def in_app_code(cwd, changed, texts, wanted, state):
    """What can be told from the code alone, said once."""
    says = []
    if wanted["faults"] == "on" and "router swipe" not in state["told"]:
        hint = router_hint(parts.project_root(cwd), changed, texts)
        if hint:
            state["told"].append("router swipe")
            says.append(hint)
    missing = [m for f, old in changed.items() for m in states.forgotten(f, old or "", texts[f])] if wanted["states"] == "on" else []
    missing = [m for m in missing if m["rule"] + m["where"].split(":")[0] not in state["told"]]
    state["told"] += [m["rule"] + m["where"].split(":")[0] for m in missing]
    if missing:
        says.append("Moments this code seems to forget:\n" + "\n".join(faults.say(m) for m in missing[:6])
                    + "\nFor each one that can really happen, say what is going on and what the person can do. Leave out the ones that cannot.")
    dead = [d for f, old in changed.items() for d in walk.new_dead_taps(f, old or "", texts[f])] if wanted["shape"] == "on" else []
    if dead and "dead taps" not in state["told"]:
        state["told"].append("dead taps")
        says.append("These can be tapped, and nothing happens:\n" + "\n".join(faults.say(d) for d in dead[:6])
                    + "\nMake each one work, take it out, or show plainly that it is not ready.")
    silent = [s for f, old in changed.items() for s in feel.new_silent_taps(f, old or "", texts[f])] if wanted["motion"] == "on" else []
    if silent and "silent taps" not in state["told"]:
        state["told"].append("silent taps")
        shared = [p for p in parts.Project(cwd).parts() if p["shared"] and p["job"] == "button" and parts.is_plain(p["name"])]
        says.append("These show nothing while a finger is on them, so people press again:\n" + "\n".join(faults.say(s) for s in silent[:5])
                    + (f"\n{shared[0]['name']} in {shared[0]['path']} may already do this. Use it where it does the same job." if shared else ""))
    return says


def all_tries(cwd):
    folder = store.find(cwd)
    return [e for e in store.decisions(folder, everything=True) if e.get("trying")] if folder else []


def picture_event(event, root, state):
    """Only opening a picture from the captured round counts as seeing that version."""
    tool, data = event.get("tool_name"), event.get("tool_input") or {}
    if tool in ("Read", "view_image") and state.get("capture"):
        image = Path(event.get("cwd") or ".") / (data.get("file_path") or data.get("path") or "")
        if (image.suffix == ".png" and str(image.resolve()).startswith(state["capture"])
                and (tool == "Read" or image.is_file())):
            state["seen"] = state["taken"]
        return
    command = data.get("command") or ""
    if tool != "Bash" or not re.search(r"pro(?:design|uxui)\b", command):
        return
    # Match the program, not instructions quoted in a prompt or printed by cat.
    try:
        shell = shlex.shlex(command.strip(), posix=True, punctuation_chars=True)
        shell.whitespace_split = True
        args = list(shell)
    except ValueError:
        return
    if args[:1] == ["cd"] and args[2:3] == ["&&"]:
        if parts.project_root(os.path.join(event.get("cwd") or ".", args[1])) != root:
            return
        args = args[3:]
    if "\n" in command.strip() or any(re.fullmatch(r"[;&|]+", arg) for arg in args):
        return  # another command might have produced the output
    if args and Path(args[0]).name in ("python", "python3"):
        args = args[1:]
        if args[:1] == ["-B"]:
            args = args[1:]
    if len(args) < 3 or Path(args[0]).name not in ("prodesign", "prouxui") or args[1] not in ("see", "look"):
        return
    result = event.get("tool_response")
    if isinstance(result, str) and result.lstrip().startswith("{"):
        try:
            result = json.loads(result)
        except ValueError:
            return
    if isinstance(result, dict):
        result = result.get("stdout") or result.get("output") or result.get("formatted_output")
    if not isinstance(result, str):
        return
    match = re.search(r"(?m)^(?:SEEN (\d+) times: |LOOK (\d+) at )([\w-]+)\r?$", result)
    if match:
        number = int(match[1] or match[2])
        state["capture"] = str(Path(root) / store.FOLDER / "looks" / match[3] / f"{number:03d}-")
        state["taken"] = {f: parts_check.store_read(os.path.join(root, f)) for f in state["before"] if UI.search(f)}


def main():
    event = json.load(sys.stdin)
    if event.get("hook_event_name") == "Stop":
        with render.shared() as batch:
            return check(event, batch)
    return check(event)


def check(event, batch=None):
    name, cwd = event.get("hook_event_name"), event.get("cwd") or "."
    path = store.session_file(event, "faults")
    state = store.load_state(path, NEW)
    root = parts.project_root(cwd)

    if name == "UserPromptSubmit":
        prompt = str(event.get("prompt") or "")
        if store.from_person(prompt):
            state["sent"] = 0
            state["said"] = (state["said"] + [prompt[:8000]])[-40:]
            wanted = evidence.wants_a_result(prompt)
            if wanted and not state["result"]:
                state["result"], state["tries"] = wanted, len(all_tries(cwd))
    elif name == "PreToolUse":
        for file, _, _, _ in parts_check.changes(event, root):
            full = os.path.join(root, file)
            if (UI.search(file) or claims.READABLE.search(file) or file.lower().endswith(".svg")) and file not in state["before"] and len(state["before"]) < 200:
                state["before"][file] = parts_check.store_read(full)[:parts.MAX_BYTES] if os.path.exists(full) else None
    elif name == "PostToolUse" and event.get("tool_name") == "AskUserQuestion":
        for found in (event.get("tool_response"), event.get("tool_input")):
            if isinstance(found, dict) and found.get("answers"):
                state["said"] += [str(answer) for answer in found["answers"].values()]
                break
    elif name == "PostToolUse":
        picture_event(event, root, state)
    elif name == "Stop":
        if state["sent"] >= MOST_SENT:
            return
        changed, pages = checked_changes(root, state["before"])
        if not changed:
            return
        wanted, found = store.settings(cwd), []
        source = fingerprint(root, changed) + hashlib.sha256(json.dumps(wanted, sort_keys=True).encode()).hexdigest()

        def measurements():
            results = {f: areas.lookup(root, f, wanted, state.get("dependencies", [])) for f in pages}
            return source + "".join(token for token, _ in results.values()), results

        now, results = measurements()
        if now == state["done"]:
            return
        for file, old in changed.items() if wanted["faults"] == "on" else ():
            found += faults.new_in_source(file, old or "", parts_check.store_read(os.path.join(root, file)))
        # Keep the per-session delta and once-only policy here. A previous
        # positive result may predate this edit, so compare it to the old page.
        cached = {}
        for file, (_, hit) in results.items():
            if hit is not None:
                cached[file] = dict(proven=hit["core"], parts=hit["parts"])
        reusable = {}
        if len(pages) == 1 and pages[0] in cached:
            file = pages[0]
            new = file in changed and changed[file] is None
            reusable = {k: v for k, v in cached[file]["parts"].items() if new or not v}
        unseen = to_see(root, cwd, changed, wanted, state, pages)
        if pages and not unseen and wanted["faults"] == "on" and render.browser() and state["light"] != now:
            try:  # a small change: only see whether it broke something
                found += new_on_pages(root, pages, changed, cached)
                state["light"] = now
            except (render.CannotOpen, OSError) as error:
                print(f"prodesign could not measure the page: {error}", file=sys.stderr)
        proven = [f for f in found if f["kind"] == "proven"]
        unsure = [f for f in found if f["kind"] == "look" and f["rule"] not in state["told"]]

        folder = store.find(cwd)
        said = state["said"] + [e.get("text", "") for e in store.read(folder, "log.jsonl") if e.get("who") == "user"] if folder else state["said"]
        texts = {f: parts_check.store_read(os.path.join(root, f)) for f in changed}
        made_up = [c for c in (claims.unsourced(root, state["before"], texts, said) if wanted["claims"] == "on" else []) if f"{c['kind']}:{c['words']}" not in state["told"]]

        words = []
        if made_up:
            words.append("Neither the user nor the project gave these facts:\n" + claims.say(made_up)
                         + "\nIf one came from a page or file you read this session, keep it and name the source.")
            state["told"] += [f"{c['kind']}:{c['words']}" for c in made_up]
        if proven:
            words.append("prodesign measured faults that this session's changes brought in:\n"
                         + "\n".join(faults.say(f) for f in proven[:8])
                         + (f"\n  and {len(proven) - 8} more" if len(proven) > 8 else "")
                         + "\nFix the cause, in the shared component or value if that is where it comes from. Change nothing else. "
                           "If one has to stay, tell the user which and why.")
        if unseen:
            words.append(unseen)
        left = [(k, w) for k, w in shape.drifted(folder, root, state["before"], texts) if k not in state["told"]] if folder and wanted["shape"] == "on" else []
        if left:
            words.append("This leaves what was agreed about the product:\n" + "\n".join(f"  {w}." for _, w in left[:5]))
            state["told"] += [k for k, _ in left[:5]]
        if (state["result"] and wanted["evidence"] == "on" and "no way to know" not in state["told"] and len(all_tries(cwd)) <= state["tries"]
                and any(UI.search(f) for f in changed)):
            state["told"].append("no way to know")
            words.append(evidence.FORGOTTEN.format(words=state["result"], how=evidence.how_to_save()))
        words += in_app_code(cwd, changed, texts, wanted, state)
        words += areas.finish(SimpleNamespace(root=root, cwd=cwd, changed=changed, texts=texts, pages=pages), wanted, state["told"], cached=reusable)
        if batch and batch.files and batch.complete:
            base = Path(root).resolve()
            observed = {str(Path(f).relative_to(base)) for f in batch.files if base in Path(f).parents}
            observed = sorted(observed.difference(pages))
            if observed and len(observed) <= 512 and observed != state.get("dependencies"):
                state["dependencies"] = observed
                # A second Stop for this very edit must not repeat the warning.
                measured = state["light"] == now
                now, _ = measurements()
                if measured:
                    state["light"] = now
        if words:
            if unsure:
                words.append("Also worth a look, not certain:\n" + "\n".join(faults.say(f) for f in unsure[:4]))
                state["told"] += [f["rule"] for f in unsure[:4]]
            state["sent"] += 1
            print(json.dumps({"decision": "block", "reason": "\n\n".join(words)
                              + "\n\nThen write your whole reply to the user again, with what you built and what they still have to "
                                "supply. They may only read your last message."}))
        else:
            state["done"] = now
    store.save_state(path, state)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # a broken check must never block someone's work
        print(f"prodesign faults check skipped: {error}", file=sys.stderr)
    sys.exit(0)
