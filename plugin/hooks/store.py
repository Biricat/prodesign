"""The .prodesign folder: what the user said, and what was decided.

decisions.jsonl  shared with the project. Entries are replaced, never deleted.
owners.json      shared. Who has the last word in each area, and who leads.
log.jsonl        the user's own words and the questions they answered. Stays on
                 this computer unless the user shares it: .prodesign/.gitignore
                 keeps it out of git.
shape.json       shared. Who uses it, how they get in, what things are called.
settings.json    how strict each check is, and which devices to use.

The same files in the home folder (~/.prodesign) are personal: they count in every
project for this person only, and win over the project's settings.
"""
import datetime
import functools
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile

FOLDER, OLD_FOLDER = ".prodesign", ".prouxui"  # the name until 29 December 2026
SECRETS = re.compile(
    r"\b(?:sk|pk|rk|ghp|gho|github_pat|xox[abpr])[-_][\w-]{12,}|\bAKIA\w{16}\b"
    r"|(?<=password)\s*(?:is|[:=])\s*\S+|(?<=token)\s*[:=]\s*\S+|\beyJ[\w-]{20,}[\w.-]*", re.I
)
MACHINE_MESSAGE = re.compile(
    r"\s*(?:<(?:task-notification|agent-message|system-reminder|cross-session-message|ci-monitor-event|"
    r"side-sessions-event|subagent_notification|turn_aborted|hook_prompt|environment_context|automation_run)|\[SYSTEM NOTIFICATION|Another (?:Claude|Codex) session sent)", re.I
)


def project_root(cwd):
    root = here = os.path.realpath(cwd or ".")
    while os.path.dirname(here) != here:
        if os.path.exists(os.path.join(here, ".git")) or os.path.isdir(os.path.join(here, FOLDER)) or os.path.isdir(os.path.join(here, OLD_FOLDER)):
            return here
        here = os.path.dirname(here)
    return root


def real_path(path, cwd, command=""):
    """Where a file named in a shell command really is, after its variables and its cd. None if that cannot be told."""
    # Up to the last place that writes it: whatever happens before any of them may move it.
    written = [m.start() for m in re.finditer(r"(?:>|\btee\b(?:\s+-a)?)\s*[\"']?" + re.escape(path), command)] or [command.rfind(path)]
    before = command[:written[-1] if written[-1] >= 0 else None]
    # D=$(mktemp -d) is not known yet, but it is always a new place in the temporary folder.
    # Not with a template of its own, such as mktemp ./page.XXXX, or when the command moves that folder.
    if not re.search(r"\bTMPDIR=", before):
        temporary = tempfile.gettempdir()
        made = r"mktemp(?:\s+-[dqu]+|\s+-t\s+[\w.-]+)*\s*"
        before = re.sub(rf"\$\(\s*{made}\)|`\s*{made}`", lambda _: os.path.join(temporary, "new"), before) + f"\nTMPDIR={temporary}"
    given = {}
    for name, value in re.findall(r"(?:^|[\s;&(])(\w+)=[\"']?([^\s\"';&]*)", before) + [
            (name, "$") for names in re.findall(r"\bfor\s+(\w+)|\bread\b([^;&|\n]*)", before) for name in re.findall(r"\w+", " ".join(names))]:
        given[name] = value if given.get(name, value) == value else "$"  # set twice: which one counts cannot be told

    def filled(text):
        for _ in range(3):
            for name, value in given.items():
                text = re.sub(rf"\$\{{?{name}\b\}}?", lambda _: value, text)
        return os.path.expanduser(text.strip("\"'"))
    here = cwd or "."
    moves = re.findall(r"(?:^|[\s;&(])cd\s+([\"']?[^\s;&|\"')]+)", before)
    # Back again, a cd that may only count inside brackets, or one between two writes: where it ends cannot be told.
    if re.search(r"\bcd\s+-(?=[\s;&|)]|$)|\b(?:pushd|popd)\b", before) or moves and (len(written) > 1 or re.search(r"[(`]", before)):
        return None
    for moved in moves:
        here = os.path.join(here, filled(moved))
    full = os.path.join(here, filled(path))
    return None if "$" in full or "`" in full else os.path.realpath(full)


def in_project(path, cwd, command=""):
    """False for files clearly outside the project, such as test pages in a temporary folder."""
    full = real_path(path, cwd, command)
    return full is None or full.startswith(project_root(cwd) + os.sep)


def ignored(root, files):
    """Which project-relative paths Git ignores, including files in another checkout."""
    @functools.lru_cache(None)
    def nested(folder):
        return folder and (os.path.exists(os.path.join(root, folder, ".git")) or nested(os.path.dirname(folder)))

    # A path inside a submodule can make Git reject the entire batch. Keep
    # those out of the query, and let Git consult the index for tracked files.
    files = set(files)
    if not files:
        return set()
    separate = {path for path in files if nested(os.path.dirname(path))}
    names = {os.fsencode("./" + path): path for path in files - separate}
    try:
        run = subprocess.run(["git", "check-ignore", "--stdin", "-z"], cwd=root,
                             input=b"".join(name + b"\0" for name in names), capture_output=True, timeout=2)
        if run.returncode in (0, 1):
            return separate | {names[name] for name in run.stdout.split(b"\0") if name in names}
    except (OSError, subprocess.SubprocessError):
        pass
    return set()  # Without a working Git checkout, check everything as before.


def command():
    """Claude Code puts the plugin's bin folder on the path. Codex does not."""
    if not os.environ.get("PLUGIN_ROOT") and (os.environ.get("CLAUDE_PLUGIN_ROOT") or shutil.which("prodesign")):
        return "prodesign"
    here = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
    path = os.path.join(here, "bin", "prodesign")
    escaped = "".join(("\\" if ch in '\\"$`' else "") + ch for ch in path)
    return f'python3 "{escaped}"'


SETTINGS = {  # name: (allowed values, the usual one, what it is)
    "cards": (("on", "off"), "on", "suggest a design card on a clear match, once per topic per session"),
    "intent": (("hold", "remind", "off"), "hold", "a big UI change when nobody was asked what it is for"),
    "shape": (("on", "off"), "on", "who uses it, how they get in, what things are called, and whether everything leads somewhere"),
    "direction": (("hold", "remind", "off"), "hold", "a new product built before anyone chose how it is arranged"),
    "evidence": (("on", "off"), "on", "looking for the cause when someone wants a different result, and checking later whether it worked"),
    "components": (("hold", "remind", "off"), "hold", "a second version of a component that exists"),
    "faults": (("on", "off"), "on", "measured faults, sent back before finishing"),
    "claims": (("on", "off"), "on", "facts nobody gave, sent back before finishing"),
    "look": (("on", "off"), "on", "looking at the real screen before finishing"),
    "states": (("on", "off"), "on", "waiting, failing, empty and too much, before finishing"),
    "motion": (("on", "off"), "on", "how controls answer a press, before finishing"),
    "handling": (("on", "off"), "on", "keyboard focus and pasted text on changed local pages"),
    "print": (("on", "off"), "on", "what gets lost when a page is printed or saved as PDF"),
    "colour": (("on", "off"), "on", "colours that stop working, such as text that became hard to read"),
    "type": (("on", "off"), "on", "letters that are cut off, or broken by styling, in any script"),
    "iphone": (("phone", "simulator", "either", "off"), "either", "where pictures of iPhone apps come from"),
    "android": (("phone", "emulator", "either", "off"), "either", "where pictures of Android apps come from"),
}


def moved(place):
    """Decisions saved under the old name move along, whole, the first time they are needed."""
    old, new = os.path.join(place, OLD_FOLDER), os.path.join(place, FOLDER)
    if os.path.isdir(old) and not os.path.exists(new):
        try:
            os.rename(old, new)
        except OSError:
            return old
    return new


def personal():
    return os.environ.get("PRODESIGN_HOME") or moved(os.path.expanduser("~"))


def read_settings(folder):
    if not folder:
        return {}
    try:
        with open(os.path.join(folder, "settings.json")) as f:
            found = json.load(f)
        return {k: v for k, v in found.items() if k in SETTINGS and v in SETTINGS[k][0]}
    except (OSError, ValueError, AttributeError, TypeError):
        return {}


def settings(cwd):
    """The usual values, then the project's, then this person's own."""
    return {**{k: v[1] for k, v in SETTINGS.items()}, **read_settings(find(cwd)), **read_settings(personal())}


def save_setting(folder, name, value):
    os.makedirs(folder, exist_ok=True)
    found = {**read_settings(folder), name: value}
    if value is None:
        del found[name]
    with open(os.path.join(folder, "settings.json"), "w") as f:
        json.dump(found, f, indent=2)
        f.write("\n")


def from_person(prompt):
    """Background agents and notifications also arrive as prompts. They are not the user."""
    return bool(prompt.strip()) and not MACHINE_MESSAGE.match(prompt)


def _location(cwd):
    """Find project memory or where to create it, without crossing a checkout or using personal memory."""
    start = here = os.path.realpath(cwd or ".")
    home = os.path.realpath(os.path.expanduser("~"))
    while here != home:
        folder = moved(here)
        if os.path.isdir(folder):
            return here, folder
        # Worktrees and submodules can have a .git file instead of a directory.
        if os.path.exists(os.path.join(here, ".git")):
            return here, None
        parent = os.path.dirname(here)
        if parent == here:
            break
        here = parent
    return start, None


def find(cwd):
    """The nearest .prodesign in this checkout, or None."""
    return _location(cwd)[1]


def create(cwd):
    root, folder = _location(cwd)
    if folder:
        return folder
    folder = os.path.join(root, FOLDER)
    os.makedirs(folder, exist_ok=True)
    protect(folder)
    return folder


def protect(folder):
    """Private log and safe merging, also for a folder that lost these files."""
    if os.path.realpath(folder) == os.path.realpath(personal()):
        return os.makedirs(folder, exist_ok=True)  # not in a project, so nothing to share or merge
    if not os.path.exists(os.path.join(folder, ".gitignore")):
        share_log(folder, False)
    else:
        with open(os.path.join(folder, ".gitignore")) as f:
            older = not {"looks/", "sketches/"} <= set(f.read().split())
        if older:
            share_log(folder, log_is_shared(folder))
    if not os.path.exists(os.path.join(folder, ".gitattributes")):
        with open(os.path.join(folder, ".gitattributes"), "w") as f:
            f.write("*.jsonl merge=union\n")  # keep both sides when two people add entries
    if not os.path.exists(os.path.join(folder, "owners.json")):
        first = next((e["who"] for e in read(folder, "decisions.jsonl") if e.get("by") == "user" and e.get("who")), "")
        save_owners(folder, {"lead": first or person(folder), "areas": {}})


def owners(folder):
    try:
        with open(os.path.join(folder, "owners.json")) as f:
            found = json.load(f)
        return {"lead": str(found.get("lead") or ""), "areas": dict(found.get("areas") or {})}
    except (OSError, ValueError, AttributeError, TypeError):
        return {"lead": "", "areas": {}}


def save_owners(folder, found):
    with open(os.path.join(folder, "owners.json"), "w") as f:
        json.dump(found, f, indent=2, ensure_ascii=False)
        f.write("\n")


def owner(folder, area):
    """Who has the last word. Areas nobody owns belong to the lead."""
    found = owners(folder)
    return found["areas"].get(str(area or "").lower()) or found["lead"]


def same(one, other):
    return one.strip().casefold() == other.strip().casefold()


def person(cwd):
    """The name git uses for this person. Self-declared, so it informs and does not prove."""
    try:
        run = subprocess.run(["git", "config", "user.name"], cwd=cwd, capture_output=True, text=True, timeout=5)
        return run.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def share_log(folder, shared):
    with open(os.path.join(folder, ".gitignore"), "w") as f:
        f.write(("" if shared else "log.jsonl\n") + "no-question.txt\nnew-part.txt\nlooks/\nsketches/\n")


def log_is_shared(folder):
    try:
        with open(os.path.join(folder, ".gitignore")) as f:
            return "log.jsonl" not in f.read().split()
    except OSError:
        return True  # nothing keeps it out of git


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def read(folder, name):
    entries = []
    try:
        with open(os.path.join(folder, name), errors="replace") as f:
            for line in f:
                try:
                    entry = json.loads(line)
                except ValueError:
                    continue
                if isinstance(entry, dict):
                    entries.append(entry)
    except OSError:
        pass
    return entries


def append(folder, name, entry):
    protect(folder)
    with open(os.path.join(folder, name), "a") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def message(text):
    return SECRETS.sub("[removed]", text.strip())[:4000]


def log(folder, who, text, at=None):
    text = message(text)
    name = person(folder) if who == "user" else ""
    named = {"name": name} if name else {}
    if text:
        append(folder, "log.jsonl", {"at": at or now(), "who": who, **named, "text": text})


def decisions(folder, everything=False):
    """Current decisions. Each entry gets a state: decided, waiting or declined."""
    raw = read(folder, "decisions.jsonl")
    answers = {e["answers"]: e for e in raw if e.get("answers")}
    entries = [e for e in raw if e.get("id") and e.get("text")]
    for entry in entries:
        answer = answers.get(entry["id"], {})
        entry["state"] = "decided" if not entry.get("waits_for") or answer.get("accepted") else (
            "declined" if answer else "waiting")
    if everything:
        return entries
    replaced = {e.get("replaces") for e in entries if e["state"] == "decided"}
    return [e for e in entries if e["state"] == "decided" and e["id"] not in replaced]


def recent_answers(folder, name, days=7):
    """Answers other people gave to this person's suggestions."""
    since = (datetime.datetime.now().astimezone() - datetime.timedelta(days=days)).isoformat()
    asked = {e["id"]: e for e in decisions(folder, everything=True) if e.get("waits_for") and same(e.get("who", ""), name)}
    return [(asked[a["answers"]], a) for a in read(folder, "decisions.jsonl")
            if a.get("answers") in asked and str(a.get("at", "")) >= since]


def waiting(folder):
    return [e for e in decisions(folder, everything=True) if e["state"] == "waiting"]


def clashes(folder):
    """Current decisions that replaced the same one, which happens when two people work apart."""
    groups = {}
    for entry in decisions(folder):
        if entry.get("replaces"):
            groups.setdefault(entry["replaces"], []).append(entry)
    return [group for group in groups.values() if len(group) > 1]


def source(entry):
    if entry.get("trying"):
        return f"being tried until {entry.get('check_on')}"
    if entry.get("tried"):
        return "tried: " + entry["tried"]
    if entry.get("by") != "user":
        return "guess, not confirmed"
    return entry.get("who") or "user"


def plain(text):
    return " ".join(re.findall(r"\w+", text.lower()))


def was_said(folder, words):
    wanted = plain(words)
    return bool(wanted) and any(f" {wanted} " in f" {plain(e.get('text', ''))} " for place in (folder, personal()) if place
                                for e in read(place, "log.jsonl") if e.get("who") == "user")


def new_id(folder, text):
    taken = {e["id"] for e in decisions(folder, everything=True)}
    salt = 0
    while True:
        found = hashlib.sha256(f"{text}{now()}{salt}".encode()).hexdigest()[:4]
        if found not in taken:
            return found
        salt += 1


def session_file(event, kind):
    root = (
        os.environ.get("PLUGIN_DATA")
        or os.environ.get("CLAUDE_PLUGIN_DATA")
        or os.path.join(tempfile.gettempdir(), "prodesign")
    )
    os.makedirs(root, exist_ok=True)
    session = str(event.get("session_id") or "cwd:" + project_root(event.get("cwd")))
    if event.get("agent_id"):
        session += "\0" + str(event["agent_id"])
    key = hashlib.sha256(session.encode()).hexdigest()[:24]
    return os.path.join(root, f"{key}-{kind}.json")


def load_state(path, default):
    try:
        with open(path) as f:
            return {**default, **json.load(f)}
    except (OSError, ValueError):
        return dict(default)


def save_state(path, state):
    with open(path + ".tmp", "w") as f:
        json.dump(state, f)
    os.replace(path + ".tmp", path)
