"""The moments a design is usually not shown in: waiting, failing, empty, too much.

On a web page they are made to happen, by holding back, breaking or emptying the
data it asks for, and by stretching what it shows. In app code they are looked
for by reading.
"""
import os
import re
import tempfile
import time

import faults
import feel
import look as looking
import parts
import render

WORDS = r"""
[...new Set((() => { const out = []; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (w.nextNode()) { const e = w.currentNode.parentElement, t = w.currentNode.data.replace(/\s+/g, ' ').trim(); if (t && e && !['SCRIPT', 'STYLE', 'NOSCRIPT'].includes(e.tagName) && e.checkVisibility()) out.push(t); }
  return out; })())]
"""
WAITING = r"""
!!document.querySelector('[aria-busy=true],progress,[role=progressbar],[role=status]') || document.getAnimations().some((a) => a.playState === 'running' && a.effect.getComputedTiming().iterations === Infinity)
"""
GROUPS = r"""
const kin = (el) => el.tagName + '.' + [...el.classList].slice(0, 2).join('.');
const groups = [...document.querySelectorAll('body *')].filter((p) => p.children.length > 1 && p.checkVisibility()).map((p) => { const by = {}; [...p.children].forEach((c) => (by[kin(c)] = by[kin(c)] || []).push(c)); return Object.values(by).sort((a, b) => b.length - a.length)[0]; })
  .filter((g) => g && g.length > 1 && !g.some((c) => ['OPTION', 'BR', 'SCRIPT', 'STYLE', 'LABEL', 'INPUT', 'BUTTON', 'P', 'SPAN', 'PATH', 'TD', 'TH', 'COL'].includes(c.tagName.toUpperCase()) || c.closest('svg,nav,form')) && g.filter((c) => c.innerText && c.innerText.trim()).length > 1);
"""
LONGER = "(() => {" + GROUPS + r"""
  const long = 'Alexandra Wilhelmina Papadopoulou-Featherstonehaugh';
  const stretch = (t) => /\d/.test(t) && t.replace(/[\d.,\s]/g, '').length <= 4 ? t.replace(/\d[\d.,]*/, '1,234,567.89') : /[a-z\u0080-\uffff]/i.test(t) ? (t.length > 40 ? t + ' ' + t : long + (t.length > 14 ? ' ' + t : '')) : t;
  let n = 0;
  groups.forEach((g) => { const w = document.createTreeWalker(g[0], NodeFilter.SHOW_TEXT); while (w.nextNode()) { const e = w.currentNode.parentElement; if (w.currentNode.data.trim() && !e.closest('button,a[role=button],svg,script,style')) { w.currentNode.data = stretch(w.currentNode.data.trim()); n++; } } });
  return n; })()
"""
MORE = "(() => {" + GROUPS + r"""
  const much = (g) => g.reduce((n, c) => n + c.innerText.length, 0); const g = groups.sort((a, b) => much(b) / b.length ** 0.5 - much(a) / a.length ** 0.5).filter((g) => !/^H\d$/.test(g[0].tagName))[0]; if (!g) return 0;
  for (let i = 0; i < 30; i++) g[0].parentElement.append(g[i % g.length].cloneNode(true)); return g.length + 30; })()
"""
LARGER = r"""
(() => { const all = [...document.querySelectorAll('body, body *')].map((e) => [e, parseFloat(getComputedStyle(e).fontSize)]); all.forEach(([e, z]) => e.style.setProperty('font-size', z * 1.6 + 'px', 'important')); return all.length; })()
"""
BROKEN = r"""
(() => { const out = [], root = document.documentElement, name = (e) => (e.innerText || e.tagName).replace(/\s+/g, ' ').trim().slice(0, 40);
  if (root.scrollWidth > root.clientWidth + 1) { const w = [...document.querySelectorAll('body *')].filter((e) => e.getBoundingClientRect().right > root.clientWidth + 1 && ![...(function* (p) { while ((p = p.parentElement) && p !== document.body) yield p; })(e)].some((p) => /auto|scroll|hidden|clip/.test(getComputedStyle(p).overflowX))); const c = w.filter((e) => !w.some((o) => o !== e && e.contains(o)))[0]; if (!c || !c.closest('table,pre')) out.push(['scrolls sideways', c ? name(c) : 'page']); }
  const text = [...document.querySelectorAll('body *')].filter((e) => e.checkVisibility() && [...e.childNodes].some((n) => n.nodeType === 3 && n.data.trim().length > 1));
  text.forEach((e) => { const s = getComputedStyle(e); for (let p = e; p && p !== document.body; p = p.parentElement) { const q = getComputedStyle(p), r = p.getBoundingClientRect(), b = e.getBoundingClientRect(); if (/hidden|clip/.test(q.overflowY) && b.bottom > r.bottom + 4 && r.height > 1 && !/^0(px)?$/.test(q.maxHeight) && !(p === e && s.webkitLineClamp !== 'none')) { out.push(['cut off', name(e)]); break; } } });
  const boxes = text.map((e) => { const r = document.createRange(); r.selectNodeContents(e); return [e, [...r.getClientRects()].filter((c) => c.width > 2 && c.height > 2)]; }).filter(([, r]) => r.length).slice(0, 220);
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) { const [a, p] = boxes[i], [b, q] = boxes[j]; if (a.contains(b) || b.contains(a)) continue; const hit = p.some((m) => q.some((n) => { const w = Math.min(m.right, n.right) - Math.max(m.left, n.left), h = Math.min(m.bottom, n.bottom) - Math.max(m.top, n.top); return w > 6 && h > 6 && w * h > 0.2 * Math.min(m.width * m.height, n.width * n.height); })); if (hit && getComputedStyle(a).position !== 'fixed' && getComputedStyle(b).position !== 'fixed') { out.push(['on top of each other', name(a) + '" and "' + name(b)]); if (out.length > 12) return out; } }
  return out; })()
"""


WAYS = r"""
[...document.querySelectorAll('button,a[href],[role=button],input[type=submit]')].filter((e) => e.checkVisibility() && !e.disabled).length
"""
LEAKED = re.compile(r"\bundefined\b|\bNaN\b|\[object Object\]|\bnull\b(?=\s*(?:$|[,.)]))|\{\{|\$\{")
FOR_PROGRAMMERS = re.compile(r"\b(?:fetch|JSON|HTTP|API|localhost|endpoint|exception|TypeError|SyntaxError|stack|CORS|timeout of|status code|"
                             r"server-side|console)\b|\b\w+\.(?:json|js|html|php|csv)\b|\b(?:error|status)\s*:?\s*[45]\d\d\b", re.I)
CERTAIN = {"scrolls sideways"}  # text may be cut off or stacked on purpose


def plain_words(moment, shown, usual):
    """Words that leak from the code, or that only a programmer would understand. Yields (certain, rule, why)."""
    for text in sorted(shown - usual):
        if LEAKED.search(text):
            yield True, f"code shows through when {moment}", f"\"{text[:80]}\""
        elif FOR_PROGRAMMERS.search(text):
            yield False, f"speaks to a programmer when {moment}", (
                f"\"{text[:110]}\". The person here may not know those words. Say what happened to them and what they can do")


def hollow(value):
    """The same answer with every list emptied, which is what a new customer would get."""
    if isinstance(value, list):
        return []
    if isinstance(value, dict):
        return {k: hollow(v) if isinstance(v, (list, dict)) else 0 if k.lower() in ("count", "total", "length") else v for k, v in value.items()}
    return value


TYPED = "[...document.querySelectorAll('input:not([type=hidden]):not([type=submit]):not([type=checkbox]):not([type=radio]),textarea')].filter((e) => e.checkVisibility() && e.value).length"


def sending(page, address, keep, proven, look):
    """Fill in the form and send it: while it is on its way, when it fails, and when it arrives. Nothing really leaves."""
    feel.only_here(address)
    shown = {}
    for answer, moment in (("never", "sending"), ("failure", "not sent"), ("yes", "sent")):
        page.nothing_leaves(answer)
        page.open(address, 390)
        controls = page.run(feel.CONTROLS)
        at = next((i for i, c in enumerate(controls) if c["send"]), None)
        if at is None:
            return False
        page.run(feel.FILL)
        typed, before, spot = page.run(TYPED), set(page.run(WORDS)), page.run(feel.SPOT % at)
        if not spot:
            return False
        feel.press(page, spot)
        feel.release(page, spot["x"], spot["y"])
        page.rest(0.6)
        if not page.changes:
            return False
        shown[moment] = set(page.run(WORDS)) - before
        if moment == "sending":
            once, after = page.changes, page.run(feel.SPOT % at)
            if after and not page.run(f"window.__controls[{at}].disabled"):
                feel.press(page, after)
                feel.release(page, after["x"], after["y"])
                page.rest(0.25)
                if page.changes > once:
                    proven.append(("a second tap sends it again", "while the first one is on its way, the same thing can be sent twice. Block the second"))
        if moment == "not sent" and typed and page.run(TYPED) < typed:
            proven.append(("a failed send loses what people typed", "their words are gone when it did not arrive. Keep them, so they can try again"))
        keep(page, moment)
    if shown["not sent"] <= shown["sending"]:
        proven.append(("a failed send says nothing", "people think it arrived, or wait. Say that it did not, and what to do"))
    if not shown["sent"] - shown["sending"]:
        look.append(("sent, and nothing says so", "after it arrived there is no new word on the page. People will wonder, and send again"))
    for certain, rule, why in plain_words("sending fails", shown["not sent"], set()):
        (proven if certain else look).append((rule, why))
    return True


def moments(page, address, folder):
    """Put a page through its other moments. Returns pictures, proven, look and what was not seen."""
    pictures, proven, look, unseen = [], [], [], []

    def keep(page, name):
        page.grow(390)
        path = os.path.join(folder, name.replace(" ", "-") + ".png")
        page.picture(path)
        pictures.append((name, path))

    page.data("as it is")
    page.open(address, 390)
    usual, asked = set(page.run(WORDS)), page.asked
    before = {tuple(b) for b in page.run(BROKEN)}
    for rule, where in sorted(before)[:3]:
        (proven if rule in CERTAIN else look).append((rule, f"\"{where}\", even as it is now"))
    if asked:
        shown = {}
        for name in ("held back", "failing", "empty"):
            page.data(name)
            page.open(address, 390)
            shown[name] = set(page.run(WORDS)), page.run(WAYS), page.run(WAITING)
            keep(page, {"held back": "waiting", "failing": "failed"}.get(name, name))
        waiting, ways, shows = shown["held back"]
        failed, ways_on, _ = shown["failing"]
        empty = shown["empty"][0]
        if failed <= waiting:
            proven.append(("a failure says nothing", "when its data does not arrive, the page shows nothing it did not show while waiting. People "
                                                     "will wait forever. Say what happened and what they can do"))
        elif ways_on <= ways and not re.search(r"(?i)\b(?:try|again|reload|refresh|retry|pull)\b", " ".join(failed - waiting)):
            look.append(("a failure leads nowhere", "it says that something failed, but there is nothing to tap and no word on what to do"))
        if waiting <= usual and not shows and usual - waiting:
            look.append(("waiting says nothing", "while data is on its way there is no sign that anything is happening"))
        if empty <= waiting and usual - waiting:
            look.append(("empty says nothing", "with no items yet there is no word about it. Say what belongs here and how to add the first one"))
        for moment, words in (("it fails", failed), ("it is empty", empty)):
            for certain, rule, why in plain_words(moment, words, usual):
                (proven if certain else look).append((rule, why))
    else:
        unseen.append("waiting, failed and empty: this page asks for no data when it opens. If it keeps data itself, open it with none")
    try:
        sent = sending(page, address, keep, proven, look)
    except feel.NotHere:
        sent, unseen = False, unseen + ["sending: forms are only filled in and sent on pages that run on this computer"]
    page.data("as it is")
    for name, change in (("long words", LONGER), ("large text", LARGER), ("many items", MORE)):
        page.open(address, 390)
        if not page.run(change):
            unseen.append(f"{name}: no repeated items were found to try it on")
            continue
        page.grow(390)
        new = [b for b in page.run(BROKEN) if name != "long words" and tuple(b) not in before or b[0] not in {x[0] for x in before}]
        for rule, where in new[:3]:
            (proven if rule in CERTAIN else look).append((f"{rule} with {name}", f"\"{where}\""))
        if name != "many items" or new:
            keep(page, name)
    unseen.append("signed out, no permission, offline halfway, and anything behind a tap" + (" other than sending" if sent else ""))
    return pictures, proven, look, unseen


def sheet_of(page, pictures, path):
    looking.draw(page, "<div style='display:flex;align-items:flex-start;gap:16px;padding:16px'>" + "".join(
        f"<div style='width:250px;flex:none'><p style='padding-bottom:8px'>{name}</p><div style='max-height:900px;overflow:hidden'>"
        f"<img src='{looking.as_data(p)}' style='width:250px'></div></div>" for name, p in pictures) + "</div>", path, 266 * len(pictures) + 16)
    return path


def stress(what, folder=""):
    """The answer to `prodesign stress`. Returns (words, worked)."""
    folder = folder or os.path.join(tempfile.gettempdir(), "prodesign", "states", time.strftime("%H%M%S"))
    os.makedirs(folder, exist_ok=True)
    try:
        with faults.served(what) as address, render.Page() as page:
            pictures, proven, look, unseen = moments(page, address, folder)
            page.data("as it is")
            sheet = sheet_of(page, pictures, os.path.join(folder, "all.png"))
    except render.CannotOpen as error:
        return f"NOT TRIED. The page could not be opened: {error}", False
    lines = [f"STATES of {what}", f"All in one picture: {sheet}", f"PROVEN {len(proven)}", *[f"  {rule}: {why}" for rule, why in proven],
             f"LOOK {len(look)}" + (", worth a look, not certain" if look else ""), *[f"  {rule}: {why}" for rule, why in look],
             "NOT SEEN", *[f"  {u}" for u in unseen], "",
             "Open the picture. For each moment that can really happen here, ask: does this person know what is going on, and what to do now?"]
    return "\n".join(lines), True


def swift(text):
    if re.search(r"\b(?:List|ForEach)\s*[({]", text) and re.search(r"@Query|@Published|\.task\b|URLSession|@FetchRequest|@State (?:private )?var \w+(?:: \[|\s*=\s*\[)", text):
        if not re.search(r"isEmpty|ContentUnavailableView|\.count\s*(?:==|>)\s*0", text):
            yield "empty", re.search(r"\b(?:List|ForEach)\s*[({]", text).start()
    for match in re.finditer(r"\btry\?\s*await\s+(?!Task\.sleep)", text):
        line = text[text.rfind("\n", 0, match.start()) + 1:match.start()]
        if not re.search(r"\bguard\b|\?\?|\breturn\b", line):  # those go on to deal with it
            yield "failed", match.start()
            break


def compose(text):
    found = re.search(r"\bLazy(?:Column|Row|VerticalGrid)\s*[({]", text)
    if found and re.search(r"\bitems\w*\(", text) and not re.search(r"isEmpty\(\)|isNotEmpty\(\)|itemCount\s*[=>]|\.size\s*(?:==|>)\s*0|ifEmpty|Empty\w*\(", text):
        yield "empty", found.start()


def dart(text):
    for match in re.finditer(r"\b(?:FutureBuilder|StreamBuilder)\b[^(]*\(", text):
        _, inner = parts.closing(text, match.end() - 1)
        if "hasError" not in inner and ".error" not in inner:
            yield "failed", match.start()
        if not re.search(r"hasData|connectionState|== null|\?\?|initialData", inner):
            yield "waiting", match.start()
    found = re.search(r"\b(?:ListView|GridView|SliverList)\.(?:builder|separated)\(", text)
    if found and not re.search(r"isEmpty|isNotEmpty|\.length\s*(?:==|>)\s*0|Empty\w*\(", text):
        yield "empty", found.start()


def react(text):
    for match in re.finditer(r"(?:const|let)\s*\{([^}]*)\}\s*=\s*use(?:Query|SWR|InfiniteQuery|Fetch)\w*\(", text):
        if not re.search(r"[eE]rror|status", match.group(1)):
            yield "failed", match.start()
        if not re.search(r"[lL]oading|[pP]ending|[fF]etching|status", match.group(1)):
            yield "waiting", match.start()
    found = re.search(r"<(?:FlatList|SectionList|FlashList)\b", text)
    if found:
        end, _ = faults.tag_end(text, found.end())
        if end > 0 and not re.search(r"ListEmptyComponent|\{\.\.\.", text[found.start():end]) and not re.search(r"\.length\s*(?:===?|>|\?)|!\w+\.length|[eE]mpty", text):
            yield "empty", found.start()
    called = re.search(r"\bfetch\(", text)
    if called and re.search(r"\buse(?:State|Effect)\b", text) and not re.search(r"\.catch\(|\bcatch\b|\.ok\b", text):
        yield "failed", called.start()


SAYS = {"empty": ("nothing for an empty list", "a list is shown, and nothing says what people see before there is anything in it"),
        "failed": ("a failure is not shown", "data is loaded here, and a failure is dropped or never shown"),
        "waiting": ("nothing while waiting", "data is loaded here, and nothing is shown until it arrives")}


def in_code(path, text):
    """States this file seems to forget. Another file may take care of them, so these are never certain."""
    reader = {".swift": swift, ".kt": compose, ".dart": dart}.get(parts.family(path)) or (react if path.endswith((".tsx", ".jsx")) else None)
    if not reader or not parts.is_interface(path, text):
        return []
    text = faults.quiet(text)
    return [(kind, *SAYS[kind], text.count("\n", 0, at) + 1) for kind, at in reader(text)]


def forgotten(path, old, new):
    before = [f[0] for f in in_code(path, old)]
    found = []
    for kind, rule, why, line in in_code(path, new):
        if kind in before:
            before.remove(kind)
        else:
            found.append({"kind": "look", "rule": rule, "where": f"{path}:{line}", "text": "", "detail": why})
    return found


def can_change(text):
    """A page that loads, keeps or repeats things has more than one state."""
    return bool(re.search(r"\bfetch\(|XMLHttpRequest|localStorage|indexedDB|\.map\(|\.forEach\(|claude\.\w+", text))
