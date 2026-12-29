#!/usr/bin/env python3
"""Holds a sizeable UI change until the user has been asked what it is for.

Works as a hook in Claude Code and Codex. It relies on what happened in the
conversation (a question was asked, the user replied), not on what the agent
says it did. Small edits pass. Any internal failure lets the change through.
"""
import functools
import json
import os
import re
import sys
import time
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import evidence  # noqa: E402
import parts  # noqa: E402
import shape  # noqa: E402
import store  # noqa: E402

NEW_SCREEN = 200  # words and symbols: a page, not a label
YOUNG = 3  # with fewer shared components than this, a project has no look of its own yet

EXTENSIONS = r"\.(?:html?|css|scss|sass|less|jsx|tsx|vue|svelte|astro|swift|dart|kt|xaml|storyboard|xib)"
UI_FILE = re.compile(EXTENSIONS + r"$", re.I)
FLUTTER_TEST = re.compile(r"(?:^|/)test/(?:[^/]+/)*[^/]+_test\.dart$")
UI_NAME = rf"""(?:"[^"\n]+{EXTENSIONS}"|'[^'\n]+{EXTENSIONS}'|[^\s"'<>|;&()]+{EXTENSIONS}\b)"""
PATCH_FILE = re.compile(r"^\*\*\* (Add|Update|Delete) File: (.+)$", re.M)
SHELL_WRITE = re.compile(  # > page.html, tee page.html, sed -i ... page.html
    r"(?:>{1,2}\s*|\btee\s+(?:-a\s+)?|\bsed\s+(?:-\w+\s+)*-i[^\n]*?\s)(" + UI_NAME + ")", re.I
)
SCRIPT_WRITE = re.compile(r"write_text|writeFile|\.write\(|open\([^)]*,\s*[\"'][wa]", re.I)
SCRIPT_TARGET = re.compile(r"(?:=\s*|open\(\s*|Path\(\s*|writeFile(?:Sync)?\(\s*)([\"'][^\"'\n]+" + EXTENSIONS + r"[\"'])", re.I)
SHELL_RUNS = re.compile(r"(?:^|[\s;&|(`])(?:\S*/)?(?:bash|sh|zsh|dash|ksh|eval|source|ssh|xargs|\.)\s")
SCRIPT_RUNS = re.compile(r"(?:^|[\s;&|(`])(?:\S*/)?(?:python[\d.]*|node|deno|bun|tsx|ruby|perl|php|osascript|swift|uv|npx)\s|(?:^|[\s;&|(`])\.{0,2}/\S+", re.I)
LIVE = re.compile(r"(?<!\\)(?:\$\(|`)")  # a command inside other words, which the shell does run
CODE_RUNS = re.compile(r"os\.system|subprocess|popen|child_process|execSync", re.I)
HEREDOC = re.compile(r"<<-?\s*([\"']?)(\w+)\1([^\n]*)\n(.*?)^[ \t]*\2[ \t]*$", re.S | re.M)
QUOTED = re.compile(r"(?:(?<=\s)|^)#[^\n]*|'[^']*'|\"(?:\\.|[^\"\\])*\"", re.S | re.M)
EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "apply_patch", "Bash"}
FREE_SIZE = 80  # changed words and symbols allowed in a session before intent is needed
REASON_FILE = "no-question.txt"
GO_AHEAD = re.compile(
    r"\b(?:no|without|skip(?: the)?) questions?\b|\bdon'?t ask\b|\bjust (?:build|make|do|ship) it\b|\byou decide\b", re.I)
NEW = {"started": 0, "asked": False, "answered": False, "size": 0, "held": 0, "go_ahead": False, "result": ""}

HELD = """prodesign is holding this change. It creates or largely rewrites UI, and the user has not been asked what it is for.

Do this now:
1. Use what you already found in the project. Do not ask for anything you can look up.
2. Tell the user in one line what you understood.
3. Ask ONE question: the one whose answer would change this design most. About the people and their moment. How it is stored, hosted or signed in to can wait. Everyday words, two to four options that lead to different results, and what each leads to.
4. End your turn and wait. No plan, no second question, no other edits, and no need to explain this check.

The hold lifts when the user replies.
Only if the request already says who this is for and what should be different for them, or the user told you to go ahead without questions, write that reason in {reason} and try again.{known}"""


def read(path):
    try:
        with open(path, errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def pieces(text):
    return Counter(re.findall(r"\w+|[^\w\s]", text))


def change_size(old, new):
    """Changed words and symbols. Lines would not do: one line can hold a whole page."""
    before, after = pieces(old), pieces(new)
    return max(sum((after - before).values()), sum((before - after).values()))


def patch_changes(patch, paths):
    """Check each file on its own. A SwiftUI import in one cannot turn the others into screens."""
    sections = PATCH_FILE.split(patch)
    for i in range(1, len(sections), 3):
        action, name, body = sections[i:i + 3]
        name = name.strip()
        if name not in paths or action == "Delete":
            continue
        if not parts.is_interface(name, body):
            # A small patch may omit an existing native screen's imports.
            path = paths[name]
            if action != "Update" or not os.path.isabs(path) or not os.path.isfile(path):
                continue
            with open(path, errors="replace") as source:
                if not parts.is_interface(name, source.read(parts.MAX_BYTES)):
                    continue
        old, new = [], []
        for line in body.splitlines():
            if line.startswith("+"):
                new.append(line[1:])
            elif line.startswith("-"):
                old.append(line[1:])
        yield action, name, change_size("\n".join(old), "\n".join(new))


def shell_text(command):
    """The command without words that only mention writing a page: a message in quotes, or text for another program.
    When a shell may run those words after all, everything stays."""
    if any(CODE_RUNS.search(m.group(4)) or not m.group(1) and LIVE.search(m.group(4)) for m in HEREDOC.finditer(command)):
        return command
    bare = HEREDOC.sub(lambda m: "<<" + m.group(2) + m.group(3) + "\n", command)

    def said(match):
        words = match.group()
        if words.startswith("#"):
            return " "
        runs = words.startswith('"') and LIVE.search(words)
        # An earlier grep pattern or message can contain a literal '(' or
        # 'cd' without changing directories. Keep quoted paths and values.
        if not runs and re.search(r"[(`]|\bcd\s+", words) and not re.search(r"(?:\bcd\s+|=)$", match.string[:match.start()]):
            return '""'
        return words if runs or not SHELL_WRITE.search(words) else '""'
    bare = QUOTED.sub(said, bare)
    return command if SHELL_RUNS.search(bare) else bare


def script_runs(command):
    """Whether something in it can run a script, so that code in it is more than words."""
    bare = HEREDOC.sub(lambda m: "<<" + m.group(2) + m.group(3) + "\n" + ("" if m.group(1) or not LIVE.search(m.group(4)) else m.group(4)), command)
    bare = QUOTED.sub(lambda m: m.group() if m.group().startswith('"') and LIVE.search(m.group()) else " ", bare)
    return bool(SCRIPT_RUNS.search(bare) or SHELL_RUNS.search(bare))  # a shell can start one in turn


def shell_targets(shell):
    targets = SHELL_WRITE.findall(shell)
    # tee can send the same page to a test and a product file.
    for args in re.findall(r"\btee[ \t]+([^<>\n;|&()]*)", shell):
        targets.extend(re.findall(r"(?:^|\s)(" + UI_NAME + r")(?=\s|$)", args, re.I))
    return set(targets)


def is_patch(tool, command):
    # Codex reports a patch directly. A shell can also run apply_patch, or
    # merely quote an example in documentation.
    return tool == "apply_patch" or (tool == "Bash" and "*** Begin Patch" in command
                                    and re.search(r"\bapply_patch\b", shell_text(command)))


# run.py starts a fresh process per event. Several checks in that process
# ask about the same shell command, so share the one Git query.
@functools.lru_cache(maxsize=1)
def ui_paths(tool, cwd, command, path):
    """UI targets of this tool call, with their resolved paths when known."""
    shell, scripts = "", set()
    if is_patch(tool, command):
        targets = [p.strip() for _, p in PATCH_FILE.findall(command)]
    elif tool == "Bash":
        # Resolve redirects in the same shell text that identified them. A
        # previous heredoc's Dart calls are not subshells around a cd.
        shell = shell_text(command)
        if SCRIPT_WRITE.search(command) and script_runs(command):
            scripts.update(SCRIPT_TARGET.findall(command))
        targets = shell_targets(shell) | scripts
    else:
        targets = [path]
    targets = [p for p in targets if UI_FILE.search(p.strip("\"'"))]
    if not targets:
        return {}
    root = store.project_root(cwd)
    paths = {p: store.real_path(p, cwd, command if p in scripts else shell) for p in targets}
    inside = {}
    for p, full in paths.items():
        if full and full.startswith(root + os.sep):
            relative = os.path.relpath(full, root)
            if not FLUTTER_TEST.search(relative):
                inside[p] = relative
    ignored = store.ignored(root, inside.values())
    return {p: full or p for p, full in paths.items() if full is None or p in inside and inside[p] not in ignored}


def ui_change(event):
    """How much UI this tool call would change."""
    tool, data, cwd = event.get("tool_name"), event.get("tool_input") or {}, event.get("cwd") or "."
    command = str(data.get("command") or data.get("input") or "")
    path = str(data.get("file_path") or "")
    paths = ui_paths(tool, cwd, command, path)
    if not paths:
        return 0
    if is_patch(tool, command):
        return sum(size for _, _, size in patch_changes(command, paths))
    if tool == "Bash":
        return change_size("", command) if any(parts.is_interface(t.strip("\"'"), command) for t in paths) else 0
    if not parts.is_interface(path, read(os.path.join(cwd, path)) + str(data)):
        return 0
    if tool == "Write":
        return change_size(read(os.path.join(cwd, path)), str(data.get("content") or ""))
    edits = data.get("edits") or [data]
    return sum(change_size(str(e.get("old_string") or ""), str(e.get("new_string") or "")) for e in edits)


def excuse(folder, state):
    """A written reason counts only in the session that wrote it."""
    path = os.path.join(folder, REASON_FILE) if folder else ""
    try:
        fresh = os.path.getmtime(path) >= state["started"]
    except OSError:
        return ""
    return read(path).strip() if fresh else ""


def hold(event, state):
    folder = store.create(event.get("cwd"))
    known = [f"- {e['text']}" for e in store.decisions(folder) if e.get("by") == "user"][-8:]
    reason = (evidence.HELD if state["result"] else HELD).format(
        words=state["result"], reason=os.path.join(folder, REASON_FILE),
        known="\n\nAlready decided by the user, so do not ask about it:\n" + "\n".join(known) if known else "",
    )
    state["held"] += 1
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason,
    }}))


SHAPE = """First, before any drawing, settle the shape: who uses this, how each of them gets in, what things are called, and what the days are like. Write {file}:
{example}
{how}
Take it from what the user said. Your guesses are fine, they will be shown to the user. Then run: {command} shape
It says what is missing, and whether something has to be asked first.
"""

CHOOSE = """prodesign is holding this new screen. The project has no look of its own yet, and nobody has chosen how the screen is arranged. That is easy to choose now and expensive to change later.

{shape}Do this now, with the real content and plain grey HTML, for a phone app too. Rough is fine. Save three files in {sketches}/:
1. usual.html: the page you would make without thinking. The user will not see it.
2. Two others that work in different ways, each because of something true about these people or this moment. Different means what comes first, what sits together, or how people get to their part. Colours do not count.
Then run: {command} options <first> <second> --usual <usual> --because "<why the first>" --because "<why the second>" --for "<screen name>"{wide}
It measures whether they really differ, and makes one picture to show the user.

Only if the user already chose an arrangement, or wants it built without choosing, write that reason in {reason} and try again."""


CHOOSE_LOOK = """prodesign is holding this new screen. The arrangement is chosen, but this product has no look of its own yet, and what you would use now is the look you give everything.

List facts about the product: its subject and what it is made of, the moment people use it, what is at stake. Turn them into two different looks for the chosen arrangement ({chosen}), in colour, as HTML sketches in {sketches}/, for a phone app too. Add usual-look.html, the look you would give anyone. Use typefaces the platform has, and respect the user's own rules.
Then run: {command} options <first> <second> --usual <usual look> --look --because "<facts, so what is visible>" --because "<facts, so what is visible>" --for "{screen}"{wide}
It measures whether they really differ, and makes one picture to show the user.

Only if the user already chose a look, or wants it built without choosing, write that reason in {reason} and try again."""


def new_screen(event):
    """The file this call would create, when it is a whole new screen of the product."""
    tool, data, cwd = event.get("tool_name"), event.get("tool_input") or {}, event.get("cwd") or "."
    command = str(data.get("command") or data.get("input") or "")
    paths = ui_paths(tool, cwd, command, str(data.get("file_path") or ""))

    def new(path):
        return (UI_FILE.search(path) and not path.endswith((".css", ".scss")) and store.FOLDER not in path.split("/")
                and not os.path.exists(os.path.join(cwd, path)))

    if is_patch(tool, command):
        # A large update beside a new one-line file is still an update.
        return sum(size for action, p, size in patch_changes(command, paths)
                   if action == "Add" and new(paths[p])) >= NEW_SCREEN
    elif tool == "Bash":
        # Include scripts such as Path(...).write_text as well as redirects.
        paths = [full for target, full in paths.items() if parts.is_interface(target.strip("\"'"), command)]
    elif tool != "Write":
        return False
    return any(new(p) for p in paths)


def young(cwd):
    """No look to follow: few shared components, few screens."""
    project = parts.Project(cwd)
    screens = [f for f in project.files if parts.CODE.search(f) and project.files[f]["parts"]]
    pages = [f for f in os.listdir(project.root) if f.endswith((".html", ".htm"))]
    return len([p for p in project.parts() if p["shared"]]) < YOUNG and len(screens) + len(pages) < 4


def shape_first(folder, wanted):
    if wanted["shape"] == "off" or shape.settled(folder):
        return ""
    return SHAPE.format(file=os.path.join(folder, shape.FILE), example=shape.EXAMPLE, how=shape.HOW, command=store.command())


WAITING = """prodesign is holding this screen. You showed the user two {what} for "{screen}", and they have not chosen yet. An answer about something else is not a choice.

Ask again in one short line, with the picture, and end your turn: {picture}
If their words do choose, or leave it to you, save that: {command} chose <A or B>{look} --for "{screen}" --said "<their exact words>"
"""


def shown(folder, made):
    """Options the user has seen and not answered: (screen, kind), or None."""
    place = os.path.join(folder or "", "looks", "options")
    for name in sorted(os.listdir(place)) if os.path.isdir(place) else []:
        if name.endswith(".json"):
            kind = "look" if name.endswith("-look.json") else "direction"
            try:
                with open(os.path.join(place, name)) as f:
                    screen = str(json.load(f).get("name") or "")
            except (OSError, ValueError, AttributeError):
                continue
            if screen and not any(e.get(kind) for e in made):
                return screen, kind
    return None


def undecided(event, state, size, mode, reason):
    """Which choice is still missing: "direction", "look" or nothing."""
    folder = store.find(event.get("cwd"))
    if reason and shown(folder, store.decisions(folder, everything=True) if folder else []):
        reason = ""  # they were asked, so only they can answer
    if mode == "off" or state["go_ahead"] or reason or size < NEW_SCREEN or not new_screen(event):
        return ""
    folder = store.find(event.get("cwd"))
    made = store.decisions(folder, everything=True) if folder else []
    missing = next((kind for kind in ("direction", "look") if not any(e.get(kind) for e in made)), "")
    return missing if missing and young(event.get("cwd")) else ""


def answered(event):
    """The question tool can also be dismissed. Only a real answer counts."""
    found = [event.get("tool_response"), event.get("tool_input")]
    return any(isinstance(f, dict) and f.get("answers") for f in found)


def main():
    event = json.load(sys.stdin)
    name, path = event.get("hook_event_name"), store.session_file(event, "intent")
    state = store.load_state(path, NEW)
    state["started"] = state["started"] or time.time() - 1

    if name == "UserPromptSubmit":
        prompt = str(event.get("prompt") or "")
        if store.from_person(prompt):
            wanted = evidence.wants_a_result(prompt) if store.settings(event.get("cwd"))["evidence"] == "on" else ""
            if wanted and not state["result"]:
                state["result"] = wanted
                if not GO_AHEAD.search(prompt):
                    print(json.dumps({"hookSpecificOutput": {"hookEventName": name, "additionalContext": evidence.first(store.find(event.get("cwd")), wanted)}}))
            state["go_ahead"] = state["go_ahead"] or bool(GO_AHEAD.search(prompt))
            state["answered"] = state["answered"] or state["asked"] or state["go_ahead"]
    elif name == "PostToolUse" and event.get("tool_name") == "AskUserQuestion":
        if answered(event):
            state["asked"] = state["answered"] = True
    elif name == "Stop":
        state["asked"] = state["asked"] or "?" in str(event.get("last_assistant_message") or "")
    elif name == "PreToolUse" and event.get("tool_name") in EDIT_TOOLS:
        wanted = store.settings(event.get("cwd"))
        mode = wanted["intent"]
        size = ui_change(event)
        if mode != "off" and size and not state["answered"] and state["size"] + size > FREE_SIZE:
            folder = store.find(event.get("cwd"))
            reason = excuse(folder, state)
            if not reason and mode == "remind":
                state["answered"] = True
                print(json.dumps({"hookSpecificOutput": {"hookEventName": name, "additionalContext": (
                    "This is a sizeable UI change and the user was not asked what it is for. Consider one question first.")}}))
                state["size"] += size
                store.save_state(path, state)
                return  # one message at a time
            elif not reason:
                hold(event, state)
                store.save_state(path, state)
                return
            if reason:
                state["answered"] = True
                store.log(folder, "agent", "Did not ask before changing the UI. Reason: " + reason)
        mode = wanted["direction"]
        excused = excuse(store.find(event.get("cwd")), state)
        missing = undecided(event, state, size, mode, excused)
        if not missing and mode == "off" and undecided(event, state, size, "hold", excused) == "direction":  # not choosing between two is fine
            first = shape_first(store.create(event.get("cwd")), wanted)
            if first:
                store.save_state(path, state)
                print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": (
                    "prodesign is holding this first screen of a new product.\n" + first + "Then try again.\nOnly if the user wants it built without this, "
                    f"write that reason in {os.path.join(store.find(event.get('cwd')), REASON_FILE)} and try again.")}}))
                return
        if missing:
            if mode == "remind":
                state["go_ahead"] = True
                print(json.dumps({"hookSpecificOutput": {"hookEventName": name, "additionalContext": (
                    "This is the first screen of a product with no look yet. Consider showing the user two arrangements first.")}}))
            else:
                folder = store.create(event.get("cwd"))
                store.save_state(path, state)
                asked = shown(folder, store.decisions(folder, everything=True))
                if asked and asked[1] == missing:
                    screen, kind = asked
                    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": WAITING.format(
                        what="looks" if kind == "look" else "arrangements", screen=screen, command=store.command(), look=" --look" if kind == "look" else "",
                        picture=os.path.join(folder, "looks", "options", (re.sub(r"[^\w-]+", "-", screen).strip("-") or "screen") + ("-look" if kind == "look" else "") + ".png"))}}))
                    return
                print(json.dumps({"hookSpecificOutput": {
                    "hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": (CHOOSE if missing == "direction" else CHOOSE_LOOK).format(
                        shape=shape_first(folder, wanted) + "\n" if shape_first(folder, wanted) else "",
                        screen=next((e["direction"] for e in reversed(store.decisions(folder)) if e.get("direction")), ""),
                        chosen=os.path.join(folder, "looks", "options"),
                        sketches=os.path.join(folder, "sketches"), command=store.command(), reason=os.path.join(folder, REASON_FILE),
                        wide=" (add --wide for a tool used on a computer)")}}))
                return
        state["size"] += size
    store.save_state(path, state)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # a broken check must never block someone's work
        print(f"prodesign intent check skipped: {error}", file=sys.stderr)
    sys.exit(0)
