"""How a page answers when it is touched. The controls are really pressed.

Pressing can do things, so this only opens pages on this computer, in an empty
profile, and nothing that would change data is ever sent: such requests are
counted and then left hanging.
"""
import os
import re
import tempfile
import time
import urllib.parse

import faults
import look as looking
import parts
import render

# How long a movement may take, by how often one person sees it. A judgement, so it is never certain.
PATIENCE = {"often": 200, "daily": 300, "rarely": 700}
MOVES = {"transform", "translate", "scale", "rotate", "left", "top", "right", "bottom", "width", "height", "margin", "marginTop", "marginLeft",
         "maxHeight", "inset", "offsetDistance"}
HEAVY = {"left", "top", "right", "bottom", "width", "height", "maxHeight", "marginTop", "marginLeft", "margin", "padding", "inset"}

CONTROLS = r"""
(() => { const seen = {}, out = []; window.__controls = [];
  for (const e of document.querySelectorAll('button,[role=button],input[type=submit],input[type=button],summary,[onclick],[role=switch],[role=tab]')) {
    const r = e.getBoundingClientRect(), s = getComputedStyle(e); if (r.width < 8 || r.height < 8 || e.disabled || !e.checkVisibility() || s.pointerEvents === 'none') continue;
    const kind = e.tagName + [...e.classList].join('.') + (e.type || ''); if ((seen[kind] = (seen[kind] || 0) + 1) > 1) continue;
    window.__controls.push(e); out.push({name: (e.innerText || e.value || e.getAttribute('aria-label') || e.tagName).replace(/\s+/g, ' ').trim().slice(0, 40), send: e.type === 'submit' && !!e.closest('form')}); }
  return out.slice(0, 10); })()
"""
SPOT = r"""
((i) => { const e = window.__controls[i]; if (!e || !e.isConnected) return null; e.scrollIntoView({block: 'center', behavior: 'instant'}); const r = e.getBoundingClientRect();
  const x = r.left + r.width / 2, y = r.top + r.height / 2, top = document.elementFromPoint(x, y); if (!top || !(e.contains(top) || top.contains(e))) return null;
  return {x, y, box: {x: Math.max(r.left - 6, 0) + scrollX, y: Math.max(r.top - 6, 0) + scrollY, width: r.width + 12, height: r.height + 12, scale: 1}}; })(%d)
"""
FILL = r"""
document.querySelectorAll('input:not([type=hidden]):not([type=submit]):not([type=button]):not([type=file]),textarea,select').forEach((e) => {
  if (e.type === 'checkbox' || e.type === 'radio') { if (e.required) e.checked = true; } else if (e.tagName === 'SELECT') { const o = [...e.options].find((o) => o.value && !o.disabled); if (o) e.value = o.value; }
  else if (!e.value) { const v = {email: 'a@example.com', tel: '000 000 0000', number: e.min || '1', date: '2030-01-15', time: '10:00', url: 'https://example.com', password: 'example-only-1'}[e.type] || 'Example'; const set = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(e), 'value').set; set.call(e, v); }
  e.dispatchEvent(new Event('input', {bubbles: true})); e.dispatchEvent(new Event('change', {bubbles: true})); })
"""
WATCH = r"""
(() => { const w = window.__watch = {start: performance.now(), moves: [], path: {}, first: null}; const known = new WeakSet();
  const say = (e) => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/)[0] : '');
  new MutationObserver(() => { if (w.first === null) w.first = performance.now() - w.start; }).observe(document.documentElement, {subtree: true, childList: true, attributes: true, characterData: true});
  const tick = () => { if (window.__watch !== w) return; const now = performance.now() - w.start;
    document.getAnimations().forEach((a) => { const t = a.effect && a.effect.target; if (!t || !t.checkVisibility()) return;
      if (!known.has(a)) { known.add(a); const c = a.effect.getComputedTiming(), k = a.effect.getKeyframes(); if (c.iterations === Infinity) return; if (w.first === null) w.first = now;
        const props = Object.keys(k[0] || {}).filter((p) => !['offset', 'computedOffset', 'easing', 'composite'].includes(p) && new Set(k.map((f) => f[p])).size > 1);
        w.moves.push({who: say(t), props, time: c.duration + c.delay, easing: a.transitionProperty || c.easing !== "linear" ? c.easing : k[0] && k[0].easing || c.easing, kind: a.transitionProperty ? 'transition' : 'animation'}); }
      const r = t.getBoundingClientRect(); (w.path[say(t)] = w.path[say(t)] || []).push([now, r.left, r.top, r.width, r.height]); });
    if (now < 1500) requestAnimationFrame(tick); }; requestAnimationFrame(tick); return true; })()
"""
AFTER = r"""
((i) => { const e = window.__controls[i], w = window.__watch; return {first: w.first, moves: w.moves, path: w.path, gone: !e || !e.isConnected || !e.checkVisibility(), still: !!e && !e.disabled && e.getAttribute('aria-disabled') !== 'true' && e.isConnected && getComputedStyle(e).pointerEvents !== 'none',
  name: e ? (e.innerText || e.value || '').replace(/\s+/g, ' ').trim().slice(0, 40) : '', busy: !!document.querySelector('[aria-busy=true],progress,[role=progressbar]')}; })(%d)
"""


def silent_taps(path, text):
    """In app code: things that can be tapped and show nothing while a finger is on them. Yields (where, what, what helps)."""
    if path.endswith((".tsx", ".jsx")):
        for match in re.finditer(r"<Pressable\b", text):
            end, _ = faults.tag_end(text, match.end())
            if end > 0 and not re.search(r"pressed|android_ripple|onPressIn|\{\.\.\.|disabled=\{true\}", text[match.end():end]):
                yield match.start(), "<Pressable>", "give it a pressed style"
    elif path.endswith(".dart"):
        for match in re.finditer(r"(?<!\w)GestureDetector\(", text):
            _, inner = parts.closing(text, match.end() - 1)
            if re.search(r"^\s*onTap:|[,(]\s*onTap:", inner) and not re.search(r"onTapDown|onHighlight", inner):
                yield match.start(), "GestureDetector", "use an InkWell, or show the press with onTapDown"
    elif path.endswith(".swift"):
        for match in re.finditer(r"struct (\w+)\s*:\s*(?:Primitive)?ButtonStyle\s*\{", text):
            _, inner = parts.closing(text, match.end() - 1)
            if "isPressed" not in inner:
                yield match.start(), match.group(1), "use configuration.isPressed"
    elif path.endswith(".kt"):
        for match in re.finditer(r"\.(?:combinedClickable|clickable)\(", text):
            _, inner = parts.closing(text, match.end() - 1)
            if re.search(r"indication\s*=\s*null", inner) and "collectIsPressedAsState" not in text:
                yield match.start(), "clickable with no indication", "leave the indication on, or show the press yourself"


def new_silent_taps(path, old, new):
    before = sum(1 for _ in silent_taps(path, faults.quiet(old)))
    text = faults.quiet(new)
    now = [{"kind": "look", "rule": "no sign when pressed", "where": f"{path}:{text.count(chr(10), 0, at) + 1} {what}", "text": "", "detail": f"{then[0].upper()}{then[1:]}"}
           for at, what, then in silent_taps(path, text)]
    return now[before:] if len(now) > before else []


class NotHere(Exception):
    pass


def only_here(address):
    """Pressing things on a real service could buy, send or delete something."""
    place = urllib.parse.urlparse(address)
    host = (place.hostname or "").lower()
    if place.scheme != "file" and host not in ("localhost", "127.0.0.1", "::1") and not host.endswith((".localhost", ".test")):
        raise NotHere(f"{host} is not on this computer. Pressing its controls could buy, send or delete something. Run the page locally.")


def press(page, spot, then=0.0):
    page.call("Input.dispatchMouseEvent", type="mousePressed", x=spot["x"], y=spot["y"], button="left", clickCount=1)
    page.rest(then)


def release(page, x, y):
    page.call("Input.dispatchMouseEvent", type="mouseReleased", x=x, y=y, button="left", clickCount=1)


def shot(page, box):
    return page.call("Page.captureScreenshot", format="png", clip=box)["data"]


def silent_presses(page, controls):
    """Controls that look exactly the same under a finger. The press is taken back, so nothing happens."""
    found = []
    for i, control in enumerate(controls):
        spot = page.run(SPOT % i)
        if not spot:
            continue
        page.call("Input.dispatchMouseEvent", type="mouseMoved", x=spot["x"], y=spot["y"])
        page.rest(0.25)
        resting = shot(page, spot["box"])
        press(page, spot, 0.12)
        if shot(page, spot["box"]) == resting:
            found.append(control["name"])
        page.call("Input.dispatchMouseEvent", type="mouseMoved", x=1, y=1)
        release(page, 1, 1)
    return found


def jumps(path):
    """The biggest leap between two frames, as a share of the whole way it travels."""
    worst = 0
    for points in path.values():
        for axis in (1, 2, 3, 4):
            line = [p[axis] for p in points]
            way = max(line) - min(line)
            if way > 24:
                leaps = [abs(b - a) / way for (t, a), (u, b) in zip(zip([p[0] for p in points], line), zip([p[0] for p in points[1:]], line[1:])) if u - t < 40]
                worst = max([worst, *leaps])
    return worst


def touch(address, page, most=4, seen="", sending=True):
    """Press what can be pressed. Returns proven, look and what moved."""
    only_here(address)
    proven, unsure, moved = [], [], []
    page.nothing_leaves()
    page.open(address, 390)
    controls = page.run(CONTROLS)
    if not controls:
        return proven, unsure, moved, 0
    silent = silent_presses(page, controls)
    if silent:
        unsure.append(("no sign when pressed", ", ".join(f"\"{s}\"" for s in silent[:5]),
                       "it looks the same under a finger, so people press again. Show the press within a tenth of a second"))
    order = sorted((i for i in range(len(controls)) if sending or not controls[i]["send"]), key=lambda i: not controls[i]["send"])[:most]
    for i in order:
        name = controls[i]["name"]
        page.open(address, 390)
        page.run(CONTROLS)
        page.run(FILL)
        spot = page.run(SPOT % i)
        if not spot:
            continue
        page.changes = 0
        page.run(WATCH)
        press(page, spot)
        release(page, spot["x"], spot["y"])
        page.rest(0.7)
        after = page.run(AFTER % i)
        if page.changes:
            sent = page.changes
            if after["still"] and not after["gone"] and page.run(SPOT % i):
                press(page, spot)
                release(page, spot["x"], spot["y"])
                page.rest(0.25)
                if page.changes > sent:
                    proven.append(("a second tap sends it again", f"\"{name}\"", "while the first one is on its way, the same thing can be sent twice. "
                                                                               "Block the second, and show that the first is being sent"))
            if after["still"] and after["name"] == name and not after["busy"] and (after["first"] is None or after["first"] > 600):
                proven.append(("nothing shows it is being sent", f"\"{name}\"", "the page looks untouched while it waits for an answer"))
        real = [m for m in after["moves"] if m["time"] >= 30 and m["props"]]
        for m in real:
            moved.append({**m, "from": name})
        limit = PATIENCE.get(seen, 700)
        slow = [m for m in real if m["time"] > limit]
        if slow:
            m = max(slow, key=lambda m: m["time"])
            unsure.append(("slow for how often it is used" if seen else "slow", f"{m['who']} after \"{name}\"",
                           f"{m['time']:.0f}ms" + (f", and this is seen {seen}. Up to about {limit}ms feels right" if seen else "")))
        heavy = [m for m in real if set(m["props"]) & HEAVY]
        if heavy:
            unsure.append(("may stutter", f"{heavy[0]['who']} after \"{name}\"", f"it animates {', '.join(sorted(set(heavy[0]['props']) & HEAVY))}, which "
                           "moves everything around it on each frame. Moving or fading it costs far less"))
        travels = [m for m in real if set(m["props"]) & MOVES and m["time"] > 120]
        if travels and not after["gone"]:
            page.open(address, 390)
            page.run(CONTROLS)
            page.run(FILL)
            spot = page.run(SPOT % i)
            page.run(WATCH)
            for wait in (min(max(m["time"] for m in travels) * 0.4, 400) / 1000, 0.5):
                if spot:
                    press(page, spot)
                    release(page, spot["x"], spot["y"])
                page.rest(wait)
            if jumps(page.run(AFTER % i)["path"]) > 0.45:
                unsure.append(("jumps when interrupted", f"\"{name}\"", "pressing it again halfway makes it leap instead of turning round from where it is"))
    return proven, unsure, moved, len(controls)


def strip(page, address, moved, controls_index, folder):
    """The longest movement, frame by frame, held still at each moment."""
    page.open(address, 390)
    page.run(CONTROLS)
    page.run(FILL)
    spot = page.run(SPOT % controls_index)
    if not spot:
        return ""
    press(page, spot)
    release(page, spot["x"], spot["y"])
    page.rest(0.03)
    whole = min(max(m["time"] for m in moved), 2000)
    frames = []
    for part in (0, 0.15, 0.3, 0.5, 0.75, 1):
        at = whole * part
        page.run(f"document.getAnimations().forEach((a) => {{ a.pause(); a.currentTime = {at}; }})")
        path = os.path.join(folder, f"{len(frames)}.png")
        page.picture(path)
        frames.append((f"{at:.0f}ms", path))
    sheet = os.path.join(folder, "frames.png")
    looking.draw(page, "<div style='display:flex;align-items:flex-start;gap:14px;padding:14px'>" + "".join(
        f"<div style='width:240px;flex:none'><p style='padding-bottom:8px'>{name}</p><img src='{looking.as_data(path)}' style='width:240px'></div>"
        for name, path in frames) + "</div>", sheet, 254 * len(frames) + 14)
    return sheet


def feel(what, seen):
    """The answer to `prodesign feel`. Returns (words, worked)."""
    folder = os.path.join(tempfile.gettempdir(), "prodesign", "feel", time.strftime("%H%M%S"))
    os.makedirs(folder, exist_ok=True)
    sheet = ""
    try:
        with faults.served(what) as address, render.Page() as page:
            proven, unsure, moved, count = touch(address, page, 6, seen)
            if moved:
                longest = max(moved, key=lambda m: m["time"])
                page.open(address, 390)
                names = [c["name"] for c in page.run(CONTROLS)]
                if longest["from"] in names:
                    sheet = strip(page, address, [m for m in moved if m["from"] == longest["from"]], names.index(longest["from"]), folder)
    except (NotHere, render.CannotOpen) as error:
        return f"NOT TOUCHED. {error}", False
    times = sorted({round(m["time"]) for m in moved})
    lines = [f"FEEL of {what}, {count} kinds of control pressed", f"PROVEN {len(proven)}", *[f"  {r}: {w}. {d}" for r, w, d in proven],
             f"LOOK {len(unsure)}" + (", worth a look, not certain" if unsure else ""), *[f"  {r}: {w}. {d}" for r, w, d in unsure], "WHAT MOVED"]
    lines += [f"  after \"{m['from']}\": {m['who']} changes {', '.join(m['props'][:3])} in {m['time']:.0f}ms, {m['easing']}" for m in moved[:8]] or [
        "  nothing. That is fine for things used all day. If something appears or goes away, can people tell where it came from?"]
    if len(times) > 3:
        lines.append(f"  {len(times)} different times: {', '.join(map(str, times))}ms. One product usually needs two or three, with names")
    if sheet:
        lines.append(f"Frame by frame: {sheet}")
    lines += ["NOT TRIED", "  swiping, dragging, real fingers, sound and vibration, and how it feels on a slow phone", "",
              "For each movement ask: what does it tell this person that the change alone would not? If nothing, take it out.",
              "Nothing that would change data was sent."]
    return "\n".join(lines), True
