"""Work out the UX an app needs: its flows and screens, each with the need behind it.

One private folder per exploration. explore.json holds sources and needs, ux.json is a flow
map (see flows.py) whose steps also say who sees them and what is on them.
"""
import datetime
import json
from pathlib import Path
import re
import os
import sys
import tempfile

import audit
import flows
import shape
import store

HOME = audit.SKILLS / "explore"
RESEARCH = ("people", "today", "others", "elsewhere", "dangers")
DESIGN = ("needs", "main-flow", "first-day", "bad-days", "words", "check")
STUDIED, HEARD, LISTED = ("study", "official"), ("review", "forum", "user"), ("listing", "company")
REPORTED = ("news", "organisation")
KINDS = STUDIED + REPORTED + HEARD + LISTED + ("tried",)
READ = ("full", "summary", "snippet")
SURE = {"studied": "studied", "elsewhere": "studied, but in another field", "reported": "reported", "tried": "tried by hand", "heard": "heard from people", "listed": "claimed by a company",
        "said": "your words", "guess": "a guess"}
PARTS = ("title", "text", "small", "list", "do", "ask", "picture", "says")
PLACES = ("phone", "tablet", "computer", "watch", "call", "message", "paper", "place")
DAYS = ("first", "usual", "wrong")
FAULTS = ("Trap", "No return", "No success", "Unreachable", "Not received", "No result")
UNITS = {w: n for n, w in enumerate("one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
                                    "seventeen eighteen nineteen".split(), 1)}
TENS = {w: n * 10 for n, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)}
BIG = {"hundred": 100, "thousand": 1000}
SHARE = re.compile(r"\b(?:half|thirds?|quarters?|twice|doubled?|tripled?|dozens?|hundreds|thousands|millions?|every second|one in [a-z]+)\b", re.I)
VAGUE = re.compile(r"\b(?:most|majority|half|all|always|never|nobody|everyone|often|rarely|causes?|makes? people)\b", re.I)
VALUE = re.compile(r"\{([^{}]+)\}")
SPACED = re.compile(r"(?<![\d.,])\d{1,3}(?:[ \u00a0\u2009\u202f]\d{3})+(?!\d)")
NUMBER = re.compile(r"(?<![\w.])\d[\d.,]*\d|(?<![\w.])\d")
FILLER = re.compile(r"(?i:\blorem\b|\bipsum\b)|\bTODO\b|\bTBD\b|<[A-Za-z][^<>]*>")
# These mean something to JavaScript, so a page can't use them as names.
RESERVED = ("__proto__", "constructor", "prototype", "hasOwnProperty", "toString", "valueOf")


def add(commands):
    parser = commands.add_parser("explore", help="work out the UX an app needs, as screens to walk through")
    parser.set_defaults(run=run)
    steps = parser.add_subparsers(dest="step", required=True)
    start = steps.add_parser("start", help="begin with what the user said about the app")
    start.add_argument("request")
    start.add_argument("--for", dest="people", required=True, help="who it is for, and the moment they reach for it")
    start.add_argument("--guess", action="append", default=[], help="something nobody told you, repeat for several")
    steps.add_parser("next", help="read one open area").add_argument("--area")
    source = steps.add_parser("source", help="note something you opened", description=(
        "Give title, url, kind (" + ", ".join(KINDS) + "), read (" + ", ".join(READ) + "), who (people, number and place, "
        "or whose text it is) and says: what it says that matters here, in at most 60 words, with its numbers. "
        "review is a customer's, a review of studies is a study. Add other_field: true if it is about something else than this app. "
        "Give id as well to correct one."))
    source.add_argument("source", metavar="JSON")
    need = steps.add_parser("need", help="save what the UX has to do", description=(
        "Give title, because, so (what the UX does about it) and one of: from (a list of source ids), said (the user's "
        "exact words) or guess: true. How sure it is follows from that. Give id as well to correct one."))
    need.add_argument("need", metavar="JSON")
    drop = steps.add_parser("drop", help="take a source or a need out")
    drop.add_argument("id")
    done = steps.add_parser("done", help="close an area")
    done.add_argument("area")
    done.add_argument("--looked", required=True, help="where you looked")
    done.add_argument("--not", dest="missing", default="", help="what you could not open or find")
    again = steps.add_parser("check", help="open a source again and say what it really says")
    again.add_argument("id", nargs="?")
    again.add_argument("says", nargs="?")
    again.add_argument("--closed", help="it can't be opened again: what happened")
    steps.add_parser("ux", help="check the UX in ux.json")
    steps.add_parser("show", help="make the page people can walk through")
    accept = steps.add_parser("accept", help="the user agreed: hand the UX to the project")
    accept.add_argument("--said", required=True, help="the user's exact words")


def filled(value):
    return isinstance(value, str) and bool(value.strip())


def texts(item, keys, what):
    if not isinstance(item, dict):
        raise ValueError(f"Give the {what} as one JSON object.")
    for key in keys:
        if not filled(item.get(key)):
            raise ValueError(f"Give {key} as words.")


def spelled(text):
    """Numbers written as words, each with the place where it ends. "Two hundred and twenty-five" is one number."""
    total = now = 0
    end, last, before = None, "", ""
    for m in re.finditer(r"[A-Za-z]+", text):
        word = m[0].lower()
        joined = end is not None and re.fullmatch(r"[\s-]+", text[end:m.start()])
        if word == "and" and joined and last in BIG and not re.match(r"\s+[a-z]+\s+" + last + r"\b", text[m.end():], re.I):
            end = m.end()
            continue
        # "a few hundred" is no number, "34 thousand" claims one
        loose = word in BIG and end is None and before not in ("a", "an") and not re.search(r"\d\s*$", text[:m.start()])
        before = word
        if loose or word not in UNITS and word not in TENS and word not in BIG:
            if end is not None:
                yield total + now, end
            total, now, end = 0, 0, None
            continue
        fits = joined and (word in BIG and now or word in UNITS and UNITS[word] < 10 and now >= 20 and now % 10 == 0
                           or now % 100 == 0 and last in BIG and word not in BIG)
        if end is not None and not fits:
            yield total + now, end
            total = now = 0
        if word == "hundred":
            now = (now or 1) * 100
        elif word == "thousand":
            total, now = (now or 1) * 1000, 0
        else:
            now += UNITS.get(word) or TENS[word]
        end, last = m.end(), word
    if end is not None:
        yield total + now, end


def numbers(text):
    """(certain, small). Digits, shares and words from thirteen up claim something. "Two" in words may just be English."""
    certain, small = set(), set()
    text = SPACED.sub(lambda m: re.sub(r"\s", "", m[0]), text)
    found = [(m[0].replace(",", "").rstrip("."), m.end(), True) for m in NUMBER.finditer(text)]
    found += [(str(n), end, n > 12) for n, end in spelled(text)]
    for n, end, claims in found:
        share = re.match(r"\s*(?:%|per ?cent\b)", text[end:], re.I)
        if n != "1" or share:  # a bare 1 is rarely a count
            (certain if claims or share else small).add(n)
    return certain, small


def given(raw, what):
    """JSON somebody wrote by hand. What is wrong with it is said in plain words."""
    try:
        found = json.loads(raw, object_pairs_hook=flows.unique)
        json.dumps(found, ensure_ascii=False).encode("utf-8")
    except json.JSONDecodeError as err:
        raise ValueError(f"{what} is not valid JSON at line {err.lineno}, sign {err.colno}: {err.msg}.") from None
    except UnicodeEncodeError:
        raise ValueError(f"{what} contains a broken character.") from None
    except RecursionError:
        raise ValueError(f"{what} is nested too deeply.") from None
    if not isinstance(found, dict):
        raise ValueError(f"{what} has to be one JSON object.")
    return found


def entry(items, key, what):
    found = next((i for i in items if i["id"] == key), None)
    if not found:
        raise ValueError(f"There is no {what} {key}.")
    return found


def put(data, group, letter, item):
    """Add, or correct the one with the same id."""
    if "id" in item:
        old = entry(data[group], item["id"], group[:-1])
        merged = {**old, **item}
        old.clear()
        old.update(merged)
        return old["id"]
    data["serial"][group] += 1
    item["id"] = letter + str(data["serial"][group])
    data[group].append(item)
    return item["id"]


def merged(data, group, item):
    return {**entry(data[group], item["id"], group[:-1]), **item} if isinstance(item, dict) and "id" in item else item


def save_source(data, item, checked=""):
    texts(item, (), "source")
    item = {k: v for k, v in item.items() if k not in ("checked", "closed")}
    whole = merged(data, "sources", item)
    texts(whole, ("title", "url", "kind", "read", "who", "says"), "source")
    if whole["kind"] not in KINDS:
        raise ValueError("Choose kind from " + ", ".join(KINDS) + ".")
    if whole["read"] not in READ:
        raise ValueError("Choose read from " + ", ".join(READ) + ".")
    if not re.match(r"https?://\S+$", whole["url"]) and whole["kind"] not in ("user", "tried"):
        raise ValueError("Give the address of the page in url.")
    if len(whole["says"].split()) > 60:
        raise ValueError("Give says in at most 60 words, in your own words and with its numbers.")
    old = entry(data["sources"], item["id"], "source") if "id" in item else {}
    if checked:
        item.update(checked=checked, closed="")
    elif any(old.get(k) != whole[k] for k in ("says", "url")):
        item.update(checked="", closed="")  # other words have not been looked up a second time
    return put(data, "sources", "S", item)


def sure(data, need):
    """Follows from the evidence. Nobody can claim it."""
    if need.get("said"):
        return "said"
    used = [s for s in data["sources"] if s["id"] in (need.get("from") or []) and s["read"] != "snippet"]
    kinds = [(s["kind"], s["read"]) for s in used]
    if any(k == "tried" for k, _ in kinds):
        return "tried"
    studies = [s for s in used if s["kind"] in STUDIED]
    if studies:
        return "elsewhere" if all(s.get("other_field") for s in studies) else "studied"
    if any(k in REPORTED for k, _ in kinds):
        return "reported"
    if any(k in HEARD for k, _ in kinds):
        return "heard"
    return "listed" if any(k in LISTED for k, _ in kinds) else "guess"


def known(data, need):
    """What the sources of this need say, and what the user said about the app."""
    return " . ".join([s["says"] + " . " + s["who"] for s in data["sources"] if s["id"] in (need.get("from") or [])]
                    + [need.get("said") or "", data["request"], data["for"]])


def unfounded(data, need):
    """Numbers in the reason that no source of this need contains."""
    return sorted(numbers(need["title"] + " . " + need["because"])[0] - set.union(*numbers(known(data, need))))


def strong(data, need):
    """Large words, and small numbers in words, that no source uses. Only a person can say whether they claim too much."""
    there, here = known(data, need), need["title"] + " . " + need["because"]
    small = numbers(here)[1] - set.union(*numbers(there))
    shares = {w.lower() for w in SHARE.findall(here)} - {w.lower() for w in SHARE.findall(there)}
    if need.get("guess"):  # a guess may say "two tablets", but not "nine of ten" or "a third"
        ends = [end for n, end in spelled(here) if str(n) in small]
        of = re.compile(r"\s+(?:out of|of|in)\s+(?:every\s+)?(?:\d|" + "|".join([*UNITS, *TENS, "a hundred"]) + r")", re.I)
        return sorted(shares | (small if any(of.match(here, e) for e in ends) else set()))
    return sorted({w.lower() for w in VAGUE.findall(here)} - {w.lower() for w in VAGUE.findall(there)} | shares | small)


def save_need(data, folder, item):
    texts(item, (), "need")
    if any(item.get(k) for k in ("from", "said", "guess")):  # a new origin takes the place of the old one
        item = {**{k: None for k in ("from", "said", "guess")}, **item}
    whole = merged(data, "needs", item)
    texts(whole, ("title", "because", "so"), "need")
    if whole.get("said") and not filled(whole["said"]):
        raise ValueError("Give said as the user's exact words.")
    ways = [k for k in ("from", "said", "guess") if whole.get(k)]
    if len(ways) != 1:
        raise ValueError("Say where this need comes from with one of from, said or guess.")
    if whole.get("from"):
        if not isinstance(whole["from"], list):
            raise ValueError("Give from as a list of source ids.")
        for key in map(str, whole["from"]):
            entry(data["sources"], key, "source")
    if whole.get("said") and not store.was_said(folder, whole["said"]):
        raise ValueError("Those words are not in the user's messages. Quote them exactly, or call it a guess.")
    wrong = unfounded(data, whole)
    if wrong:
        raise ValueError(f"No source of this need says {', '.join(wrong)}. Correct the number, or note it in the source where you read it.")
    return put(data, "needs", "N", {k: v for k, v in item.items() if v is not None or "id" in item})


def open_areas(data):
    return [a for a in RESEARCH + DESIGN if a not in data["done"]]


def show_area(data, directory, area):
    waiting = open_areas(data)
    if not waiting:
        print(f"All areas closed. Run {store.command()} explore show.")
        return
    area = area or waiting[0]
    if area not in RESEARCH + DESIGN:
        raise ValueError("Choose an area from " + ", ".join(RESEARCH + DESIGN) + ".")
    print(HOME / "areas" / f"{area}.md", data["request"], data["for"], sep="\n")
    for guess in data["guesses"]:
        print("Guess:", guess)
    if area in DESIGN:
        for n in data["needs"]:
            print(n["id"], f"({SURE[sure(data, n)]})", n["title"], "→", n["so"])
        print("Write the UX in", directory / "ux.json")
    print((HOME / "areas" / f"{area}.md").read_text(encoding="utf-8"))


# The UX

def load_ux(directory):
    path = directory / "ux.json"
    if not path.is_file():
        raise ValueError(f"Write the UX in {path} first. {store.command()} show explore/write-the-ux-file says how.")
    try:
        raw = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        raise ValueError("ux.json has to be saved as UTF-8.") from None
    return flows.validate(given(raw, "ux.json"))


def steps_of(ux):
    for flow, info in ux["flows"].items():
        for name, step in info.get("steps", {}).items():
            yield f"{flow}/{name}", step


def shown_words(value):
    if isinstance(value, dict):
        for v in value.values():
            yield from shown_words(v)
    elif isinstance(value, list):
        for v in value:
            yield from shown_words(v)
    elif isinstance(value, str):
        yield value


def pressed(step):
    """What people can press on this screen. Every other way on is something that happens."""
    for part in step.get("shows", []):
        if isinstance(part, dict):
            if filled(part.get("do")):
                yield part["do"]
            for row in part.get("list", []) if isinstance(part.get("list"), list) else []:
                if isinstance(row, dict) and filled(row.get("do")):
                    yield row["do"]


def form(ux):
    """What is of the wrong kind. Until this is right nothing else can be checked, and no page can be drawn."""
    wrong = []

    def ask(ok, at, what):
        if not ok:
            wrong.append(f"{at}: {what}")
        return ok

    def group(value, at, what, need=True):
        """The entries of an object with usable names."""
        if not ask(isinstance(value, dict) and (value or not need), at, what):
            return []
        for key in value:
            ask(key not in RESERVED, at, f"{key} can't be used as a name")
        return list(value.items())

    def plain(value):
        return filled(value) or isinstance(value, (int, float)) and not isinstance(value, bool)

    for key in ("name", "promise", "ask"):
        ask(key not in ux or filled(ux[key]), key, "words")
    for key, person in group(ux.get("people"), "people", "say who uses it, as an object"):
        if ask(isinstance(person, dict), f"people, {key}", "an object"):
            for field in ("who", "moment", "gets_in"):
                ask(filled(person.get(field)), f"people, {key}", f"give {field}")
            ask("name" not in person or filled(person["name"]), f"people, {key}", "name is words")
            must = person.get("needs")
            ask(isinstance(must, list) and all(filled(x) or isinstance(x, dict) and filled(x.get("what")) for x in must), f"people, {key}",
                "give needs, a list of what they must have first, each in words or as an object with what. [] if nothing")
            ask("<" not in "".join(str(person.get(f)) for f in ("who", "moment", "gets_in")), f"people, {key}", "write it without <")
    for key, day in group(ux.get("days"), "days", "give at least one day to walk through"):
        if ask(isinstance(day, dict) and filled(day.get("story")) and filled(day.get("day")), f"days, {key}", "give day, story and start"):
            ask("<" not in day["story"], f"days, {key}", "write the story without <")
            for who, at in group(day.get("start"), f"days, {key}", "start is an object of people and steps"):
                ask(filled(at), f"days, {key}", f"where does {who} start?")
    for key, value in group(ux.get("values", {}), "values", "an object of names and first values", False):
        ask(plain(value), f"values, {key}", "words or a number")
    for key, value in group(ux.get("left out", {}), "left out", "an object of things and reasons", False):
        ask(filled(value), f"left out, {key}", "give the reason in words")
    tests = ux.get("tests", [])
    ask(isinstance(tests, list) and all(isinstance(x, dict) and filled(x.get("find")) and filled(x.get("how")) for x in tests),
        "tests", "a list of objects with find and how")
    things = ux.get("things", [])
    ask(isinstance(things, list) and all(isinstance(x, dict) and isinstance(x.get("not", []), list) and all(map(filled, x.get("not", [])))
                                         for x in things), "things", "a list of objects with name, means and shared, and not as a list of words")
    for key, flow in group(ux.get("flows"), "flows", "write the usual day first"):
        for name, _ in group(flow.get("steps") or None, f"{key}", "give its steps"):
            step, at = flow["steps"][name], f"{key}/{name}"
            for field in ("who", "screen"):
                ask(filled(step.get(field)), at, "who sees this? Use a name from people" if field == "who" else "name the screen")
            ask(step.get("on", "phone") in PLACES if isinstance(step.get("on", "phone"), str) else False, at, f"on is one of {', '.join(PLACES)}")
            why = step.get("why")
            why = [why] if isinstance(why, str) else why
            ask(isinstance(why, list) and why and all(filled(w) for w in why), at, "why is it there? Name needs, or give a reason in words")
            for label, spec in group(step.get("go", {}), at, "go is an object of what happens and where it leads", False):
                if isinstance(spec, dict):
                    ask(filled(spec.get("to")), f"{at}, {label}", "say with to where it leads. To stay here, name this step")
                    for who, target in group(spec.get("tells", {}), f"{at}, {label}", "tells is an object of people and steps", False):
                        ask(filled(target), f"{at}, {label}", f"tells {who} what? Name a step")
                    for k, v in group(spec.get("set", {}), f"{at}, {label}", "set is an object of names and values", False):
                        ask(plain(v), f"{at}, {label}", f"set {k} to words or a number")
            shows = step.get("shows")
            if not ask(isinstance(shows, list) and shows, at, "say what is on it with shows, a list"):
                continue
            for part in shows:
                if not ask(isinstance(part, dict) and any(k in PARTS for k in part), at, f"a part is one of {', '.join(PARTS)}"):
                    continue
                for field in ("title", "text", "small", "do", "ask", "picture", "says", "keeps"):
                    ask(field not in part or filled(part[field]), at, f"{field} is words")
                if "list" in part:
                    rows = part["list"]
                    ask(isinstance(rows, list) and rows and all(filled(x) or isinstance(x, dict) and filled(x.get("name")) and all(
                        k not in x or filled(x[k]) for k in ("detail", "do", "picture")) for x in rows), at,
                        "list is a list of rows, each words or an object with name, detail, do, picture in words")
                ask("ask" in part or not {"options", "keeps", "value"} & set(part), at, "options, keeps and value belong to an ask in the same part")
                ask("options" not in part or isinstance(part["options"], list) and part["options"] and all(map(filled, part["options"])), at,
                    "options is a list of words")
                value = part.get("value", "")
                ask(value == "" or plain(value) or isinstance(value, list) and all(map(filled, value)), at, "value is words, a number or a list of words")
    return wrong


def shape_of(ux):
    """What `prodesign shape` wants to know, taken from the UX."""
    days = {d["day"]: d["story"] for d in reversed(list(ux["days"].values())) if d["day"] in DAYS}
    people = [{k: p[k] for k in ("who", "moment", "gets_in", "needs")} for p in ux["people"].values()]
    return {"people": people, "things": ux.get("things", []), "days": days}


def check_ux(data, ux):
    """(faults, open points). Faults are certain, open points are for the person who writes it."""
    faults, open_points = [], []
    for issue in flows.check(ux)[0]:
        line = " · ".join(filter(None, (issue["kind"], issue["at"], issue["text"])))
        if issue["kind"] in FAULTS:
            faults.append(line)
        elif issue["kind"] != "Note":
            open_points.append(line)
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / "shape.json").write_text(json.dumps(shape_of(ux)), encoding="utf-8")
        there = {d["day"] for d in ux["days"].values()}
        faults.extend(m for m in shape.read(folder)[0]  # a missing day is said below, once
                      if not any(m.startswith(f"days, {d}:") and d not in there for d in DAYS))
    people, nodes, needs = ux.get("people"), dict(steps_of(ux)), {n["id"] for n in data["needs"]}
    used = set()
    for at, step in nodes.items():
        if step.get("who") not in people:
            faults.append(f"{at}: who sees this? Use a name from people")
        parts = step["shows"]
        for label in pressed(step):
            if label not in step.get("go", {}):
                faults.append(f'{at}: "{label}" can be pressed and leads nowhere')
        filler = next((w for w in shown_words(parts) if FILLER.search(w)), None)
        if filler:
            faults.append(f'{at}: "{filler}" is filler. Write what would really stand there')
        why = [step["why"]] if isinstance(step["why"], str) else step["why"]
        for w in why:
            if re.fullmatch(r"N\d+", str(w)) and w not in needs:
                faults.append(f"{at}: there is no need {w}")
            used.add(w)
        for label, spec in step.get("go", {}).items():
            tells = spec.get("tells", {}) if isinstance(spec, dict) else {}
            for who, target in tells.items():
                if who not in people or target not in nodes or nodes[target].get("who") != who:
                    faults.append(f"{at}, {label}: tells {who} → {target} is no step of that person")
    left = ux.get("left out", {})
    for n in data["needs"]:
        if n["id"] not in used and not filled(left.get(n["id"])):
            faults.append(f'{n["id"]} {n["title"]}: no screen does this. Add it, or say why not under "left out"')
    days = ux["days"]
    for key in DAYS:
        if not any(d["day"] == key for d in days.values()):
            faults.append(f'days: one with "day": "{key}" is missing')
    for name, day in days.items():
        for who, at in day["start"].items():
            if at not in nodes or nodes[at].get("who") != who:
                faults.append(f"days, {name}: {who} → {at} is no step of that person")
    values = ux.get("values", {})
    for at, step in nodes.items():
        kept = {p.get("keeps") for p in step["shows"]}
        for name in {v for w in [step["screen"], *step.get("go", {}), *shown_words(step["shows"])] for v in VALUE.findall(w)} | {k for k in kept if k}:
            if name not in values:
                faults.append(f'{at}: give {name} a first value under "values"')
    for n in data["needs"]:
        large = strong(data, n)
        if large:
            open_points.append(f'{n["id"]} says "{", ".join(large)}". ' + ("How would a guess know?" if n.get("guess") else "Do its sources?"))
        wrong = unfounded(data, n)
        if wrong:
            faults.append(f'{n["id"]}: no source says {", ".join(wrong)}')
    cited = {s for n in data["needs"] for s in (n.get("from") or [])}
    for s in data["sources"]:
        if s.get("closed") and s["id"] in cited:
            open_points.append(f'{s["id"]} {s["title"]}: could not be opened again. {s["closed"]}')
        elif s["id"] in cited and not s.get("checked") and s["kind"] != "user":
            open_points.append(f'{s["id"]} {s["title"]}: not opened a second time. {store.command()} explore check {s["id"]}')
    return faults, open_points


def page(data, ux, faults):
    """Everything the walkthrough needs, as data. The page itself has no look of its own on purpose."""
    needs = [{**n, "sure": SURE[sure(data, n)]} for n in data["needs"]]
    cited = {s for n in data["needs"] for s in (n.get("from") or [])}
    whole = {
        "name": ux.get("name") or data["request"], "promise": ux.get("promise", ""), "request": data["request"], "for": data["for"],
        "guesses": data["guesses"], "people": ux.get("people", {}), "days": ux.get("days", {}), "flows": ux["flows"],
        "left": ux.get("left out", {}), "values": ux.get("values", {}), "ask": ux.get("ask", ""), "tests": ux.get("tests", []), "needs": needs,
        "sources": [s for s in data["sources"] if s["id"] in cited],
        "missing": [d["not"] for d in data["done"].values() if d.get("not")],
        "unfinished": len(faults), "open": open_areas(data),
    }
    raw = json.dumps(whole, ensure_ascii=False).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    return (HOME / "assets" / "walkthrough.html").read_text(encoding="utf-8").replace("/*DATA*/null", raw, 1)


def accept(data, ux, folder, said):
    """Put the agreed UX where the rest of prodesign looks for it. Never overwrite."""
    if not store.was_said(folder, said):
        raise ValueError("Those words are not in the user's messages. Ask, and quote the answer exactly.")
    flow_file, shape_file = Path(folder) / "flows.json", Path(folder) / "shape.json"
    needs = {n["id"]: n for n in data["needs"]}
    sources = {s["id"]: s for s in data["sources"]}

    def reason(w):
        if w not in needs:
            return w
        links = [sources[s]["url"] for s in (needs[w].get("from") or [])]
        return f'{needs[w]["title"]} ({SURE[sure(data, needs[w])]}{", " + ", ".join(links) if links else ""})'

    for _, step in steps_of(ux):
        why = step.get("why", [])
        step["why"] = [reason(w) for w in ([why] if isinstance(why, str) else why)]
    ux["left out"] = {reason(k): v for k, v in ux.get("left out", {}).items()}
    out = []
    if flow_file.exists():
        out.append(f"{flow_file} is there already and stays as it is. Bring the flows of this exploration into it by hand.")
    else:
        audit.save(flow_file, (json.dumps(ux, ensure_ascii=False, indent=2) + "\n").encode())
        out.append(f"{flow_file} holds the flows, with what is on each screen and why.")
    if shape_file.exists():
        out.append(f"{shape_file} is there already and stays as it is.")
    else:
        audit.save(shape_file, (json.dumps(shape_of(ux), ensure_ascii=False, indent=2) + "\n").encode())
        out.append(f"{shape_file} holds who uses it and what things are called. Run {store.command()} shape.")
    out.append("Save the user's choice with decide. Arrangement and look of the screens are still open.")
    return "\n".join(out)


def execute(args, place, folder):
    if args.step == "start":
        if not filled(args.request) or not filled(args.people):
            raise ValueError("Give what the user said about the app, and --for.")
        day = datetime.date.today().isoformat()
        n = 1 + max((int(p.name[11:]) for p in place.glob(day + "-*") if p.name[11:].isdigit()), default=0)
        directory = place / f"{day}-{n}"
        directory.mkdir(mode=0o700)
        data = {"request": args.request, "for": args.people, "guesses": args.guess, "sources": [], "needs": [], "done": {},
                "serial": {"sources": 0, "needs": 0}}
        message = f"{directory}\nAreas: {', '.join(RESEARCH + DESIGN)}\nRun {store.command()} explore next."
    else:
        found = [p for p in place.iterdir() if re.fullmatch(r"\d{4}-\d\d-\d\d-\d+", p.name) and not p.is_symlink()
                 and (p / "explore.json").is_file()]
        if not found:
            raise ValueError(f"Run {store.command()} explore start first.")
        directory = max(found, key=lambda p: (p.name[:10], int(p.name[11:])))
        data = json.loads((directory / "explore.json").read_text(encoding="utf-8"))
    if args.step == "next":
        return show_area(data, directory, args.area)
    if args.step == "source":
        message = "Saved " + save_source(data, given(args.source, "The source"))
    elif args.step == "need":
        key = save_need(data, folder, given(args.need, "The need"))
        message = f"Saved {key}, {SURE[sure(data, entry(data['needs'], key, 'need'))]}"
    elif args.step == "drop":
        group = {"S": "sources", "N": "needs"}.get(args.id[:1], "needs")
        users = [n["id"] for n in data["needs"] if args.id in (n.get("from") or [])]
        if users:
            raise ValueError(f"{', '.join(users)} still rests on {args.id}. Correct that first.")
        data[group].remove(entry(data[group], args.id, group[:-1]))
        message = f"Dropped {args.id}"
    elif args.step == "done":
        if args.area not in RESEARCH + DESIGN:
            raise ValueError("Choose an area from " + ", ".join(RESEARCH + DESIGN) + ".")
        if not args.looked.strip():
            raise ValueError("Say where you looked.")
        data["done"][args.area] = {"looked": args.looked, "not": args.missing}
        message = f"Closed {args.area}. {len(open_areas(data))} open."
    elif args.step == "check":
        if not args.id:
            cited = {s for n in data["needs"] for s in (n.get("from") or [])}
            for s in data["sources"]:
                if s["id"] in cited and not s.get("checked") and not s.get("closed"):
                    print(s["id"], s["url"], "\n  noted:", s["says"])
                    for n in data["needs"]:
                        if s["id"] in (n.get("from") or []):
                            print("  used for:", n["id"], n["because"])
            print("Open each one again. Then: explore check <id> \"<what it says, with its numbers>\"")
            return
        if args.closed:
            entry(data["sources"], args.id, "source").update(closed=args.closed)
            audit.save(directory / "explore.json", (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode())
            print(f"{args.id} stays open. The page will say that it was read once only.")
            return
        if not filled(args.says):
            raise ValueError("Open the page again and give what it says now.")
        save_source(data, {"id": args.id, "says": args.says}, datetime.date.today().isoformat())
        broken = [f'{n["id"]} says {", ".join(unfounded(data, n))}, {args.id} does not' for n in data["needs"]
                  if args.id in (n.get("from") or []) and unfounded(data, n)]
        rests = [n["id"] + " " + n["because"] for n in data["needs"] if args.id in (n.get("from") or [])]
        message = "\n".join([f"Checked {args.id}", *broken, "Does each of these still say no more than the source?", *rests])
    elif args.step in ("ux", "show", "accept"):
        ux = load_ux(directory)
        wrong = form(ux)
        if wrong:
            print("\n".join("FAULT " + w for w in wrong))
            raise ValueError(f"{len(wrong)} faults in the form of ux.json. Repair them first, then the rest can be checked and drawn.")
        faults, open_points = check_ux(data, ux)
        places, use = {}, {}
        for at, step in steps_of(ux):
            on = step.get("on", "phone")
            places[on] = places.get(on, 0) + 1
            why = step.get("why", [])
            for w in [why] if isinstance(why, str) else why:
                use.setdefault(w, []).append(at)
        for f in faults:
            print("FAULT", f)
        for o in open_points:
            print("OPEN", o)
        if args.step == "ux":
            print("Does each of these screens really serve its need?")
            for n in data["needs"]:
                at = use.get(n["id"], [])
                print(" ", n["id"], n["title"], "←", ", ".join(at[:5]) + (f" and {len(at) - 5} more" if len(at) > 5 else "") if at else "left out")
            count = ", ".join(f"{n} on {on}" for on, n in sorted(places.items(), key=lambda x: -x[1]))
            print(f"{sum(places.values())} screens ({count}) · {len(faults)} faults · {len(open_points)} open")
            return
        if args.step == "accept":
            if faults:
                raise ValueError("Repair the faults first.")
            print(accept(data, ux, folder, args.said))
            return
        audit.save(directory / "ux.html", page(data, ux, faults).encode())
        print(directory / "ux.html")
        return
    audit.save(directory / "explore.json", (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode())
    print(message)


def run(args):
    try:
        folder = store.create(os.getcwd()) if args.step == "start" else store.find(os.getcwd())
        if not folder or args.step != "start" and not (Path(folder) / "explorations").is_dir():
            raise ValueError(f"Run {store.command()} explore start first.")
        with audit.locked(folder, "explorations") as place:
            execute(args, place, folder)
    except RecursionError:
        sys.exit("The file is nested too deeply.")
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as err:
        sys.exit(str(err))
