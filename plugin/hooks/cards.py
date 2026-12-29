"""Search the bundled cards and skill references. Only show opens a result in full."""
from collections import Counter
import datetime
import json
import math
from pathlib import Path
import re
import sys

INDEX = Path(__file__).resolve().parents[1] / "reference" / "cards.md"
SKILLS = INDEX.parents[1] / "skills"
LIMIT = 3
TOTAL = 5


def library():
    entries = {}
    for section in INDEX.read_text(encoding="utf-8").split("\n## ")[1:]:
        heading, area, terms, dates, body = section.strip().split("\n", 4)
        key, title = heading.split(" — ", 1)
        checked, due = dates.removeprefix("Reviewed ").split(" · Review by ")
        if key in entries or not re.fullmatch(r"[a-z][a-z0-9-]*", key):
            raise ValueError(f"Invalid or duplicate card ID {key}")
        entries[key] = dict(title=title, area=area.removeprefix("Area — "),
                            terms=terms.removeprefix("Find — ").split(", "),
                            checked=checked, due=due, body=body.strip())
    return entries


def warning(card, today=None):
    today = today or datetime.date.today()
    return " [review due]" if today >= datetime.date.fromisoformat(card["due"]) else ""


def display(key, card):
    return (f"{key} — {card['title']}{warning(card)}\n{card['body']}\n"
            f"Reviewed {card['checked']} · Review by {card['due']}")


# Terms describe a concept together. "file" alone should never suggest uploads.
FORMS = {
    "color": "colour", "colors": "colour", "colours": "colour", "syncing": "sync",
    "saves": "save", "saving": "save", "saved": "save", "typing": "type",
    "uploaded": "upload", "uploading": "upload", "streaming": "stream",
    "selected": "select", "selecting": "select", "selection": "select",
    "deleting": "delete", "archiving": "archive", "editing": "edit",
    "demoting": "demote", "changing": "change", "sending": "send",
    "notifications": "notification", "permissions": "permission",
}


def form(t):
    return FORMS.get(t, t[:-1] if len(t) > 3 and t.endswith("s") and not t.endswith("ss") else t)


def words(text):
    return {form(t) for t in re.findall(r"[a-z0-9]+", text.casefold())}


def matches(entries, query):
    """Prefer exact IDs, then the most specific complete synonym. Never sum repeated words."""
    wanted = words(query)
    ranked = []
    for key, card in entries.items():
        best = 0
        if wanted == words(card["area"]):
            best = 1
        if wanted == words(key) or wanted == words(card["title"]):
            best = 100
        for term in card["terms"]:
            tokens = words(term)
            if tokens and tokens <= wanted:
                best = max(best, 2 * len(tokens) + (tokens == wanted))
        if best:
            ranked.append((-best, key))
    return [key for _, key in sorted(ranked)[:LIMIT]]


# Search vocabulary, never file names. A few common German and Turkish terms
# help with short requests. They are not a translation of the library.
ALIASES = {
    "font": "typeface", "headline": "heading", "kerning": "gap", "spacing": "gap", "digit": "number",
    "timer": "clock", "countdown": "clock", "wiggle": "jump", "jitter": "jump",
    "portrait": "upright", "vertical": "upright", "landscape": "wide", "formatting": "format",
    "caption": "explanation", "pic": "picture", "shot": "photo",
    "booked": "booking", "reservation": "booking", "confirmation": "sent", "confirm": "sent",
    "expensive": "paid", "budget": "paid", "favorite": "favourite",
    "combining": "pair", "pairing": "pair", "kombinieren": "pair", "eşleştirme": "pair",
    "image": "photo", "photograph": "photo", "background": "ground",
    "contrast": "readable", "legible": "readable", "blurry": "fuzzy", "blurred": "fuzzy",
    "mobile": "phone", "responsive": "phone", "clipped": "cut", "cropped": "cut",
    "monochrome": "ink", "logo": "mark", "critique": "criticism",
    "farbe": "colour", "farben": "colour", "renk": "colour", "renkler": "colour",
    "foto": "photo", "bild": "photo", "fotoğraf": "photo", "resim": "picture",
    "frei": "free", "freie": "free", "belegt": "taken", "belegte": "taken",
    "grün": "green", "rot": "red", "renkli": "colour", "kırmızı": "red", "yeşil": "green",
    "produkt": "product", "ürün": "product", "kartları": "card", "adları": "name",
    "leer": "empty", "boş": "empty", "çıkmadığında": "nothing", "arama": "search",
    "yazı": "text", "metin": "text", "okunmuyor": "readable", "lesbar": "readable",
    "schriftart": "typeface", "schriftarten": "typeface", "schrift": "typeface",
    "überschrift": "heading", "başlık": "heading", "handy": "phone", "telefon": "phone",
    "wort": "word", "zeile": "line", "allein": "alone", "letzte": "last", "satır": "line",
    "dunkel": "dark", "dunkelmodus": "dark", "karanlık": "dark", "koyu": "dark",
    "fehler": "error", "fehlermeldung": "error", "hata": "error", "simge": "icon",
    "zahlen": "number", "preise": "price", "sayılar": "number", "fiyatlar": "price",
}
STOP = set("""
    a about again all also an and another any are as at be but by can could design do does
    for from get give has have how i if in into is it its just like look make me more much my need
    no not of on one or our out over page people please should show so some someone something still that
    the their them then there these they thing this to too up use want we what when where
    which who why will with work would write you your
    ask doesn every everyone fine fix got her him instead keep let may must put say see seem she tell
    ve die der und auf dem im das ich wie ne bir
""".split())
GENERIC = set("file table action list card space price booking between request access locked".split())


def terms(text):
    text = re.sub(r"\[([^]]*)\]\([^)]*\)", r"\1", text)
    tokens = re.findall(r"[^\W_]+", text.casefold().replace("\u0307", ""))
    stems = {form(t) for t in tokens if len(t) > 1 and t not in STOP}
    return {ALIASES.get(t, t) for t in stems - STOP}


def read_local(path):
    if not path.is_symlink() and path.is_file():
        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            pass
    return ""


class Reference:
    def __init__(self, key, title, use, skip, body):
        self.key, self.title, self.use, self.body = key, title, use, body
        self.heading = terms(title)
        self.positive = self.heading | terms(use)
        self.negative = terms(skip) - self.positive
        self.faults = []

    def score(self, wanted, counts):
        # A rare symptom can be more useful than several common words.
        # Never pool unrelated faults, or treat a "Not when" as a reason to open a file.
        best = 0
        for fault in self.faults or [set()]:
            hits = wanted & (self.positive | fault)
            if not hits - GENERIC:
                continue
            if len(hits) == 1 and not hits & (self.heading | fault):
                # A lone symptom such as "locked" is weak evidence in a long request.
                if counts[next(iter(hits))] > 3 or len(wanted) >= 5:
                    continue
            weight = sum(1 / math.sqrt(1 + counts[t]) for t in sorted(hits))
            weight *= 1 + .35 * len(hits & self.heading) + .15 * len(hits & fault)
            weight /= 1 + len(wanted & self.negative)
            best = max(best, weight)
        # Use the examples to break ties between guides on the same subject.
        # Body text alone must never create a match.
        if best and wanted - self.positive:
            extra = (wanted - self.positive - self.negative - GENERIC) & terms(self.body)
            best *= 1 + .3 * len(extra)
        return best


def references():
    """Enumerate only bundled tasks. Never resolve an ID or a markdown link as a path."""
    if SKILLS.is_symlink():
        return
    for skill in SKILLS.glob("*"):
        folder = skill / "references"
        if skill.is_symlink() or folder.is_symlink() or not folder.is_dir():
            continue
        guide = read_local(skill / "SKILL.md")
        if not guide:
            continue
        tasks = {}
        for path in folder.glob("*.md"):
            key = f"{skill.name}/{path.stem}"
            if not re.fullmatch(r"[a-z0-9-]+/[a-z0-9-]+", key):
                continue
            body = read_local(path)
            title = re.search(r"^# (.+)$", body, re.M)
            use = re.search(r"^\*\*Use it when\*\* (.+)$", body, re.M)
            skip = re.search(r"^\*\*Not when\*\* (.+)$", body, re.M)
            if title and use:
                tasks[path.stem] = Reference(key, title[1].strip(), use[1].strip(), skip[1] if skip else "", body)
        if tasks:
            yield guide, tasks


def add_faults(guide, tasks, wanted):
    """Some tables link the repair. Otherwise choose the closest task in this skill
    by comparing words in the row with the title, use case and worked examples."""
    table = guide.partition("## Fault to fix")[2].split("\n## ", 1)[0]
    bodies = {}
    for row in re.findall(r"^\|(.+)\|$", table, re.M)[2:]:
        symptom = terms(row.split("|")[0])
        if not symptom & wanted:
            continue
        link = re.search(r"\(references/([a-z0-9-]+)\.md\)", row)
        if link:
            if link[1] in tasks:
                tasks[link[1]].faults.append(symptom)
            continue
        if not bodies:
            bodies = {name: terms(task.body) for name, task in tasks.items()}
            counts = Counter(t for tokens in bodies.values() for t in tokens)
        clues = terms(row)
        scores = {}
        for name, task in tasks.items():
            common = sorted(bodies[name] & clues)
            scores[name] = (sum(1 / counts[t] for t in common)
                            + len(task.heading & clues) + len(task.positive & symptom)
                            + len(task.heading & symptom & terms(task.use)))
        best = max(sorted(scores), key=scores.get)
        if scores[best]:
            tasks[best].faults.append(symptom)


def find_references(query):
    wanted = terms(query)
    if not wanted:
        return []
    if "heading" in wanted:
        wanted.add("text")
    if "photo" in wanted:
        wanted.add("picture")
    refs = []
    counts = Counter()
    for guide, tasks in references():
        add_faults(guide, tasks, wanted)
        for task in tasks.values():
            counts.update(task.positive.union(*task.faults))
            refs.append(task)
    ranked = []
    for task in refs:
        exact = query.strip().casefold() in (task.title.casefold(), task.key)
        score = 100 if exact else task.score(wanted, counts)
        if score:
            ranked.append((-score, f"{task.key} — {task.title}. Use it when {task.use}"))
    return [line for _, line in sorted(ranked)]


def find(query):
    entries = library()
    lines = [f"{key} — {entries[key]['title']}{warning(entries[key])}"
             for key in matches(entries, query)]
    if len(lines) < LIMIT:
        lines.extend(find_references(query))
    return "\n".join(lines[:TOTAL]) or "No match."


def show(key):
    if key in ("asking", "cards"):
        body = read_local(INDEX.with_name(key + ".md"))
        if not body:
            raise KeyError(key)
        return body.rstrip()
    if "/" in key:
        for _, tasks in references():
            for task in tasks.values():
                if key == task.key:
                    return task.body.rstrip()
        raise KeyError(key)
    card = library().get(key)
    if card is None:
        raise KeyError(key)
    return display(key, card)


# A code sign needs a baseline miss, a sourced card, and a useful next action.
# Describe the sign itself. A fragment cannot prove what the rest of the app does.
TRIALS = {
    "text-limit": ("paste", r"""<textarea\b[^>]*?\bmaxlength\s*=|\bvalue\s*\.\s*slice\(\s*0\s*,\s*(?:\d+|\w*(?:max|limit)\w*)\s*\)""",
                   "This code limits text as it is entered. Keep a long paste editable and show how much to remove before sending."),
    "drag-alternative": ("board", r"""\bdraggable\s*=\s*(?:["']true["']|\{true\}|true\b)|\bondragstart\s*=|addEventListener\(\s*["']dragstart["']""",
                         "This adds dragging. Give people a button or menu to reach the same destinations with single taps."),
    "character-shortcuts": ("keys", r"""\b(?:document|window)\.addEventListener\(\s*["']key(?:down|press|up)["'][\s\S]{0,750}?\.key(?:\.toLowerCase\(\))?\s*(?:===?|\)\s*\{\s*case|;?\s*if\s*\(\s*!?\[)\s*["'][a-z0-9]["']""",
                            "This global key handler checks a single character. If it works without modifiers, let people disable or remap the shortcut."),
    "date-month": ("month", r"""<input\b[^>]*?\b(?:name|id|autocomplete)\s*=\s*["'](?:[\w-]+[-_.])?month["']""",
                   "This form has a month field. For a typed date, accept month names and abbreviations as well as digits."),
    "card-code": ("card", r"""<input\b[^>]*?\bautocomplete\s*=\s*["']cc-(?:number|csc)["']""",
                  "This form collects payment card details. Match the security code length and location hint to the card type."),
    "result-count": ("found", r"""\baria-busy\s*=|\b(?:class(?:Name)?|id)\s*=\s*["']spinner["']""",
                     "This search includes a busy indicator. When search results arrive, announce the result count in a status region that already exists."),
    "search-suggestions": ("suggest", r"""<datalist\b|\brole\s*=\s*["']listbox["']""",
                           "This code includes a list of choices. If suggestions cover only part of the index, keep full search available even when the list is empty."),
}
SEARCH = re.compile(r"""\b(?:type|role)\s*=\s*["'](?:search|searchbox)["']|\bsearch(?:Results|Input|Query)\b""", re.I)


def suggestions(code, seen=(), command="prodesign"):
    """Look only at inserted UI code. General lists and busy flags need search context."""
    code = re.sub(r"<!--.*?-->|/\*.*?\*/|^[ \t]*//[^\n]*", "", code, flags=re.S | re.M)
    entries = library()
    for key, (_, pattern, note) in TRIALS.items():
        if key in seen or key not in entries or not re.search(pattern, code, re.I):
            continue
        if key in ("result-count", "search-suggestions") and not SEARCH.search(code):
            continue
        if key == "text-limit" and not re.search(r"<textarea\b", code, re.I):
            continue
        card = entries[key]
        evidence = card["body"].partition("Evidence —")[2].strip()
        if evidence and "hypothesis" not in evidence.casefold() and not warning(card):
            yield key, f"{note} See {command} show {key}."


def inserted_ui(event, cwd):
    import intent_gate
    import parts
    import parts_check
    import store

    field = {"Write": "content", "Edit": "new_string"}.get(event.get("tool_name"))
    if field:
        data = event.get("tool_input") or {}
        edits = [(data.get("file_path") or "", "", data.get(field))]
    elif event.get("tool_name") in ("apply_patch", "Bash"):
        edits = parts_check.additions(event)
    else:
        return
    for file, _, code in edits:
        if (code and intent_gate.UI_FILE.search(file) and store.in_project(file, cwd)
                and parts.is_interface(file, code)):
            yield code


def main():
    import store

    event = json.load(sys.stdin)
    cwd = event.get("cwd") or "."
    if event.get("hook_event_name") != "PreToolUse" or store.settings(cwd)["cards"] == "off":
        return
    seen = None
    for code in inserted_ui(event, cwd):
        if seen is None:
            path = store.session_file(event, "cards")
            seen = store.load_state(path, {"shown": []})["shown"]
        result = next(suggestions(code, seen, store.command()), None)
        if not result:
            continue
        key, text = result
        store.save_state(path, {"shown": seen + [key]})
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "additionalContext": text
        }}))
        return
