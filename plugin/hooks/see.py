"""Everything about a changed page in one go: how it looks, its other moments, and
how it answers a press, and whether everything leads somewhere. One browser, one command, two pictures to open."""
import os
from pathlib import Path
from types import SimpleNamespace

import areas
import re
import time

import faults
import feel
import look
import render
import shape
import states
import store
import walk


def agreed(folder):
    """What was settled before drawing, to hold the page against."""
    found = shape.load(folder)
    ways = [f"{shape.text(p.get('who'))}: {shape.text(p.get('gets_in'))}" for p in shape.rows(found, "people")]
    days = (found or {}).get("days")
    days = [f"{shape.DAYS[k]}: {shape.text(v)}" for k, v in days.items() if k in shape.DAYS] if isinstance(days, dict) else []
    return ([f"It was agreed that people get in like this. {'; '.join(ways)[:300]}. Can each of them really do that with this page?"] if ways else []) + (
        [f"And that it works on {'; '.join(days)[:400]}. Does it?"] if days else [])


def local_findings(what, wanted, preview):
    """Use the same offline file measurements as Stop, separate from the served preview."""
    path = Path(render._file(what) or what).resolve()
    root = Path(store.project_root(os.getcwd())).resolve()
    if path.suffix.lower() not in (".html", ".htm") or not path.is_file() or root not in path.parents:
        return []
    name = str(path.relative_to(root))
    started = time.time_ns()
    work = SimpleNamespace(root=str(root), cwd=os.getcwd(), pages=[name], changed={name: None},
                           texts={name: path.read_text(errors="replace")})
    captured = {}
    with render.shared(preview) as batch:
        core = render.measure(path.as_uri())["proven"] if wanted["faults"] == "on" else []
        notes = areas.finish(work, wanted, [], capture=captured)
    if batch.complete:
        areas.write_cache(str(root), name, wanted, batch.files, {"core": core, "parts": captured}, started)
    return notes


def see(what, name="", seen="daily", preview=False):
    """The answer to `prodesign see`. Returns (words, worked)."""
    import appshot
    if appshot.is_screen(what):
        return appshot.see(what, name, preview)
    if preview:
        return "NOT SEEN. --preview needs a local app screen file.", False
    wanted = store.settings(os.getcwd())
    if not re.match(r"https?://|file://|localhost|127\.", what) and re.search(r"\.html?$", what) and not os.path.exists(what):
        return f"NOT SEEN. There is no file {what}.", False
    if not render.browser():
        return look.NOT_SEEN.format("No Chrome, Edge, Brave or Chromium was found on this computer."), False
    try:
        with faults.served(what) as address, render.Page() as page:
            found, worked = look.look_with(page, address, name or look.name_of(what), "", pieces=True)
            if not worked:
                return found, False
            place = os.path.join(found["shelf"], f"{found['number']:03d}")
            proven = [faults.say(f) for f in found["proven"]]
            unsure = [faults.say(f) for f in found["unsure"]]
            missed, pictures = [], []
            if wanted["states"] == "on":
                os.makedirs(place, exist_ok=True)
                pictures, sure, maybe, missed = states.moments(page, found["address"], place)
                proven += [f"  {rule}: {why}" for rule, why in sure]
                unsure += [f"  {rule}: {why}" for rule, why in maybe]
            if wanted["motion"] == "on":
                try:
                    sure, maybe, moved, _ = feel.touch(found["address"], page, 2, seen, sending=not pictures)
                    proven += [f"  {r}: {w}. {d}" for r, w, d in sure]
                    unsure += [f"  {r}: {w}. {d}" for r, w, d in maybe]
                except feel.NotHere as error:
                    missed.append(f"pressing: {error}")
            if wanted["shape"] == "on":
                try:
                    sure, maybe, _ = walk.walk(found["address"], page, site=bool(re.match(r"https?://", what)))
                    proven += [f"  {r}: {w}. {d}" for r, w, d in sure]
                    unsure += [f"  {r}: {w}. {d}" for r, w, d in maybe]
                except feel.NotHere:
                    pass  # said above
            page.data("as it is")
            screen = states.sheet_of(page, [("phone", place + "-phone.png"), ("squinted", place + "-phone-small.png"), ("desktop", place + "-desktop.png")],
                                     place + "-screen.png")
            other = states.sheet_of(page, pictures, place + "-moments.png") if pictures else ""
            try:
                proven.extend(local_findings(what, wanted, page))
            except Exception as error:
                missed.append(f"local page checks incomplete ({type(error).__name__})")
    except render.CannotOpen as error:
        return look.NOT_SEEN.format(error), False
    for _, path in pictures:
        os.remove(path)
    if os.path.isdir(place):
        os.rmdir(place)
    again = [c.strip() for c in found["compared"] if "phone" in c]
    words = [f"SEEN {found['number']} times: {found['name']}", f"Open: {screen}", *([f"Open: {other}"] if other else []),
             *([f"Before and after, {again[0]}"] if again else []),
             f"PROVEN {len(proven)}" + (", fix these" if proven else ""), *proven[:9],
             f"LOOK {len(unsure)}" + (", not certain" if unsure else ""), *unsure[:9],
             "MEASURED", *[f"  {fact}" for fact in found["facts"][:7]], "NOT SEEN", *[f"  {m}" for m in missed], "", found["purpose"],
             *agreed(store.find(os.getcwd()) if wanted["shape"] == "on" else None),
             "In the squinted picture, what stands out first? Is that what this person needs first? In each other moment, do they know what is going on?"]
    words += ["Fix what is proven, and the one thing that would help this person most. Do it in one go. Small fixes after that need no new look."] \
        if found["number"] < look.ENOUGH else ["This has been seen enough for one round. Stop here unless something is plainly wrong."]
    words.append("Pictures are judged less well by you than by people. Tell the user what you were unsure about. Nothing that changes data was sent.")
    return "\n".join(words), True
