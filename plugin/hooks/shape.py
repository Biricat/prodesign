"""The shape of a product, settled before anything is drawn: who uses it, how each
of them gets in, what the things in it are called, and what the days are like.

It is one small file, .prodesign/shape.json. The agent writes it, this checks it.
Names come from the project itself. There is no list of right or wrong words here.
"""
import json
import os
import re

import claims
import parts
import store

FILE = "shape.json"
DAYS = {"first": "the first time, when nothing is there yet", "usual": "a usual day", "wrong": "the day it goes wrong"}
EXAMPLE = """{
  "people": [{"who": "<a person or group>", "moment": "<when and where they reach for it>", "gets_in": "<what they do to start, step by step>", "needs": []}],
  "things": [{"name": "<what everyone calls it>", "means": "<what it is>", "not": ["<another word that must not be used for it>"], "shared": true}],
  "days": {"first": "<what they see before there is anything>", "usual": "<what happens on a usual day>", "wrong": "<what goes wrong most, and what they do then>"}
}"""
HOW = f"""needs: everything a person must have or set up first, such as an account, an app or a password. Not the link itself, or a phone. Be honest, it is the most common reason people never start. If the user named it themselves, write {{"what": "...", "said": "<their exact words>"}}.
shared: true when one person changes it and another has to see that.
Only for one page that people just read: {{"simple": "<why nothing more is needed>"}}"""

ACCOUNT = re.compile(r"\b(?:sign[- ]?(?:in|up)|log[- ]?(?:in|on)|create (?:an |your )?account|register|password)\b", re.I)
HAS_ACCOUNT = re.compile(r"account|sign|log ?in|log ?on|password|e-?mail|regist|member", re.I)
OBVIOUS = re.compile(r"\W*(?:(?:the|a|an|their|own|any)\s+)*(?:shared\s+)?(?:link|phone|computer|browser|web browser|tablet|internet|wi-?fi|home wi-?fi)\b[^.]{0,60}", re.I)
KEPT_HERE = re.compile(r"\blocalStorage\b|\bindexedDB\b|\bAsyncStorage\b|\bMMKV\b|\bUserDefaults\b|@AppStorage\b|\bSharedPreferences\b|"
                       r"\bgetSharedPreferences\b|\bHive\.|\bpreferencesDataStore\b|\bModelContainer\b|\.modelContainer\(")
GOES_OUT = re.compile(r"\bfetch\(|\baxios\b|XMLHttpRequest|WebSocket|EventSource|supabase|firebase|firestore|URLSession|CloudKit|cloudKit|"
                      r"\bhttp\.(?:get|post|put)\(|\bDio\(|Retrofit|HttpClient|\btrpc\b|useMutation|\bprisma\b|convex|pocketbase|\bktor\b", re.I)


def load(folder):
    try:
        with open(os.path.join(folder or "", FILE)) as f:
            found = json.load(f)
        return found if isinstance(found, dict) else None
    except (OSError, ValueError):
        return None


def rows(shape, name):
    found = (shape or {}).get(name)
    return [r for r in found if isinstance(r, dict)] if isinstance(found, list) else []


def text(value):
    return " ".join(str(value or "").split())


def needs(person):
    found = person.get("needs")
    return [n if isinstance(n, dict) else {"what": n} for n in (found if isinstance(found, list) else [found] if found else [])]


def read(folder):
    """(missing, to ask, guesses). Nothing missing and nothing to ask means it is settled."""
    shape = load(folder)
    if shape is None:
        there = os.path.exists(os.path.join(folder or "", FILE))
        return ["the file cannot be read, it is not valid JSON" if there else "there is no shape yet"], [], []
    if text(shape.get("simple")):
        return [], [], [f"it is one page to read: {text(shape['simple'])}"]
    missing, ask, guesses = [], [], []
    people, things, days = rows(shape, "people"), rows(shape, "things"), shape.get("days")
    days = days if isinstance(days, dict) else {}
    if not people:
        missing.append("people: who uses it")
    for person in people:
        who = text(person.get("who"))
        if not who or "<" in who:
            missing.append("people: a name or group for each")
            continue
        for key, what in (("moment", "when they reach for it"), ("gets_in", "how they get in")):
            if not text(person.get(key)) or "<" in text(person.get(key)):
                missing.append(f"{who}: {what}")
        if "needs" not in person:
            missing.append(f"{who}: needs, [] if truly nothing")
        for need in needs(person):
            if OBVIOUS.fullmatch(text(need.get("what"))) and not HAS_ACCOUNT.search(text(need.get("what"))):
                continue
            if not (need.get("said") and store.was_said(folder, str(need["said"]))):
                ask.append((who, text(need.get("what"))))
        if text(person.get("gets_in")):
            guesses.append(f"{who} gets in like this: {text(person['gets_in'])}")
    if not things:
        missing.append("things: what is in it, and what each is called")
    for thing in things:
        if not text(thing.get("name")) or not text(thing.get("means")):
            missing.append(f"{text(thing.get('name')) or 'a thing'}: a name and what it means")
        if len(people) > 1 and not isinstance(thing.get("shared"), bool):
            missing.append(f"{text(thing.get('name'))}: shared, true or false, because several people use this")
    names = [text(t.get("name")).lower() for t in things]
    for name in sorted({n for n in names if n and names.count(n) > 1}):
        missing.append(f"{name}: two different things have this name")
    for thing in things:
        for other in thing.get("not") or []:
            if text(other).lower() in names:
                missing.append(f"{text(other)}: it is one thing's name, and also a word not to use for {text(thing.get('name'))}")
    for key, what in DAYS.items():
        if not text(days.get(key)) or "<" in text(days.get(key)):
            missing.append(f"days, {key}: {what}")
    guesses += [f"{text(t.get('name'))} is what everyone calls {text(t.get('means'))}" for t in things[:3] if text(t.get("name"))]
    return missing, ask, guesses


def settled(folder):
    missing, ask, _ = read(folder)
    return not missing and not ask


def report(cwd):
    """The answer to `prodesign shape`. Returns (words, worked)."""
    folder = store.find(cwd)
    missing, ask, guesses = read(folder)
    place = os.path.join(folder or os.path.join(store.project_root(cwd), store.FOLDER), FILE)
    if missing:
        return "\n".join([f"NOT READY: {place}", *[f"  {m}" for m in missing[:10]], "", "Write it like this:", EXAMPLE, HOW,
                          f"Fill it from what the user said and what the project has. Then run: {store.command()} shape"]), False
    if ask and sum(e.get("who") == "user" for e in store.read(folder, "log.jsonl")) < 2:
        return ("TOO EARLY. The user has only made a request and has not been asked anything yet. First ask one question about the people: who this is for, "
                "and what usually goes wrong for them, or when they reach for it. Not about accounts, hosting or anything technical: the answer may settle "
                "that by itself. Then end your turn."), False
    if ask:
        by = {}
        for who, what in ask:
            by.setdefault(what, []).append(who)
        lines = ["ASK FIRST. The user never said that people have to have this:"]
        lines += [f"  {', '.join(who)}: {what}" for what, who in by.items()]
        lines += ["", "Look for a way in that needs nothing, such as a link that already knows whose it is. If there is a good one, change the "
                  "shape and go on.", "If not, ask the user this one question and end your turn: is it fine that they need it? Say what each answer leads "
                  "to. Put their exact words in \"said\"."]
        return "\n".join(lines), False
    shape = load(folder)
    lines = ["SHAPE, settled well enough to draw", *[f"  {g}" for g in guesses]]
    if rows(shape, "things"):
        lines += ["Use these names everywhere: on screen, in code and in your messages."]
    lines += [tell(folder)]
    return "\n".join(l for l in lines if l), True


def tell(folder):
    """What the user should hear, so that a wrong guess shows before it is built."""
    people = rows(load(folder), "people")
    ways = {}
    for person in people:
        ways.setdefault(text(person.get("gets_in")), []).append(text(person.get("who")))
    if not ways:
        return ""
    return ("Tell the user in one plain line, above your question, how people get in, so they can correct it: "
            + "; ".join(f"{', '.join(who)}: {way}" for way, who in ways.items())[:400])


def brief(folder):
    """One or two lines for a new session."""
    shape = load(folder)
    names = [f"{text(t.get('name'))}" + (f" (never {', '.join(map(text, t['not'][:4]))})" if isinstance(t.get("not"), list) and t["not"] else "")
             for t in rows(shape, "things") if text(t.get("name"))]
    ways = [f"{text(p.get('who'))}: {text(p.get('gets_in'))}" for p in rows(shape, "people") if text(p.get("gets_in"))]
    lines = (["What things are called here: " + "; ".join(names)[:300]] if names else []) + (["How people get in: " + "; ".join(ways)[:300]] if ways else [])
    return "\n".join(lines + [f"The whole shape: {os.path.join(folder, FILE)}"]) if lines else ""


def readable(line):
    """Words for people, not a class name or a key in code."""
    return bool(re.match(r"[^\w]*[A-Z\u00c0-\u00de0-9]", line)) or line.endswith((".", "!", "?", "…"))


def count(word, path, content):
    lines = claims.visible(path, content).split("\n")
    page = path.lower().endswith((".html", ".htm", ".astro"))
    pattern = re.compile(rf"(?<![\w-]){re.escape(word)}(?:e?s)?(?![\w-])", re.I)
    return [line[:90] for line in lines if (page or readable(line)) and pattern.search(line)]


def drifted(folder, root, before, now):
    """Where this session's work left the agreed shape. Yields (key, what to say)."""
    shape = load(folder)
    if not shape:
        return
    shown = {f: t for f, t in now.items() if claims.SHOWN.search(f) and not parts.SKIP_FILES.search(f)}
    for thing in rows(shape, "things"):
        for other in thing.get("not") if isinstance(thing.get("not"), list) else []:
            for path, content in shown.items():
                found = count(text(other), path, content)
                if text(other) and len(found) > len(count(text(other), path, before.get(path) or "")):
                    yield f"name:{other}", (f"{path} says \"{found[-1]}\". Here a {text(thing.get('name'))} is always called that, never \"{text(other)}\". "
                                            "Unless it means something else in this place, use the agreed name")
                    break
    people = rows(shape, "people")
    if people and not any(HAS_ACCOUNT.search(text(n.get("what"))) for p in people for n in needs(p)):
        for path, content in shown.items():
            lines = [l for l in claims.visible(path, content).split("\n") if len(l) < 90 and (readable(l) and ACCOUNT.search(l))]
            old = [l for l in claims.visible(path, before.get(path) or "").split("\n") if len(l) < 90 and (readable(l) and ACCOUNT.search(l))]
            if len(lines) > len(old) and not re.search(r"\b(?:no|without|never|don'?t)\b", lines[-1], re.I):
                yield "account", (f"{path} says \"{lines[-1]}\", but it was agreed that people need nothing to get in. Take it out, or ask the user")
                break
    shared = [text(t.get("name")) for t in rows(shape, "things") if t.get("shared") is True]
    here = [f for f, t in now.items() if claims.SHOWN.search(f) and KEPT_HERE.search(t) and not KEPT_HERE.search(before.get(f) or "")]
    if shared and here and not any(GOES_OUT.search(t) for t in now.values()) and not leaves(root, now):
        yield "only here", (f"{here[0]} keeps things on one device, and nothing in the project sends them anywhere. But {', '.join(shared[:3])} "
                            "should be seen by others, and each person would only see their own copy. Share it for real, or tell the user "
                            "plainly, first thing in your reply, that this version works on one device only")


def leaves(root, known):
    """Does any other file of the project send or fetch data?"""
    for file in parts.Project(root).files:
        if file not in known:
            try:
                with open(os.path.join(root, file), errors="replace") as f:
                    if GOES_OUT.search(f.read(parts.MAX_BYTES)):
                        return True
            except OSError:
                continue
    return False
