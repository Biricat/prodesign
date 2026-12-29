"""Pictures of the real screen, so that it can be judged and improved.

A web page, a connected iPhone, a connected Android phone, or a picture someone
gives. Every platform ends as a picture, so the way of looking is the same.
Pictures stay on this computer, in .prodesign/looks.
"""
import base64
import json
import os
import re
import shutil
import subprocess
import tempfile
from xml.etree import ElementTree

import faults
import render
import store

KEPT = 8  # looks per screen
PHONE = (390, 844)
ENOUGH = 3  # looks at one screen before it is time to stop
DEVICE_OR_PICTURE = re.compile(r"^(?:iphone|ios|ipad|android)$|\.(?:png|jpe?g)$", re.I)

FACTS = r"""
(() => {
  const root = document.body || document.documentElement;
  const seen = (el) => { const r = el.getBoundingClientRect(), s = getComputedStyle(el); return r.width > 2 && r.height > 2 && s.visibility === 'visible' && el.checkVisibility({opacityProperty:true}); };
  const words = (el) => (el.nodeType === Node.TEXT_NODE ? el.data : el.innerText || el.value || el.alt ||
    (el instanceof SVGTextContentElement && el.textContent) || el.getAttribute('aria-label') || el.tagName.toLowerCase()).replace(/\s+/g, ' ').trim().slice(0, 36);
  const light = (c) => { const m = c.match(/[\d.]+/g) || [0, 0, 0]; return (0.3 * m[0] + 0.59 * m[1] + 0.11 * m[2]) / 255; };
  const clear = (c) => /rgba?\([^)]*,\s*0\)$|transparent/.test(c);
  const background = getComputedStyle(root).backgroundColor;
  const page = light(clear(background) ? 'rgb(255,255,255)' : background);
  const text = (n) => n.nodeType === Node.TEXT_NODE && n.data.trim().length > 1;
  const out = [], own = [...root.querySelectorAll('*')].filter((el) => [...el.childNodes].some(text) && seen(el));
  const visible = (r) => r.width > 0 && r.height > 0 && r.top < innerHeight && r.bottom > 0 && r.left < innerWidth && r.right > 0;
  const weigh = [], range = document.createRange();
  for (const el of [root, ...own]) {
    if (el === root && (!document.body || ![...el.childNodes].some(text) || !seen(el))) continue;
    if (!visible(el.getBoundingClientRect())) continue;
    const s = getComputedStyle(el), ink = el instanceof SVGTextContentElement && s.fill.startsWith('rgb') ? s.fill : s.color;
    const weight = parseFloat(s.fontSize) ** 1.6 * (+s.fontWeight >= 600 ? 1.5 : 1) * (0.2 + Math.abs(light(ink) - page));
    // The words on either side of a big span have their own size and position.
    for (const part of el.childElementCount ? [...el.childNodes].filter(text) : [el]) {
      if (part !== el) {
        range.selectNodeContents(part);
        if (!visible(range.getBoundingClientRect())) continue;
      }
      weigh.push([part, weight * Math.min(words(part).length, 24) ** 0.5]);
    }
  }
  for (const el of root.querySelectorAll('button,a,[role=button],img,video,svg')) {
    const r = el.getBoundingClientRect();
    if (!seen(el) || !visible(r)) continue;
    const s = getComputedStyle(el), pic = /^(IMG|VIDEO|svg)$/.test(el.tagName);
    weigh.push([el, pic ? Math.min(r.width * r.height, innerWidth * innerHeight) ** 0.5 * 1.4 : clear(s.backgroundColor) ? 0 : Math.abs(light(s.backgroundColor) - page) * (r.width * r.height) ** 0.5 * 2.2]);
  }
  const top = []; for (const [el, w] of weigh.sort((a, b) => b[1] - a[1])) { if (w > 0 && !top.some((t) => t.contains(el) || el.contains(t)) && top.length < 4) top.push(el); }
  if (top.length) out.push('Loudest by size and contrast, in order: ' + top.map((el) => `"${words(el)}"`).join(', '));

  const filled = [...document.querySelectorAll('button,a,[role=button],input[type=submit]')].filter((el) => { const s = getComputedStyle(el), r = el.getBoundingClientRect(); return seen(el) && r.top < innerHeight && !clear(s.backgroundColor) && Math.abs(light(s.backgroundColor) - page) > 0.35; });
  if (filled.length > 1) out.push(`${filled.length} strong buttons on the first screen: ` + filled.slice(0, 4).map((el) => `"${words(el)}"`).join(', '));

  const sizes = {}; own.forEach((el) => { const z = Math.round(parseFloat(getComputedStyle(el).fontSize) * 10) / 10; (sizes[z] = sizes[z] || []).push(el); });
  const list = Object.keys(sizes).map(Number).sort((a, b) => a - b);
  const close = list.filter((z, i) => i && z - list[i - 1] <= 1.5);
  if (list.length > 6 || close.length) out.push(`${list.length} text sizes: ${list.join(', ')}px` + (close.length ? `. Almost the same: ${close.map((z) => `${list[list.indexOf(z) - 1]} and ${z}`).slice(0, 3).join('; ')}` : ''));

  const edges = {}; own.concat([...document.querySelectorAll('input,button,img,section,article,li')]).filter(seen).forEach((el) => { const x = Math.round(el.getBoundingClientRect().left); (edges[x] = edges[x] || new Set()).add(el); });
  const lines = Object.entries(edges).map(([x, s]) => [+x, s.size]).sort((a, b) => a[0] - b[0]);
  const off = lines.filter(([x, n], i) => i && x - lines[i - 1][0] <= 4 && x - lines[i - 1][0] >= 1 && Math.max(n, lines[i - 1][1]) >= 3);
  off.slice(0, 2).forEach(([x]) => { const i = lines.findIndex((l) => l[0] === x), a = [...edges[lines[i - 1][0]]][0], b = [...edges[x]][0]; out.push(`Left edges ${x - lines[i - 1][0]}px apart: "${words(a)}" at ${lines[i - 1][0]}, "${words(b)}" at ${x}`); });

  const long = own.filter((el) => { const s = getComputedStyle(el), r = el.getBoundingClientRect(); return words(el).length > 30 && el.innerText?.length > 160 && r.width / (parseFloat(s.fontSize) * 0.48) > 95; });
  if (long.length) out.push(`Lines too long to read easily: "${words(long[0])}"`);
  const cut = own.filter((el) => el.scrollWidth > el.clientWidth + 2 && getComputedStyle(el).overflowX === 'hidden' && el.clientWidth > 0);
  if (cut.length) out.push('Cut off: ' + cut.slice(0, 3).map((el) => `"${words(el)}"`).join(', '));
  return out;
})()
"""

COMPARE = r"""
(async () => {
  const load = (id) => new Promise((ok) => { const i = document.getElementById(id); if (i.complete) ok(i); else i.onload = () => ok(i); });
  const [a, b] = [await load('a'), await load('b')];
  if (a.naturalWidth !== b.naturalWidth) return null;
  const w = Math.min(a.naturalWidth, 400), k = w / a.naturalWidth, h = Math.ceil(Math.max(a.naturalHeight, b.naturalHeight) * k);
  const px = (i) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d', {willReadFrequently: true}); g.fillStyle = '#f0f'; g.fillRect(0, 0, w, h); g.drawImage(i, 0, 0, w, i.naturalHeight * k); return g.getImageData(0, 0, w, h).data; };
  const p = px(a), q = px(b); let n = 0, top = h, end = 0;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4; if (Math.abs(p[i] - q[i]) + Math.abs(p[i + 1] - q[i + 1]) + Math.abs(p[i + 2] - q[i + 2]) > 36) { n++; if (y < top) top = y; if (y > end) end = y; } }
  return {share: n / (w * h), top: Math.floor(top / k), end: Math.ceil(end / k)};
})()
"""


class NoPicture(Exception):
    """Says in plain words what the user has to do."""


def quietly(*command, wait=30, **more):
    try:
        return subprocess.run(command, capture_output=True, timeout=wait, **more)
    except (OSError, subprocess.TimeoutExpired):
        return None


def phones():
    """iPhones and iPads this Mac can reach right now, real ones and running simulators."""
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "devices.json")
        run = quietly("xcrun", "devicectl", "list", "devices", "--quiet", "--json-output", path)
        try:
            with open(path) as f:
                devices = json.load(f)["result"]["devices"]
        except (OSError, ValueError, KeyError, TypeError):
            return [] if run else None
    found = []
    for device in devices:
        hardware, link = device.get("hardwareProperties", {}), device.get("connectionProperties", {})
        real = hardware.get("reality") == "physical"
        if hardware.get("platform") not in ("iOS", "iPadOS") or link.get("tunnelState") in ("unavailable", None) and real:
            continue
        if not real and device.get("deviceProperties", {}).get("bootState") != "booted":
            continue
        found.append({"id": hardware.get("udid") or device.get("identifier"), "real": real,
                      "name": device.get("deviceProperties", {}).get("name", "iPhone")})
    return found


PRIVATE = ("This is someone's own phone, and a picture shows whatever is on it. Ask the user to open the screen in question and to say when "
           "you may take a picture. Then add --said \"<their exact words>\".")


def allowed(said):
    """A person's phone is only photographed after they said so, in their latest message."""
    folder = store.find(os.getcwd())
    latest = next((str(e.get("text", "")) for place in (folder, store.personal()) if place
                   for e in reversed(store.read(place, "log.jsonl")) if e.get("who") == "user"), "")
    return bool(store.plain(said)) and f" {store.plain(said)} " in f" {store.plain(latest)} "


def iphone(folder, wanted, said):
    if wanted == "off":
        raise NoPicture("Pictures of iPhone apps are turned off in this person's settings.")
    devices = phones()
    if devices is None:
        raise NoPicture("Xcode's device tools were not found on this computer.")
    chosen = [d for d in devices if d["real"]] if wanted != "simulator" else []
    chosen += [d for d in devices if not d["real"]] if wanted in ("simulator", "either") else []
    if not chosen:
        raise NoPicture({"phone": "No iPhone can be reached. Ask the user to connect and unlock it, with the app open on the screen "
                                  "in question. This person does not use the simulator.",
                         "simulator": "No simulator is running. Start the app in one, open the screen in question, and look again.",
                         "either": "No iPhone or running simulator can be reached. Connect and unlock the phone, or start the app in a "
                                   "simulator, with the screen in question open."}[wanted])
    path = os.path.join(folder, "phone.png")
    device = chosen[0]
    if device["real"] and not allowed(said):
        raise NoPicture(PRIVATE)
    run = quietly("xcrun", "devicectl", "device", "capture", "screenshot", "--device", device["id"], "--destination", path, "--quiet") \
        if device["real"] else quietly("xcrun", "simctl", "io", device["id"], "screenshot", path)
    if not os.path.exists(path):
        why = (run.stderr.decode(errors="replace").strip().splitlines() or ["no reason given"])[-1] if run else "it took too long"
        raise NoPicture(f"{device['name']} did not give a picture: {why[:200]}. Ask the user to unlock it and try again.")
    return {"phone": path}, [], []


def adb():
    places = [shutil.which("adb"), *(os.path.join(os.environ.get(v, ""), "platform-tools", "adb") for v in ("ANDROID_HOME", "ANDROID_SDK_ROOT")),
              os.path.expanduser("~/Library/Android/sdk/platform-tools/adb"), os.path.expanduser("~/Android/Sdk/platform-tools/adb")]
    return next((p for p in places if p and os.access(p, os.X_OK)), None)


def android(folder, wanted, said):
    if wanted == "off":
        raise NoPicture("Pictures of Android apps are turned off in this person's settings.")
    tool = adb()
    if not tool:
        raise NoPicture("Android's adb tool was not found on this computer.")
    listed = quietly(tool, "devices")
    ids = re.findall(r"^(\S+)\tdevice$", listed.stdout.decode(), re.M) if listed else []
    real = [i for i in ids if not i.startswith("emulator-")]
    chosen = {"phone": real, "emulator": [i for i in ids if i not in real]}.get(wanted, real + [i for i in ids if i not in real])
    if not chosen:
        raise NoPicture("No Android " + {"phone": "phone", "emulator": "emulator"}.get(wanted, "phone or emulator") + " can be reached. "
                        "Ask the user to connect it with USB debugging on, and open the screen in question.")
    if chosen[0] in real and not allowed(said):
        raise NoPicture(PRIVATE)
    ask = [tool, "-s", chosen[0]]
    picture = quietly(*ask, "exec-out", "screencap", "-p")
    if not picture or not picture.stdout.startswith(b"\x89PNG"):
        raise NoPicture("The phone did not give a picture. Ask the user to unlock it and try again.")
    path = os.path.join(folder, "phone.png")
    with open(path, "wb") as f:
        f.write(picture.stdout)
    quietly(*ask, "shell", "uiautomator", "dump", "/data/local/tmp/prodesign.xml")
    tree = quietly(*ask, "exec-out", "cat", "/data/local/tmp/prodesign.xml")
    quietly(*ask, "shell", "rm", "-f", "/data/local/tmp/prodesign.xml")
    density = quietly(*ask, "shell", "wm", "density")
    scale = re.findall(r"(\d+)", density.stdout.decode()) if density else []
    return ({"phone": path}, *android_faults(tree.stdout if tree else b"", int(scale[-1]) / 160 if scale else 0))


def android_faults(xml, scale):
    """What TalkBack would read, from the running app itself."""
    try:
        root = ElementTree.fromstring(xml[xml.index(b"<"):])
    except (ValueError, ElementTree.ParseError):
        return [], []
    proven, look = [], []
    for node in root.iter("node"):
        if node.get("clickable") != "true" or node.get("enabled") == "false":
            continue
        box = [int(n) for n in re.findall(r"-?\d+", node.get("bounds", ""))]
        if len(box) != 4 or box[2] - box[0] < 2 or box[3] - box[1] < 2:
            continue
        name = next((n.get("text") or n.get("content-desc") for n in node.iter("node") if n.get("text") or n.get("content-desc")), "")
        where = f"at {box[0]},{box[1]}" + (f" ({node.get('resource-id').split('/')[-1]})" if node.get("resource-id") else "")
        if not name:
            proven.append({"rule": "button without a name", "where": where, "text": "", "detail": "TalkBack cannot say what it does"})
        if scale and min(box[2] - box[0], box[3] - box[1]) / scale < 47:
            look.append({"rule": "small target", "where": where, "text": name[:40], "detail": (
                f"{round((box[2] - box[0]) / scale)} by {round((box[3] - box[1]) / scale)}dp. Android asks for 48")})
    return proven, look


def web(folder, address, page, size=None):
    view = f"{size[0]}x{size[1]}" if size else "desktop"
    views = (view,) if size else ("phone", view)
    pictures, facts = {name: os.path.join(folder, name + ".png") for name in views}, []

    def visit(width, dark, stage):
        if dark or (not size and width != render.WIDE):
            return
        if stage == "opened":
            facts.extend(f"{view}: {fact}" for fact in page.run(FACTS))
        elif stage == "measured":
            page.picture(pictures[view])

    found = render.measure(address, page=page, visit=visit, size=size)
    if not size:
        page.open(address, PHONE[0])
        facts[:0] = [f"phone: {fact}" for fact in page.run(FACTS)]
        page.grow(PHONE[0])
        page.picture(pictures["phone"])
    return pictures, found["proven"], found["look"], facts


def as_data(path):
    with open(path, "rb") as f:
        data = f.read()
    kind = "jpeg" if data[:2] == b"\xff\xd8" else "png"
    return f"data:image/{kind};base64,{base64.b64encode(data).decode()}"


def draw(page, body, path, width, script=None):
    """Make a picture out of pictures, with the browser that is already here."""
    with tempfile.TemporaryDirectory() as folder:
        source = os.path.join(folder, "page.html")
        with open(source, "w") as f:
            f.write("<!doctype html><meta charset=utf-8><style>*{margin:0;box-sizing:border-box}body{background:#777;font:600 15px system-ui;"
                    f"color:#fff}}img{{display:block}}</style>{body}")
        page.open("file://" + source, width)
        answer = page.run(script) if script else None
        if path:
            page.grow(width, least=0)
            page.picture(path)
        return answer


def small(page, path, to):
    """What is left when you squint: shapes and weight, no words."""
    draw(page, f"<img src='{as_data(path)}' style='width:220px;filter:blur(2.5px)'>", to, 220)


def compare(page, before, after, to):
    """Before and after, side by side, cut to the part that changed."""
    pair = f"<img id=a src='{as_data(before)}' hidden><img id=b src='{as_data(after)}' hidden>"
    change = draw(page, pair, None, 400, COMPARE)
    if change and not change["share"]:
        return "same"
    start, end = (max(change["top"] - 80, 0), change["end"] + 80) if change else (0, 3000)
    tall = min(max(end - start, 260), 1800)
    half = "<div style='width:50%;padding:12px'><p style='padding-bottom:8px'>{}</p><div style='height:{}px;overflow:hidden'><img src='{}' style='width:100%;margin-top:{}px'></div></div>"
    size = quietly("sips", "-g", "pixelWidth", after)
    wide = int((re.findall(r"pixelWidth: (\d+)", size.stdout.decode()) or [0])[0]) if size and size.returncode == 0 else 0
    column = 420 if wide and wide < 1000 else 760
    k = (column - 24) / wide if wide else 1
    draw(page, "<div style='display:flex'>" + "".join(half.format(title, round(tall * k), as_data(p), -round(start * k)) for title, p in (("Before", before), ("After", after)))
         + "</div>", to, column * 2)
    return f"{max(change['share'] * 100, 1):.0f}% of the picture changed" if change else "the size changed"


def purpose(folder):
    said = [e["text"] for e in store.decisions(folder) if e.get("by") == "user"][-6:]
    return "What the user decided here: " + "; ".join(said) + "." if said else (
        "Nobody has recorded what this screen is for. Say in one line what you take it to be.")


def look(what, name="", said="", *, size=None):
    """Take pictures and say how to use them. Returns (words, worked)."""
    if render.browser() and not (size and DEVICE_OR_PICTURE.search(what)):
        try:
            with render.Page() as page:
                return look_with(page, what, name, said, size=size)
        except render.CannotOpen as error:
            if not DEVICE_OR_PICTURE.search(what):
                return NOT_SEEN.format(error), False
    return look_with(None, what, name, said, size=size)


def name_of(what, name=""):
    return re.sub(r"[^\w-]+", "-", name or re.sub(r"^\w+://[^/]*/?|\.\w+$", "", what.split("/")[-1] if "://" not in what else what)).strip("-") or "home"


NOT_SEEN = "NOT LOOKED AT. {}\nTell the user plainly that nobody has seen this on a real screen."


def look_with(page, what, name, said, pieces=False, *, size=None):
    if size and DEVICE_OR_PICTURE.search(what):
        return NOT_SEEN.format("--size is for HTML and SVG. A phone or a picture already has a size."), False
    cwd, wanted = os.getcwd(), store.settings(os.getcwd())
    facts, address = [], ""
    with tempfile.TemporaryDirectory() as fresh:
        try:
            if what in ("iphone", "ios", "ipad"):
                pictures, proven, unsure = iphone(fresh, wanted["iphone"], said)
            elif what == "android":
                pictures, proven, unsure = android(fresh, wanted["android"], said)
            elif re.search(r"\.(?:png|jpe?g)$", what, re.I):
                if not os.path.exists(what):
                    raise NoPicture(f"There is no picture at {what}.")
                pictures, proven, unsure = {"picture": what}, [], []
            elif page:
                address = faults.address(what)
                pictures, proven, unsure, facts = web(fresh, address, page, size)
            else:
                raise NoPicture("No Chrome, Edge, Brave or Chromium was found on this computer.")
        except (NoPicture, render.CannotOpen) as error:
            return NOT_SEEN.format(error), False
        project = store.create(cwd)
        store.protect(project)
        name = name_of(what, name)
        shelf = os.path.join(project, "looks", name)
        os.makedirs(shelf, exist_ok=True)
        rounds = sorted({int(f.split("-")[0]) for f in os.listdir(shelf) if f.split("-")[0].isdigit()})
        number = (rounds[-1] if rounds else 0) + 1
        lines, compared = [], []
        for view, path in pictures.items():
            kept = os.path.join(shelf, f"{number:03d}-{view}.png")
            shutil.copy(path, kept)
            before = os.path.join(shelf, f"{rounds[-1]:03d}-{view}.png") if rounds else ""
            lines.append(f"  {view}: {kept}")
            if page and not (pieces and view == "desktop"):
                squint = kept.replace(".png", "-small.png")
                small(page, kept, squint)
                lines.append(f"  {view}, squinted: {squint}")
                if before and os.path.exists(before):
                    both = kept.replace(".png", "-beside-last.png")
                    change = compare(page, before, kept, both)
                    compared.append(f"  {view}: nothing changed since the last look" if change == "same" else f"  {view}: {both} ({change})")
        for old in rounds[:-(KEPT - 1)]:
            for f in os.listdir(shelf):
                if f.startswith(f"{old:03d}-"):
                    os.remove(os.path.join(shelf, f))
        if page and address and not size and not re.search(r"\.svg(?:[?#]|$)", address, re.I):
            import direction  # here, because direction draws with this module
            followed = direction.kept(page, name, address, cwd)
            if followed:
                facts.insert(0, followed)
    if pieces:
        return {"name": name, "number": number, "shelf": shelf, "address": address, "proven": proven, "unsure": unsure, "facts": facts,
                "compared": compared, "purpose": purpose(project)}, True
    words = [f"LOOK {number} at {name}", *lines]
    if compared:
        words += ["Before and after", *compared]
    if proven:
        words += [f"PROVEN faults {len(proven)}, fix these first", *[faults.say(f) for f in proven[:8]]]
    if facts or unsure:
        words += ["Measured, for you to judge", *[f"  {fact}" for fact in facts[:9]], *[faults.say(f) for f in unsure[:4]]]
    words += ["", purpose(project)]
    if not compared:
        words += ["Now open the pictures, the squinted one first.",
                  "1. Name the three things that stand out, in order. Is that the order this person needs?",
                  "2. Say what should be quieter. Quieter usually helps more than louder.",
                  "3. Change the ONE thing that helps this person most. Then look again."]
    else:
        words += ["Now open the before and after.", "1. Say what got better, and what got worse. Something usually did.",
                  "2. Keep the change only if it is better for this person. If not, put it back."]
        words += ["3. If one more change is clearly worth it, make that one and look again. If not, stop."] if number < ENOUGH else [
            "3. This screen has had enough looks for one round. Stop here unless something is plainly wrong."]
    words.append("You are judging from pictures, which you do less well than people. Tell the user what you were unsure about.")
    if address:
        words.append(f"Measured at {size[0]}x{size[1]}px." if size else "Measured at 320px and 1280px.")
    return "\n".join(words), True


def connected(kind, wanted):
    """Is there a phone to look at, without asking for anything?"""
    if kind == "iphone":
        return wanted != "off" and any(d["real"] or wanted in ("simulator", "either") for d in phones() or [])
    tool = adb() if wanted != "off" else None
    listed = quietly(tool, "devices", wait=8) if tool else None
    ids = re.findall(r"^(\S+)\tdevice$", listed.stdout.decode(), re.M) if listed else []
    return any(wanted in ("emulator", "either") if i.startswith("emulator-") else wanted != "emulator" for i in ids)
