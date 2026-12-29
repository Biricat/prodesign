"""Two truly different ways to arrange a screen, and then two truly different
looks for it, for a person to choose from.

Sketches are plain HTML, also for phone apps, because they are quick to make and
only the arrangement is being chosen. They are shown in grey, so that colour and
typeface cannot decide it. The tool measures whether they differ. It knows no
good or bad styles: the page the agent would make without thinking is drawn
first, and the options are measured against that.
"""
import hashlib
import json
import os
import re
import shutil
import tempfile

import faults
import intent_gate
import look
import render
import shape
import store

SAME = 0.22  # below this, two pages are one arrangement in different paint
ALIKE = 0.2  # below this, two looks are one look with a new accent
SHARED = 0.6  # this much of the content has to be in both
SKETCHES = os.path.join(store.FOLDER, "sketches")

ITEMS = r"""
(() => { const out = [], seen = new Set();
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) {
    const t = walk.currentNode.data.replace(/\s+/g, ' ').trim(), el = walk.currentNode.parentElement;
    if (!t || !el || ['SCRIPT', 'STYLE', 'NOSCRIPT', 'TITLE'].includes(el.tagName) || !el.checkVisibility()) continue;
    const r = document.createRange(); r.selectNodeContents(walk.currentNode); const b = r.getBoundingClientRect();
    if (b.width < 1 || b.height < 1) continue;
    const s = getComputedStyle(el);
    out.push({t, x: b.left / innerWidth, y: b.top, h: b.height, size: parseFloat(s.fontSize) * (+s.fontWeight >= 600 ? 1.25 : 1)});
  }
  document.querySelectorAll('input,textarea,select').forEach((el) => { const b = el.getBoundingClientRect(); if (b.width > 1) out.push({t: 'field ' + (el.name || el.placeholder || el.type), x: b.left / innerWidth, y: b.top, h: b.height, size: 16}); });
  return out; })()
"""
PLAIN = r"""
(() => { const s = document.createElement('style');
  s.textContent = '*{font-family:system-ui,sans-serif!important;text-shadow:none!important;box-shadow:none!important;animation:none!important}html{filter:grayscale(1) contrast(1.02);background:#fff}';
  document.head.append(s); })()
"""


LOOKS = r"""
(() => { const pen = document.createElement('canvas').getContext('2d', {willReadFrequently: true});
  const rgb = (c) => { pen.clearRect(0, 0, 1, 1); pen.fillStyle = '#000'; pen.fillStyle = c; pen.fillRect(0, 0, 1, 1); return [...pen.getImageData(0, 0, 1, 1).data]; };
  const paint = {}, ink = {}, face = {head: {}, body: {}}, round = []; let head = 0, body = [], edges = 0, boxes = 0;
  const add = (o, k, n) => { o[k] = (o[k] || 0) + n; };
  const base = [document.documentElement, document.body].map((e) => rgb(getComputedStyle(e).backgroundColor)).find((c) => c[3] > 200) || [255, 255, 255, 255];
  add(paint, base.slice(0, 3).join(), innerWidth * innerHeight);
  document.body.querySelectorAll('*').forEach((el) => { const s = getComputedStyle(el), r = el.getBoundingClientRect(); if (r.width < 2 || r.height < 2 || !el.checkVisibility()) return;
    const c = rgb(s.backgroundColor); if (c[3] > 200) { add(paint, c.slice(0, 3).join(), Math.min(r.width * r.height, innerWidth * innerHeight)); boxes++; round.push(Math.min(parseFloat(s.borderTopLeftRadius) || 0, r.height / 2)); if (parseFloat(s.borderTopWidth) > 0) edges++; }
    const n = [...el.childNodes].filter((t) => t.nodeType === 3).map((t) => t.data.trim().length).reduce((a, b) => a + b, 0);
    if (n) { add(ink, rgb(s.color).slice(0, 3).join(), n); const z = parseFloat(s.fontSize), f = s.fontFamily.split(',')[0].replace(/["']/g, '').toLowerCase(); add(z >= 22 ? face.head : face.body, f, n); if (z > head) head = z; body.push(z); } });
  const most = (o) => Object.entries(o).sort((a, b) => b[1] - a[1]).map((e) => e[0])[0] || '';
  round.sort((a, b) => a - b); body.sort((a, b) => a - b);
  return {paint, ink, head: most(face.head) || most(face.body), body: most(face.body), round: round[round.length >> 1] || 0, scale: head / (body[body.length >> 1] || 16)}; })()
"""


def lab(colour):
    """How a colour looks to people, so that distances mean something (OKLab)."""
    r, g, b = [(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in (int(c) / 255 for c in colour.split(","))]
    l, m, s = [x ** (1 / 3) for x in (0.4122 * r + 0.5363 * g + 0.0514 * b, 0.2119 * r + 0.6807 * g + 0.1074 * b, 0.0883 * r + 0.2817 * g + 0.63 * b)]
    return 0.2105 * l + 0.7936 * m - 0.0041 * s, 1.978 * l - 2.4286 * m + 0.4506 * s, 0.0259 * l + 0.7828 * m - 0.8087 * s


def palette_gap(one, other, light=1):
    def way(a, b):
        spots, total = [lab(c) for c in b], sum(a.values()) or 1
        return sum(n / total * min((light * (x[0] - y[0]) ** 2 + 4 * (x[1] - y[1]) ** 2 + 4 * (x[2] - y[2]) ** 2) ** 0.5 for y in spots)
                   for c, n in a.items() for x in [lab(c)]) if spots else 0
    return (way(one, other) + way(other, one)) / 2


def look_difference(one, other, light=1):
    """0 is the same look: colours by how much of the screen they cover, typefaces, corners and size contrast."""
    return min(1.5 * palette_gap(one["paint"], other["paint"], light) + 0.5 * palette_gap(one["ink"], other["ink"], light)
               + 0.14 * (one["head"] != other["head"]) + 0.08 * (one["body"] != other["body"])
               + 0.08 * (abs(one["round"] - other["round"]) > 7) + 0.08 * (abs(one["scale"] - other["scale"]) > 0.6), 1.0)


def words(text):
    return re.sub(r"\W+", " ", text.lower()).strip()


def pieces(items):
    """Each separate thing on the page, by what it says. Repeats keep their own number."""
    found, count = {}, {}
    for item in sorted(items, key=lambda i: (round(i["y"] / 8), i["x"])):
        said = words(item["t"])
        if said:
            count[said] = count.get(said, 0) + 1
            found[said, count[said]] = item
    return found


def vocabulary(items):
    return {w for item in items for w in words(item["t"]).split() if len(w) > 1 or w.isdigit()}


def content_shared(one, other):
    first, second = vocabulary(one), vocabulary(other)
    return len(first & second) / max(min(len(first), len(second)), 1)


def difference(one, other):
    """0 is the same arrangement, 1 shares nothing: order, what sits side by side, position and emphasis."""
    a, b = pieces(one), pieces(other)
    both = [k for k in a if k in b]
    if len(both) < 4:
        return 1.0 if len(a) >= 4 and len(b) >= 4 else 0.0
    place = {k: i for i, k in enumerate(k for k in b if k in a)}
    pairs = [(i, j) for i in range(len(both)) for j in range(i + 1, len(both))][:6000]
    order = sum(place[both[i]] > place[both[j]] for i, j in pairs) / len(pairs)

    def beside(items):
        return {(i, j) for i, j in pairs if abs((items[both[i]]["y"] + items[both[i]]["h"] / 2)
                                                - (items[both[j]]["y"] + items[both[j]]["h"] / 2)) < 10}
    rows, other_rows = beside(a), beside(b)
    together = 1 - len(rows & other_rows) / len(rows | other_rows) if rows | other_rows else 0
    shift = sum(abs(a[k]["x"] - b[k]["x"]) > 0.12 for k in both) / len(both)

    def loud(items):
        ranked = sorted(both, key=lambda k: -items[k]["size"])
        return set(ranked[:max(len(both) // 4, 2)])
    emphasis = 1 - len(loud(a) & loud(b)) / len(loud(a) | loud(b))
    missing = 1 - len(both) / max(len(a), len(b))
    return min(0.8 * order + 0.3 * together + 0.25 * shift + 0.15 * emphasis + 0.2 * missing, 1.0)


def read(page, what, width):
    page.open(faults.address(what), width)
    return page.run(ITEMS)


def shelf(cwd):
    project = store.create(cwd)
    store.protect(project)
    folder = os.path.join(project, "looks", "options")
    os.makedirs(folder, exist_ok=True)
    return folder


def compare_looks(page, files, usual, width):
    """Why two looks cannot be shown, or an empty string and how far apart they are."""
    seen, laid = [], []
    for path in (*files, usual):
        page.open(faults.address(path), width)
        seen.append(page.run(LOOKS))
        laid.append(page.run(ITEMS))
    if difference(laid[0], laid[1]) >= SAME:
        return "Not shown. These are two arrangements. The arrangement is already chosen: keep it the same in both and change only the look.", 0
    apart = look_difference(seen[0], seen[1])
    if apart < ALIKE:
        return (f"Not shown. These are one look (difference {apart:.2f}, needs {ALIKE}). A new accent colour or rounder corners is not a second "
                "look. Start each from a different fact about the product, and let it reach the ground, the type and the pictures."), 0
    if look_difference(seen[0], seen[1], light=0) < 0.08:
        return "Not shown. One is only the dark version of the other. Every look needs a dark version; it is not a second look.", 0
    if max(look_difference(s, seen[2]) for s in seen[:2]) < ALIKE:
        return "Not shown. Both look like what you would have made for anyone. At least one has to come from this product.", 0
    return "", apart


def options(first, second, usual, because, name, wide=False, looks=False):
    """Check two sketches and make one fair picture of them. Returns (words, worked)."""
    if looks and (len(because) != 2 or any(len(b.split()) < 12 for b in because)):
        return ("Say where each look comes from, once for each: --because \"<a fact about the subject, the moment or what is at stake> so <what "
                "is visible>\". Give two or three facts. A look without a because is a habit."), False
    for path in (first, second, usual):
        if not re.match(r"https?://", path) and not os.path.exists(path):
            return f"There is no sketch at {path}.", False
    if len(because) != 2 or any(len(b.split()) < 5 for b in because):
        return ("Say why each one could be right, once for each sketch: --because \"<a fact about the people or the moment, and what "
                "it puts first>\". If you cannot, it is decoration and not an option."), False
    cwd = os.getcwd()
    shaped = store.settings(cwd)["shape"] == "on"
    if shaped and not looks and not shape.settled(store.find(cwd)) and intent_gate.young(cwd):
        return "Not shown yet. An arrangement cannot be chosen before the shape is settled.\n" + shape.report(cwd)[0], False
    if not render.browser():
        return "No Chrome, Edge, Brave or Chromium was found, so the sketches could not be compared. Describe two arrangements in words.", False
    width = 1280 if wide else 390
    try:
        with render.Page() as page:
            one, two, plain = (read(page, p, width) for p in (first, second, usual))
            shared = content_shared(one, two)
            if shared < SHARED:
                return (f"Not shown. Only {shared * 100:.0f}% of the words are in both. Use the same real content in each, or the person "
                        "will choose by what it says and not by how it works."), False
            if looks:
                problem, apart = compare_looks(page, (first, second), usual, width)
                if problem:
                    return problem, False
            else:
                apart = difference(one, two)
            if not looks and apart < SAME:
                return (f"Not shown. These two are the same arrangement (difference {apart:.2f}, needs {SAME}). New colours, corners or "
                        "spacing do not count. Change what comes first, what sits beside what, or how people get to their part. "
                        "For example: everything in a list, against one thing at a time."), False
            near = [difference(p, plain) for p in (one, two)]
            if not looks and max(near) < SAME:
                return ("Not shown. Both follow the page you would have made for anyone. At least one has to start from something true "
                        "about these people or this moment."), False
            files = [first, second]
            if int(hashlib.sha256("".join(i["t"] for i in one + two).encode()).hexdigest(), 16) % 2:
                files, because = files[::-1], because[::-1]
            folder = shelf(os.getcwd())
            safe = file_name(name, looks)
            with tempfile.TemporaryDirectory() as fresh:
                shots = []
                for letter, path in zip("AB", files):
                    page.open(faults.address(path), width)
                    if not looks:
                        page.run(PLAIN)
                    page.grow(width, least=0)
                    shots.append(os.path.join(fresh, letter + ".png"))
                    page.picture(shots[-1])
                    if not re.match(r"https?://", path):
                        shutil.copy(path, os.path.join(folder, f"{safe}-{letter}.html"))
                show = 390 if not wide else 720
                picture = os.path.join(folder, safe + ".png")
                look.draw(page, "<div style='display:flex;align-items:flex-start;gap:28px;padding:28px'>" + "".join(
                    f"<div style='width:{show}px'><p style='font-size:34px;padding-bottom:12px'>{letter}</p><img src='{look.as_data(shot)}' "
                    f"style='width:{show}px'></div>" for letter, shot in zip("AB", shots)) + "</div>", picture, show * 2 + 84)
    except render.CannotOpen as error:
        return f"The sketches could not be opened: {error}", False
    with open(os.path.join(folder, safe + ".json"), "w") as f:
        json.dump({"name": name, "width": width, "A": because[0], "B": because[1]}, f, indent=2)
    return "\n".join([
        f"READY. Two different looks (difference {apart:.2f}) for the arrangement the user chose." if looks else
        f"READY. Two different arrangements (difference {apart:.2f}), in grey so that only the arrangement is chosen.",
        f"Picture: {picture}", "",
        *([shape.tell(store.find(cwd))] if shaped and not looks and shape.tell(store.find(cwd)) else []),
        "Show the user this picture now. Then ask one question and end your turn:",
        "  Which one feels right for <the product and its moment, in their words>: A or B?" if looks else
        "  Which one makes it easier to <what they come here to do>: A or B?",
        "Do not say which you prefer, which is which, or that anything was shuffled. Ask for their first feeling. \"Neither\" is a fine answer.",
        f"When they answer: {store.command()} chose <A, B or neither> --for \"{name}\"{' --look' if looks else ''} --said \"<their exact words>\""]), True


def file_name(name, looks=False):
    return (re.sub(r"[^\w-]+", "-", name).strip("-") or "screen") + ("-look" if looks else "")


def last_words(folder):
    return next((str(e.get("text", "")) for e in reversed(store.read(folder, "log.jsonl")) if e.get("who") == "user"), "")


def chosen(letter, name, said, looks=False):
    """What to save about a choice. Returns (problem, extra fields, text, next step)."""
    folder = store.find(os.getcwd())
    safe = file_name(name, looks)
    place = os.path.join(folder or "", "looks", "options")
    try:
        with open(os.path.join(place, safe + ".json")) as f:
            offered = json.load(f)
    except (OSError, ValueError):
        return f"No options were shown for \"{name}\".", {}, "", ""
    if f" {store.plain(said)} " not in f" {store.plain(last_words(folder))} ":
        return "Not saved. Quote the user's last message exactly.", {}, "", ""
    if letter == "neither":
        return "", {}, "", ("Ask one question: \"What feels wrong about them?\" Their answer is worth more than a third sketch. "
                            "Then make two new ones that take it into account.")
    other = "B" if letter == "A" else "A"
    keep = os.path.join(place, f"{safe}-chosen.html")
    if os.path.exists(os.path.join(place, f"{safe}-{letter}.html")):
        shutil.copy(os.path.join(place, f"{safe}-{letter}.html"), keep)
    if looks:
        return "", {"look": name, "rejected": offered[other]}, f"Look of the product: {offered[letter]}", "\n".join([
            f"Build with this look: {keep}",
            "Turn its colours, type, corners and spacing into the project's own named values first, and use only those names in the screens.",
            "Work out the dark version from the same facts. Keep every text readable in both.",
            f"When it is built, look at it with --as \"{name}\". It will say whether the choices were kept."])
    return "", {"direction": name, "rejected": offered[other]}, f"Arrangement of {name}: {offered[letter]}", "\n".join([
        f"This arrangement is chosen: {keep}",
        "Keep what comes first, what sits beside what, and how people get to their part.",
        "Now the look, if this product has none yet. List facts about it: its subject and what it is made of, the moment people use it, what is "
        "at stake. Turn them into two different looks for this same arrangement, in colour, as sketches beside the others. Also one usual-look.html, "
        "the look you would give anyone. Use typefaces the platform has. Respect the user's own rules.",
        f"Then: {store.command()} options <first> <second> --usual <usual look> --look --because \"<facts, so what is visible>\" "
        f"--because \"<facts, so what is visible>\" --for \"{name}\"",
        f"When it is built, look at it with --as \"{name}\". It will say whether the arrangement was kept."])


def kept(page, name, address, cwd):
    """Does the built page still follow the arrangement that was chosen?"""
    place = os.path.join(store.find(cwd) or "", "looks", "options")
    sketch, coloured = (os.path.join(place, file_name(name, looks) + "-chosen.html") for looks in (False, True))
    if not os.path.exists(sketch):
        return ""
    drawn, built = read(page, sketch, 390), read(page, address, 390)
    if content_shared(drawn, built) < 0.4:
        return ""
    apart = difference(drawn, built)
    said = (f"It follows the arrangement the user chose (difference {apart:.2f})." if apart < 0.35 else
            f"It has drifted from the arrangement the user chose (difference {apart:.2f}). Go back to it, or tell the user why not.")
    if os.path.exists(coloured):
        seen = []
        for place in (coloured, address):
            page.open(faults.address(place), 390)
            seen.append(page.run(LOOKS))
        far = look_difference(*seen)
        said += (f" It keeps the chosen look (difference {far:.2f})." if far < 0.25 else
                 f" It has lost the look the user chose (difference {far:.2f}). Compare it with {coloured}.")
    return said

