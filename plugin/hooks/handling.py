"""Try controls in a disposable tab for a local file or loopback server."""
from pathlib import Path
import shutil
import time
from urllib.parse import quote, urlsplit, unquote

import feel
import render
import walk

SETTING = "handling"
WIDTH = 390
# A page can declare its own top-level history variable.
LISTEN = "((history) => " + walk.LISTEN + ")(window.history)"


def local_file(value):
    location = urlsplit(str(value))
    if location.scheme:
        feel.only_here(str(value))
        if location.scheme != "file" or location.netloc:
            raise feel.NotHere("Supply a local HTML file for these checks.")
        value = unquote(location.path)
    path = Path(value).expanduser().resolve()
    if not path.is_file() or path.suffix.lower() not in (".htm", ".html"):
        raise feel.NotHere("Supply a local HTML file for these checks.")
    feel.only_here(path.as_uri())
    return path


def address_of(value):
    raw = str(value)
    if raw.startswith(("localhost:", "127.0.0.1:", "[::1]:")):
        raw = "http://" + raw
    try:
        url = urlsplit(raw)
        if url.scheme in ("http", "https"):
            feel.only_here(raw)
            if (url.hostname not in ("localhost", "127.0.0.1", "::1") or url.username is not None
                    or url.port == 0 or "\\" in raw or any(c.isspace() for c in raw)):
                raise feel.NotHere("Supply a loopback address without credentials.")
            host = "[::1]" if url.hostname == "::1" else url.hostname
            if url.port and url.port != (443 if url.scheme == "https" else 80):
                host += f":{url.port}"
            return url._replace(netloc=host, path=quote(url.path or "/", safe="/:@%+$,;=-_.!~*'()")).geturl()
    except ValueError as error:
        raise feel.NotHere("Invalid local address.") from error
    return local_file(value).as_uri()


def restrict(page, address):
    """Allow only the original document and local assets. No requests during interactions."""
    site = urlsplit(address)
    page.nothing_leaves("failure")
    page.call("Browser.setDownloadBehavior", behavior="deny")
    page.call("Network.setBypassServiceWorker", bypass=True)
    if site.scheme == "file":
        page.call("Network.setBlockedURLs", urls=["http://*", "https://*", "ws://*", "wss://*"])
    page.call("Page.addScriptToEvaluateOnNewDocument", source="""
      for (const name of ['RTCPeerConnection','webkitRTCPeerConnection','WebTransport','Worker','SharedWorker'])
        try { Object.defineProperty(window, name, {value:undefined}); } catch {}
      try { Object.defineProperty(navigator, 'serviceWorker', {value:undefined}); } catch {}
      window.open = () => null;
      addEventListener('click', e => {
        if (e.target.closest?.('a[target],a[download]')) e.preventDefault();
      }, true);
    """)
    previous = page.meddle
    page.attempts = []

    def guard(event):
        request, kind = event["request"], event["resourceType"]
        url = urlsplit(request["url"])
        if request["method"] not in ("GET", "HEAD") or kind == "Ping":
            page.attempts.append("write")
            return previous(event)
        same = (url.scheme, url.hostname, url.port) == (site.scheme, site.hostname, site.port)
        if kind == "Document":
            if page.loading and same and request["url"].split("#")[0] == page.home:
                return previous(event)
            page.attempts.append("navigate")
        elif url.scheme in ("blob", "data") or same and (site.scheme == "file" or page.loading):
            return previous(event)
        page.send("Fetch.failRequest", requestId=event["requestId"], errorReason="Aborted")

    page.loading = False
    page.meddle = guard


def inspect_page(path):
    address = address_of(path)
    with render.Page() as page:
        restrict(page, address)

        def fresh():
            page.loading = True
            page.open(address, WIDTH)
            page.loading = False
            page.run(LISTEN)

        fresh()
        controls = page.run(r"""(() => {
          const has = s => !!document.querySelector(s);
          return {
            paste: has('textarea'),
            remove: has('button,[role=button],input[type=button],[onclick]'),
            drag: has('[draggable=true],input[type=file][multiple][accept*=image i]') ||
              [...document.querySelectorAll('li,[role=listitem],tr,[role=row]')].some(e=>['grab','move'].includes(getComputedStyle(e).cursor)),
            shortcut: has('kbd,[aria-keyshortcuts]') || [...document.scripts].some(s => /key(down|up|press)/i.test(s.text)) ||
              [window,document,document.body].some(t => t.onkeydown || t.onkeyup || t.onkeypress),
            choice: has('select:not([multiple]),input[type=radio],[role=tab],[role=menuitem],[role=combobox],[role=listbox]'),
            updates: has('ul,ol,tbody,[role=list],[role=feed],[role=log],[role=listbox]') &&
              [...document.scripts].some(s => s.src || /\bset(?:Interval|Timeout)\b/.test(s.text))
          };
        })()""")
        found = focus_checks(page)
        for name, check in (("paste", paste_checks), ("remove", removal_checks), ("drag", drag_checks),
                            ("shortcut", shortcut_checks), ("choice", choice_checks), ("updates", updates_checks)):
            if controls[name]:
                fresh()
                found.extend(check(page))
        return found


def finish(work):
    if not work.pages or not render.browser():
        return []
    from faults_check import as_it_was
    found, mirror = [], None
    deadline = time.monotonic() + 9
    try:
        for name in work.pages:
            path = (Path(work.root) / name).resolve()
            if time.monotonic() >= deadline:
                break
            if not path.is_file() or Path(work.root).resolve() not in path.parents:
                continue
            try:
                now = inspect_page(path)
                if not now:
                    continue
                old = set()
                if name not in work.changed or work.changed[name] is not None:
                    if time.monotonic() >= deadline:
                        break
                    if not mirror:
                        mirror = as_it_was(str(work.root), work.changed)
                    old = {key for key, _ in inspect_page(Path(mirror) / name)}
                for key, words in now:
                    if key not in old:
                        found.append((f"{name}:{key}", f"{name} at {WIDTH}px · {words}"))
            except (render.CannotOpen, feel.NotHere, OSError):
                continue
    finally:
        if mirror:
            shutil.rmtree(mirror, ignore_errors=True)
    return found


def run(args):
    try:
        results = inspect_page(args.page)
    except (render.CannotOpen, feel.NotHere, OSError) as error:
        raise SystemExit(f"Handling check incomplete. {error}") from error
    print(f"{args.page} · {WIDTH}px wide · local · sampled focus, paste, removal, dragging, shortcuts, choices and live lists")
    for _, words in results:
        print(words)
    if not results:
        print("No fault reproduced in the sampled controls.")


def add(commands):
    parser = commands.add_parser("handle", help="try controls on a local HTML file or loopback address")
    parser.add_argument("page")
    parser.set_defaults(run=run)


def key(page, name, code, shift=False):
    for event in ("rawKeyDown", "keyUp"):
        page.call("Input.dispatchKeyEvent", type=event, key=name, code=name,
                  windowsVirtualKeyCode=code, modifiers=8 if shift else 0)


FOCUS = r"""
(() => {
  const seen = [new Set(), new Set()], found = new Set();
  let previous = document.activeElement;
  const name = e => e.localName + (e.id ? '#' + e.id : e.classList.length ? '.' + e.classList[0] : '');
  const moving = e => e.getAnimations().some(a => a.playState === 'running' || a.pending);
  function measure(e) {
    const r = e.getBoundingClientRect();
    if (r.width < 2 || r.height < 2 || r.left < 0 || r.top < 0 || r.right > innerWidth || r.bottom > innerHeight) return;
    const x = (r.left + r.right)/2, y = (r.top + r.bottom)/2;
    const stack = document.elementsFromPoint(x, y), at = stack.indexOf(e);
    let {left, top, bottom, right} = r;
    // A closed ancestor must actually hide the control. A transparent input
    // on top of a custom control and an offscreen link are inconclusive.
    for (let p = e.parentElement; p && p !== document.body; p = p.parentElement) {
      const s = getComputedStyle(p);
      if (s.display === 'contents') continue;
      if (+s.opacity === 0) return ['closed', p, 'is transparent'];
      if (s.display === 'inline' || s.transform !== 'none' || s.overflowClipMargin && s.overflowClipMargin !== '0px') continue;
      const q = p.getBoundingClientRect();
      if (['hidden', 'clip'].includes(s.overflowX)) {
        left = Math.max(left, q.left + parseFloat(s.borderLeftWidth));
        right = Math.min(right, q.right - parseFloat(s.borderRightWidth));
      }
      if (['hidden', 'clip'].includes(s.overflowY)) {
        top = Math.max(top, q.top + parseFloat(s.borderTopWidth));
        bottom = Math.min(bottom, q.bottom - parseFloat(s.borderBottomWidth));
      }
      if ((left >= right || top >= bottom) && at < 0 && getComputedStyle(e).pointerEvents !== 'none')
        return ['closed', p, 'clips it completely'];
    }
    if (at <= 0 || found.has('covered')) return;
    // Pointer interception alone proves nothing. Require an opaque surface
    // in front of this control at the centre, edges and corners.
    for (const bar of stack.slice(0, at)) {
      const s = getComputedStyle(bar);
      if (!['sticky', 'fixed'].includes(s.position) || bar.contains(e) || e.contains(bar) ||
          !s.backgroundColor.startsWith('rgb(') || s.backgroundClip !== 'border-box') continue;
      for (let p = bar; p; p = p.parentElement) {
        const a = getComputedStyle(p);
        if (+a.opacity !== 1 || a.filter !== 'none' || a.mixBlendMode !== 'normal' ||
            a.maskImage !== 'none' || a.clipPath !== 'none' || moving(p)) return;
      }
      const q = bar.getBoundingClientRect();
      if (q.left > r.left || q.top > r.top || q.right < r.right || q.bottom < r.bottom) continue;
      for (const u of [r.left + .5, x, r.right - .5]) for (const v of [r.top + .5, y, r.bottom - .5]) {
        const layers = document.elementsFromPoint(u, v), i = layers.indexOf(bar);
        if (i < 0 || i >= layers.indexOf(e)) return;
      }
      return ['covered', bar, s.position];
    }
  }
  window.__handlingTab = async reverse => {
    const e = document.activeElement;
    if (!e || e === previous) return false;
    previous = e;
    if (e === document.body || seen[reverse].has(e)) return false;
    seen[reverse].add(e);
    const first = measure(e);
    if (!first || found.has(first[0])) return true;
    // Let a focus handler reveal a skip link, expand a panel or move focus.
    await new Promise(done => setTimeout(done, 300));
    if (e !== document.activeElement) return true;
    for (let p = e; p; p = p.parentElement) if (moving(p)) return true;
    const next = measure(e);
    if (!next || !next.every((v, i) => v === first[i])) return true;
    const [kind, parent, why] = next;
    found.add(kind);
    const label = (e.getAttribute('aria-label') || e.innerText || '').replace(/\s+/g, ' ').trim().slice(0, 40);
    return [kind, label ? '"' + label + '"' : name(e), name(parent), why];
  };
})()
"""


def focus_checks(page):
    """Walk both ways on a freshly opened local page with nothing_leaves active."""
    results, until = [], time.monotonic() + 1.5
    page.run(FOCUS)
    steps = ""
    try:
        for reverse in (0, 1):
            for n in range(1, 49):
                if time.monotonic() >= until or len(results) == 2:
                    return results
                key(page, "Tab", 9, shift=bool(reverse))
                count = ("Shift+Tab" if reverse else "Tab") + (" once" if n == 1 else f" {n} times")
                hit = page.run(f"window.__handlingTab?.({reverse})")
                if not hit:
                    break
                if hit is True:
                    continue
                kind, target, parent, why = hit
                issue = (f"the surrounding {parent} {why}. Keep the panel hidden or inert until it opens" if kind == "closed" else
                         f"the {why} {parent} covers it completely. Reserve space with scroll-padding or scroll-margin")
                results.append((kind, f"Press {steps}{count}. Focus goes to {target}, but {issue}."))
            steps = count + ", then "
    finally:
        page.run("delete window.__handlingTab")
    return results


_EDIT_FIELDS = r"""
(() => {
  const fields = window.__controls = [];
  for (const e of document.querySelectorAll('textarea')) {
    if (e.matches(':disabled,[readonly]') || e.closest('[inert],[aria-disabled=true],[aria-readonly=true]') ||
        !e.checkVisibility({opacityProperty:true, visibilityProperty:true}) || e.maxLength > 50000) continue;
    const labels = [...e.labels].map(l => l.innerText);
    for (const id of (e.getAttribute('aria-labelledby') || '').split(/\s+/)) labels.push(document.getElementById(id)?.innerText);
    const hint = [e.autocomplete,e.inputMode,e.id,e.name,e.placeholder,e.title,e.getAttribute('aria-label'),...labels]
      .join(' ').replace(/([a-z])([A-Z])/g, '$1 $2').replaceAll('_',' ');
    if (/\b(code|otp|pin|token|password|numeric|decimal|tel|iban|zip|digits?)\b/i.test(hint)) continue;
    if (e.maxLength >= 0 && e.maxLength <= 8) continue;
    fields.push(e);
  }
  fields.sort((a,b) => (a.maxLength < 0) - (b.maxLength < 0));
  return Math.min(fields.length, 4);
})()
"""

_EDIT_SELECT = r"""
(() => {
  const e = window.__controls[%d];
  e.focus();
  e.select();
  if (document.activeElement !== e || e.selectionStart || e.selectionEnd !== e.value.length) return null;
  const name = e.getAttribute('aria-label') || e.labels[0]?.innerText || e.name || e.id || e.placeholder;
  return {name:(name || 'textarea ' + ([...document.querySelectorAll('textarea')].indexOf(e)+1)).replace(/\s+/g,' ').slice(0,50),
          size:e.maxLength > 0 ? e.maxLength + 50 : 4096};
})()
"""

_EDIT_READ = r"""
(() => {
  const e = window.__controls?.[%d];
  return e && document.activeElement === e && e.checkVisibility() ? e.value : null;
})()
"""


def paste_checks(page):
    """One browser insertion per field, without reading or changing the clipboard."""
    for i in range(page.run(_EDIT_FIELDS)):
        if not page.run(feel.SPOT % i):
            continue
        field = page.run(_EDIT_SELECT % i)
        if not field:
            continue
        size = min(field["size"], 50050)
        line = "The box arrived this morning. It had a dent in one corner. "
        text = (line * (size // len(line) + 1))[:size - 1] + "."
        page.call("Input.insertText", text=text)
        page.rest(0.1)
        kept = page.run(_EDIT_READ % i)
        if kept and len(kept) < size and text.startswith(kept):
            page.rest(0.4)
            if page.run(_EDIT_READ % i) == kept:
                return [("paste", f'Paste {size} characters at once in "{field["name"]}". Only the first {len(kept)} remain. '
                          'Keep the whole text, show how many characters to cut and check the limit before sending.')]
    return []


_REMOVE_BUTTON = r"""
(() => {
  for (const [index, e] of window.__controls.entries()) {
    if (!e.matches('button,input[type=button],[role=button]') || e.tabIndex < 0 ||
        e.closest('a,[inert],[aria-disabled=true]') || e.form && e.type !== 'button') continue;
    const name = (e.getAttribute('aria-label') || e.title || e.innerText || e.value || '').trim().replace(/\s+/g,' ');
    if (!/^(remove|delete)\b/i.test(name) || /\b(all|selected|account|list|project|everything)\b/i.test(name)) continue;
    const row = e.closest('li,[role=listitem],tr,[role=row]');
    if (!row) continue;
    const list = row.parentElement;
    const count = () => [...list.children].filter(r => r.matches('li,[role=listitem],tr,[role=row]')).length;
    const before = count(), address = location.href;
    if (before < 2) continue;
    window.__lostAfterRemoval = () => location.href === address && list.isConnected && !row.isConnected &&
        !e.isConnected && count() === before - 1 && document.activeElement === document.body &&
        !list.closest('[aria-busy=true]') && !document.querySelector('dialog[open], [aria-modal=true]:not([hidden])');
    return {index, name:name.slice(0,50), number:[...list.children].indexOf(row)+1};
  }
})()
"""


def removal_checks(page):
    """Try one explicit remove button. Require both a missing row and lost focus."""
    page.run(walk.PRESSABLE)
    button = page.run(_REMOVE_BUTTON)
    if not button or not page.run(feel.SPOT % button["index"]):
        return []
    page.run(LISTEN)
    if not page.run("(() => {const e = window.__controls[%d]; e.focus(); return document.activeElement === e})()" % button["index"]):
        return []
    dialogs, changes = page.dialogs, page.changes
    key = dict(key="Enter", code="Enter", windowsVirtualKeyCode=13)
    page.call("Input.dispatchKeyEvent", type="keyDown", text="\r", **key)
    page.call("Input.dispatchKeyEvent", type="keyUp", **key)
    page.rest(0.75)
    if page.run("window.__lostAfterRemoval?.()") and (page.dialogs, page.changes) == (dialogs, changes):
        return [("removal", f'Focus "{button["name"]}" in row {button["number"]} and press Enter. '
                 'The row disappears and focus falls back to the page body. Move focus to the next item or the previous one.')]
    return []


_DRAG_PAIR = r"""
(async () => {
  const visible = e => e.checkVisibility({opacityProperty:true,visibilityProperty:true});
  const item = e => e && (e.matches('[draggable=true]') || ['grab','move'].includes(getComputedStyle(e).cursor)) && visible(e);
  const pair = () => [...document.querySelectorAll('li,[role=listitem],tr,[role=row],[draggable=true]')]
    .find(e => item(e) && item(e.nextElementSibling));
  let a = pair(), added = false;
  const picker = document.querySelector('input[type=file][multiple][accept*=image i]:not(:disabled)');
  if (!a && picker && /\bdrag\b.{0,80}\b(re)?order\b/i.test(document.body.innerText)) {
    // Fill an empty sorter with two in-memory samples. No access to personal files.
    const data = new DataTransfer(), canvas = document.createElement('canvas');
    canvas.width = canvas.height = 4;
    for (const name of ['one.png','two.png']) {
      const blob = await new Promise(done => canvas.toBlob(done));
      data.items.add(new File([blob], name, {type:'image/png'}));
      canvas.getContext('2d').fillRect(0,0,4,4);
    }
    picker.files = data.files;
    picker.dispatchEvent(new Event('change', {bubbles:true}));
    await new Promise(done => setTimeout(done, 100));
    a = pair(); added = true;
  }
  if (!a) return;
  const b = a.nextElementSibling, list = a.parentElement, index = [...list.children].indexOf(a);
  const actions = 'button,a[href],select,input,[role=button],[role=menuitem],[onclick],[aria-haspopup]';
  const alternative = () => [...document.querySelectorAll(actions)].some(e => visible(e) &&
    (e.matches('select,[aria-haspopup]') || /\b(move|reorder|rearrange|position|up|down|left|right|before|after|swap|more|options)\b|[↑↓←→▲▼⋮…]/i
      .test([e.innerText,e.title,e.getAttribute('aria-label'),e.type === 'button' ? e.value : ''].join(' '))));
  const centre = e => {
    const r = e.getBoundingClientRect(), x = r.left + r.width/2, y = r.top + r.height/2;
    const hit = document.elementFromPoint(x,y);
    return hit && e.contains(hit) && !hit.closest('a,button,select,input,[role=button]') ? {x,y} : null;
  };
  a.scrollIntoView({block:'center',behavior:'instant'});
  window.__dragPair = moved => {
    if (!list.isConnected || alternative() || list.children[index] !== (moved ? b : a) ||
        list.children[index+1] !== (moved ? a : b)) return;
    const start = centre(a), end = centre(b);
    if (start && end) return {start,end,added,index,native:a.draggable};
  };
  return window.__dragPair(false);
})()
"""


def drag_checks(page):
    """Compare taps with a real drag on the same adjacent pair."""
    pair = page.run(_DRAG_PAIR)
    for target in ("start", "end"):
        if not pair:
            return []
        spot = pair[target]
        feel.press(page, spot)
        feel.release(page, spot["x"], spot["y"])
        page.rest(0.12)
        pair = page.run("window.__dragPair?.(false)")
    if not pair:
        return []
    start, end = pair["start"], pair["end"]
    # Native HTML drag can enter the system drag loop for several seconds.
    # Let Chromium start the drag, then deliver its data in this tab only.
    caught, original = [], page.handle

    def intercept(message):
        if message.get("method") == "Input.dragIntercepted":
            caught.append(message["params"]["data"])
        original(message)

    if pair["native"]:
        page.call("Input.setInterceptDrags", enabled=True)
        page.handle = intercept
    try:
        feel.press(page, start)
        for fraction in (0.2, 0.95, 1):
            point = {k: start[k] + (end[k] - start[k]) * fraction for k in ("x", "y")}
            page.call("Input.dispatchMouseEvent", type="mouseMoved", button="left", buttons=1, **point)
            if caught:
                break
        if pair["native"] and not caught:
            page.rest(0.05)
        if caught:
            for event in ("dragEnter", "dragOver", "drop"):
                page.call("Input.dispatchDragEvent", type=event, data=caught[0], **end)
        feel.release(page, end["x"], end["y"])
    finally:
        if pair["native"]:
            page.handle = original
            page.call("Input.setInterceptDrags", enabled=False)
    page.rest(0.2)
    if not page.run("window.__dragPair?.(true)"):
        return []
    first = pair["index"] + 1
    setup = "Add two photos. " if pair["added"] else ""
    return [("drag", f"{setup}Tap item {first} then item {first+1}. Their order stays the same. "
             "A drag between them swaps them. I found no move control. Offer Move up and Move down buttons.")]


_SHORTCUTS = r"""
(() => {
  const idle = () => document.activeElement === document.body && !document.body.isContentEditable;
  if (!idle()) return [];
  for (const e of document.querySelectorAll('button,input,select,summary,a,[role=switch],[role=button],[role=checkbox]')) {
    const ids = (e.getAttribute('aria-labelledby') || '').split(/\s+/);
    const hint = [e.id, e.name, e.title, e.textContent, e.getAttribute('aria-label'),
      ...[...e.labels || []].map(l => l.textContent), ...ids.map(id => document.getElementById(id)?.textContent)].join(' ');
    if (/shortcut|hot.?key|key.?bind|remap|keyboard|\bkeys\b/i.test(hint)) return [];
  }
  const letters = new Set();
  for (const e of document.querySelectorAll('[aria-keyshortcuts],kbd'))
    for (const k of (e.getAttribute('aria-keyshortcuts') || e.textContent).trim().split(/\s+/))
      if (/^[a-z]$/i.test(k)) letters.add(k.toLowerCase());
  const sources = [...document.scripts].map(s => s.textContent).filter(s => /key(down|up|press)/i.test(s));
  for (const t of [window, document, document.body]) sources.push(t.onkeydown, t.onkeyup, t.onkeypress);
  for (const s of sources) if (s)
    for (const m of String(s).matchAll(/(?:===?|case)\s*['"](?:Key)?([a-z])['"]/gi)) letters.add(m[1].toLowerCase());
  // Compare inside one real keystroke. An unrelated timer between presses cannot count.
  const read = () => document.body.innerText.split(/\n+/).concat(
    [...document.querySelectorAll('[aria-pressed]')].map(e => e.innerText + ' pressed=' + e.getAttribute('aria-pressed')));
  const before = new WeakMap();
  window.__shortcut = '';
  for (const type of ['keydown', 'keypress', 'keyup']) {
    addEventListener(type, e => { if (e.isTrusted && idle()) before.set(e, read()); }, true);
    addEventListener(type, e => {
      const old = before.get(e);
      if (!old || window.__shortcut) return;
      const next = read(), was = new Set(old), now = new Set(next);
      const changed = next.find(t => t.trim() && !was.has(t));
      const gone = old.find(t => t.trim() && !now.has(t));
      if (changed || gone) window.__shortcut = (changed ? 'shows' : 'removes') + ' "' +
        (changed || gone).replace(/\s+/g, ' ').trim().slice(0, 48) + '"';
    });
  }
  return [...letters].slice(0, 6);
})()
"""


def shortcut_checks(page):
    for letter in page.run(_SHORTCUTS):
        args = dict(key=letter, code="Key" + letter.upper(), windowsVirtualKeyCode=ord(letter.upper()))
        page.call("Input.dispatchKeyEvent", type="keyDown", text=letter, **args)
        page.call("Input.dispatchKeyEvent", type="keyUp", **args)
        effect = page.run("window.__shortcut")
        if effect:
            return [("shortcut", f'Press "{letter}" with no control focused. The page {effect}. '
                     'I found no shortcut setting here. Let people turn off or remap single-letter shortcuts.')]
        if not page.run("document.activeElement === document.body && !document.body.isContentEditable"):
            break
    return []


_CHOICES = r"""
(() => {
  const fields = window.__controls = [], groups = [];
  for (const e of document.querySelectorAll('select:not([multiple]),input[type=radio]')) {
    if (e.tabIndex < 0 || e.matches(':disabled') || e.closest('[inert],[aria-disabled=true]') ||
        !e.checkVisibility({opacityProperty:true, visibilityProperty:true})) continue;
    if (e.type === 'radio') {
      if (!e.name) continue;
      const group = groups.find(g => g[0].form === e.form && g[0].name === e.name);
      if (group) group.push(e);
      else groups.push([e]);
    } else if ([...e.options].some(o => !o.selected && !o.matches(':disabled,[hidden]'))) fields.push(e);
  }
  for (const group of groups) if (group.length > 1) fields.push(group.find(e => e.checked) || group[0]);

  const seen = new Set();
  for (const e of document.querySelectorAll('[role=tab],[role=menuitem],[role=combobox],[role=listbox]')) {
    const group = e.closest('[role=tablist],[role=menu],[role=menubar]') || e;
    if (seen.has(group) || e.tabIndex < 0 || e.matches(':disabled,[aria-disabled=true],select') ||
        !e.checkVisibility({opacityProperty:true, visibilityProperty:true})) continue;
    seen.add(group);
    fields.push(e);
  }

  // submit() bypasses the submit event. Stop both routes in the disposable page.
  let current;
  addEventListener('submit', event => {
    if (current) { current.action = 'submit the form'; event.preventDefault(); }
  }, true);
  HTMLFormElement.prototype.submit = () => { if (current) current.action = 'submit the form'; };
  window.navigation?.addEventListener('navigate', event => {
    if (current && !event.destination.sameDocument) {
      current.action = 'navigate away';
      if (event.cancelable) event.preventDefault();
    }
  });
  window.__choose = i => {
    current = null;
    const e = fields[i];
    e.focus();
    if (document.activeElement !== e) return;
    const name = e.getAttribute('aria-label') || e.labels?.[0]?.innerText || e.innerText || e.id || e.name || e.localName;
    const option = e.options && [...e.options].find(o => !o.selected && !o.matches(':disabled,[hidden]'));
    if (e.options && !option) return;
    const main = e.closest('main,[role=main]');
    current = {path:location.pathname, field:e, heading:main?.querySelector('h1')};
    const right = e.matches('[role=tab],[role=menubar] *') && !e.closest('[aria-orientation=vertical]');
    if (option) {
      e.selectedIndex = option.index;
      for (const type of ['input','change']) e.dispatchEvent(new Event(type, {bubbles:true}));
    }
    return {name:name.trim().replace(/\s+/g,' ').slice(0,50), right, option:option ? option.index + 1 : 0};
  };
  window.__choiceResult = () => {
    const was = current;
    current = null;
    if (was.action) return was.action;
    if (location.pathname !== was.path) return 'navigate away';
    if (!was.field.isConnected && was.heading && !was.heading.isConnected) {
      const title = document.querySelector('main h1,[role=main] h1');
      if (title && title.innerText.trim() && title.innerText.trim() !== was.heading.textContent.trim())
        return 'replace the page and remove the choice';
    }
    return '';
  };
  return Math.min(fields.length, 6);
})()
"""


def choice_checks(page):
    """A change of context while choosing. Updating the visible results alone is fine."""
    for i in range(page.run(_CHOICES)):
        if not page.run(feel.SPOT % i):
            continue
        before = len(page.attempts)
        field = page.run("window.__choose(%d)" % i)
        if not field:
            continue
        if field["option"]:
            step = f'Choose option {field["option"]} in "{field["name"]}"'
        else:
            direction, code = ("Right", 39) if field["right"] else ("Down", 40)
            step = f'Focus "{field["name"]}" and press {direction} Arrow'
            key(page, "Arrow" + direction, code)
        page.rest(0.08)
        action = "navigate away" if "navigate" in page.attempts[before:] else page.run("window.__choiceResult?.()")
        if action:
            return [("choice", f"{step}. The page tries to {action} while you are still choosing. "
                     "Wait for a separate Apply or Continue button.")]
    return []


_UPDATES = r"""
(() => {
  const visible = e => e.checkVisibility({opacityProperty:true, visibilityProperty:true});
  const pause = () => {
    for (const e of document.querySelectorAll('button,input,select,a[href],[role=button],[role=switch],[role=checkbox],[onclick]')) {
      if (e.matches(':disabled') || e.closest('[inert],[aria-disabled=true]')) continue;
      const labels = [...(e.labels || [])];
      if (!visible(e) && !labels.some(visible)) continue;
      const ids = (e.getAttribute('aria-labelledby') || '').split(/\s+/);
      const text = [e.innerText,e.title,e.getAttribute('aria-label'),e.type === 'button' && e.value,
        ...labels.map(l => l.innerText),...ids.map(id => document.getElementById(id)?.innerText)].join(' ');
      if (/\b(pause|stop|freeze|hold|refresh|frequency|live|auto[ -]?updates?|updates? every)\b|⏸/i.test(text)) return true;
    }
    return false;
  };
  if (pause()) return false;
  let hit;
  const rows = e => [...e.children].filter(visible).map(r => r.innerText?.trim()).filter(Boolean);
  const watch = [...document.querySelectorAll('ul,ol,tbody,[role=list],[role=feed],[role=log],[role=listbox]')]
    .filter(e => visible(e) && !e.closest('[aria-busy=true],[role=timer]')).slice(0, 12);
  for (const e of watch) {
    let before = rows(e), first;
    const observer = new MutationObserver(() => {
      if (hit || !visible(e)) return;
      const after = rows(e);
      if (!after.length) return;
      const changed = after.filter((s,i) => s !== before[i]);
      // Ignore a clock or an age changing by a few digits in a single row.
      const words = s => s.replace(/\d+/g,'#');
      const moved = after.length !== before.length || changed.length > 1 ||
        after.some((s,i) => words(s) !== words(before[i]));
      before = after;
      if (!moved) return;
      const now = performance.now();
      if (first === undefined) first = now;
      else if (now - first >= 200) {
        hit = e;
        observer.disconnect();
      }
    });
    observer.observe(e, {subtree:true, childList:true, characterData:true});
  }
  window.__handlingUpdates = () => {
    if (!hit || !visible(hit) || pause() || document.body.innerText.trim() === hit.innerText.trim()) return '';
    return hit.localName + (hit.id ? '#' + hit.id : ' ' + (watch.indexOf(hit) + 1));
  };
  return watch.length > 0;
})()
"""


def updates_checks(page):
    """Run last on a fresh tab. The browser pauses its clock when the budget expires."""
    if not page.run(_UPDATES):
        return []
    expired = "Emulation.virtualTimeBudgetExpired"
    deadline = time.time() + 1.5
    page.call("Emulation.setVirtualTimePolicy", wait=1.5, policy="advance", budget=15000, maxVirtualTimeTaskStarvationCount=100)
    while expired not in page.events:
        if time.time() >= deadline:
            raise render.CannotOpen("the update check took too long")
        page.events.append(page.receive(deadline).get("method"))
    target = page.run("window.__handlingUpdates?.()")
    if target:
        return [("updates", f"Leave the page untouched for 15 seconds. Rows in {target} change at least twice. "
                 "No pause or refresh control was found. Let people pause updates or choose how often to receive them.")]
    return []
