"""Opens a page in a browser that is already installed and measures it.

Uses a fresh, empty browser profile, so no sign-ins or cookies are involved.
Needs nothing beyond Python and Chrome, Edge, Brave or Chromium.
"""
import base64
from contextlib import contextmanager
from contextvars import ContextVar
import fcntl
import json
import os
import re
import select
import shutil
import subprocess
import tempfile
import time
from urllib.parse import unquote_to_bytes, urlsplit

BROWSERS = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge",
]
NARROW, WIDE = 320, 1280

MEASURE = r"""
(async (width) => {
  const out = {proven: [], look: [], unchecked: {}};
  const skip = (why) => { out.unchecked[why] = (out.unchecked[why] || 0) + 1; };
  const short = (s) => (s || '').replace(/\s+/g, ' ').trim().slice(0, 50);
  const where = (el) => {
    const cls = typeof el.className === 'string' ? el.className.trim().split(/\s+/).slice(0, 2).filter(Boolean) : [];
    return el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + cls.map((c) => '.' + c).join('');
  };
  const add = (list, rule, el, detail) => out[list].push({rule, where: el ? where(el) : 'page', text: el ? short(el.innerText || el.value || el.alt) : '', detail});
  // A standalone drawing has no HTML head, body or canvas. Its own viewport,
  // not the phone's page width, is the boundary that matters for the lettering.
  if (document.documentElement instanceof SVGSVGElement) {
    const svg = document.documentElement, frame = svg.getBoundingClientRect();
    for (const el of svg.querySelectorAll('text')) {
      const box = el.getBoundingClientRect();
      if (!box.width || !box.height || !el.checkVisibility({opacityProperty:true, visibilityProperty:true})) continue;
      if (box.left < frame.left - 1 || box.top < frame.top - 1 ||
          box.right > frame.right + 1 || box.bottom > frame.bottom + 1) {
        out.look.push({rule:'text outside drawing', where:where(el), text:short(el.textContent),
          detail:'the text box crosses the edge of the SVG. Check for cut letters'});
      }
    }
    skip('SVG paint, masks and text contrast');
    return out;
  }
  if (!document.body || !document.head) {
    skip('document without an HTML body or SVG root');
    return out;
  }
  const quiet = document.createElement('style');
  quiet.textContent = '*,*::before,*::after{transition:none!important;caret-color:transparent!important}';
  document.head.append(quiet);

  const canvas = document.createElement('canvas'); canvas.width = canvas.height = 1;
  const pen = canvas.getContext('2d', {willReadFrequently: true});
  const rgba = (c) => { pen.clearRect(0, 0, 1, 1); pen.fillStyle = '#000'; pen.fillStyle = c; pen.fillRect(0, 0, 1, 1);
    const d = pen.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const over = (a, b) => { const t = a[3] + b[3] * (1 - a[3]); return t ? [0, 1, 2].map((i) => (a[i] * a[3] + b[i] * b[3] * (1 - a[3])) / t).concat(t) : [0, 0, 0, 0]; };
  const light = (c) => { const f = c.slice(0, 3).map((v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }); return 0.2126 * f[0] + 0.7152 * f[1] + 0.0722 * f[2]; };
  const seen = (el) => { const s = getComputedStyle(el), r = el.getBoundingClientRect(); return r.width > 1 && r.height > 1 && s.visibility === 'visible' && s.display !== 'none' && +s.opacity > 0.05; };
  const hexOf = (c) => '#' + c.slice(0, 3).map((v) => Math.round(v).toString(16).padStart(2, '0')).join('');

  // Text against what is really behind it.
  const texts = new Set();
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) if (walk.currentNode.data.trim().length > 1) texts.add(walk.currentNode.parentElement);
  for (const el of texts) {
    if (!el || ['SCRIPT', 'STYLE', 'NOSCRIPT', 'TITLE', 'OPTION'].includes(el.tagName) || !el.checkVisibility({opacityProperty: true, visibilityProperty: true}) || !seen(el)) continue;
    if (el.closest('[aria-hidden=true],[disabled],[aria-disabled=true],fieldset:disabled,svg')) continue;
    const style = getComputedStyle(el), range = document.createRange(); range.selectNodeContents(el);
    const box = [...range.getClientRects()].find((r) => r.width > 2 && r.height > 2);
    if (!box) continue;
    if (box.right < 0 || box.left > innerWidth || box.bottom < 0) continue;
    if (box.top > innerHeight) { skip('text far down the page'); continue; }
    if (style.webkitTextFillColor !== style.color || /text/.test(style.webkitBackgroundClip) || style.textShadow !== 'none' || style.mixBlendMode !== 'normal') { skip('text with special effects'); continue; }
    const x = Math.min(Math.max(box.left + Math.min(box.width / 2, 40), 0), innerWidth - 1), y = box.top + box.height / 2;
    const stack = document.elementsFromPoint(x, y), at = stack.indexOf(el);
    let layers = at >= 0 ? stack.slice(at) : [];
    if (at < 0) for (let p = el; p; p = p.parentElement) layers.push(p);
    let back = [0, 0, 0, 0], unsure = false, dim = 1;
    for (let p = el; p; p = p.parentElement) { const s = getComputedStyle(p); dim *= +s.opacity; if (s.filter !== 'none' || s.backdropFilter && s.backdropFilter !== 'none') unsure = true; }
    if (dim < 0.99) { skip('see-through text'); continue; }
    for (const p of layers) {
      const s = getComputedStyle(p);
      if (s.backgroundImage !== 'none' || ['IMG', 'VIDEO', 'CANVAS', 'svg', 'IFRAME', 'PICTURE'].includes(p.tagName) || +s.opacity < 0.99) { unsure = true; break; }
      for (const half of ['::before', '::after']) { const g = getComputedStyle(p, half); if (g.content !== 'none' && g.position === 'absolute' && (g.backgroundImage !== 'none' || rgba(g.backgroundColor)[3] > 0)) unsure = true; }
      back = over(back, rgba(s.backgroundColor));
      if (back[3] > 0.995) break;
    }
    if (unsure) { skip('text over images, gradients or effects'); continue; }
    back = over(back, rgba(getComputedStyle(document.documentElement).colorScheme.includes('dark') && matchMedia('(prefers-color-scheme: dark)').matches ? '#121212' : '#fff'));
    const ink = over(rgba(style.color), back), a = light(ink), b = light(back);
    const ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05), size = parseFloat(style.fontSize);
    const need = size >= 24 || (size >= 18.66 && +style.fontWeight >= 700) ? 3 : 4.5;
    if (ratio < need - 0.02) add('proven', 'hard to read', el, `contrast ${ratio.toFixed(1)} to 1, needs ${need}. ${hexOf(ink)} on ${hexOf(back)}, ${Math.round(size)}px`);
  }

  // Wider than a phone.
  const root = document.documentElement;
  if (root.scrollWidth > root.clientWidth + 1) {
    const wide = [...document.body.querySelectorAll('*')].filter((el) => {
      if (el.getBoundingClientRect().right <= root.clientWidth + 1 || !seen(el)) return false;
      for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) if (/auto|scroll|hidden|clip/.test(getComputedStyle(p).overflowX)) return false;
      return true;
    });
    const cause = wide.filter((el) => !wide.some((o) => o !== el && el.contains(o)))[0];
    if (!cause || !cause.closest('table,pre,[role=table],iframe'))
      add('proven', 'scrolls sideways', cause || null, `the page is ${root.scrollWidth}px wide on a ${width}px screen`);
  }

  // Too small to tap, not inside a sentence.
  const targets = [...document.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,[role=button],[role=link],summary')].filter(seen);
  // WCAG 2.5.8. Boundary contact is allowed. Keep this advisory because an
  // essential placement or an alternative action may need human judgement.
  const boxes = targets.filter(el => !el.matches(':disabled') && !el.closest('[inert]') &&
    getComputedStyle(el).pointerEvents !== 'none').map(el => {
    const r = el.getBoundingClientRect();
    return {el, r, x: r.left + r.width / 2, y: r.top + r.height / 2, small: r.width < 24 || r.height < 24};
  });
  const prose = new WeakMap();
  const inline = el => getComputedStyle(el).display.startsWith('inline');
  const hasWords = node => {
    if (node.nodeType === Node.TEXT_NODE) return /[\p{L}\p{N}]/u.test(node.data);
    if (node.nodeType !== Node.ELEMENT_NODE || node.matches('a,button,input,select,textarea,[role=button],[role=link],summary') ||
        !inline(node) || !seen(node)) return false;
    return [...node.childNodes].some(hasWords);
  };
  const inSentence = el => {
    if (!inline(el)) return false;
    let block = el.parentElement;
    while (block.parentElement && inline(block)) block = block.parentElement;
    if (!prose.has(block)) prose.set(block, [...block.childNodes].some(hasWords));
    return prose.get(block);
  };
  const destination = el => el.matches('a[href]') && !el.hasAttribute('download') &&
    el.getAttribute('href') && el.getAttribute('href') !== '#' && !el.hasAttribute('onclick') &&
    /^(https?:|file:)/.test(el.href) ? JSON.stringify([el.href, el.target]) : null;
  const alternatives = new Set(boxes.filter(b => !b.small).map(b => destination(b.el)).filter(Boolean));
  for (const {el, r, x, y, small} of boxes) {
    if (!small || inSentence(el) || alternatives.has(destination(el)) || el.closest('label') ||
        (['checkbox', 'radio'].includes(el.type) && getComputedStyle(el).appearance !== 'none')) continue;
    const crowded = boxes.some(other => {
      if (other.el.contains(el) || el.contains(other.el)) return false;
      if (other.small && Math.hypot(other.x - x, other.y - y) < 24) return true;
      // A long narrow neighbour can extend outside its own circle.
      const q = other.r;
      return Math.hypot(Math.max(q.left - x, 0, x - q.right), Math.max(q.top - y, 0, y - q.bottom)) < 12;
    });
    if (crowded) add('look', 'small target', el, `${Math.round(r.width)} by ${Math.round(r.height)}px, close to another one`);
  }

  for (const el of document.images) if (!el.hasAttribute('alt') && seen(el) && !el.closest('[aria-hidden=true],[role=presentation],[role=none]') && !el.getAttribute('aria-label'))
    add('proven', 'image without a description', el, `add alt text, or alt="" if it is decoration. ${(el.currentSrc || '').split('/').pop().slice(0, 40)}`);

  // Focus that cannot be seen.
  const looks = (el) => { const s = getComputedStyle(el); return [s.outlineStyle === 'none' ? '' : s.outlineStyle + s.outlineWidth + s.outlineColor, s.boxShadow, s.borderColor, s.borderWidth, s.backgroundColor, s.color, s.textDecorationLine, s.transform].join('|'); };
  for (const el of targets.slice(0, 80)) {
    if (el.disabled || el.tabIndex < 0) continue;
    const parent = el.parentElement, before = looks(el) + looks(parent); el.focus({preventScroll: true});
    if (document.activeElement === el && before === looks(el) + looks(parent)) add('look', 'focus may be invisible', el, 'nothing changed when it got keyboard focus');
    el.blur();
  }

  if (width < 700) {
    const view = document.querySelector('meta[name=viewport]');
    if (!view) add('proven', 'not set up for phones', null, 'no viewport meta tag, so phones show it zoomed out');
    else if (/user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*1(\.0*)?\s*(,|$)/.test(view.content)) add('proven', 'zoom is blocked', null, view.content);
    if (!document.documentElement.lang) add('look', 'no page language', null, 'add lang to the html tag, so screen readers pronounce it right');
  }
  const closed = document.querySelectorAll('dialog:not([open]),[hidden],details:not([open])').length;
  if (closed) out.unchecked['closed dialogs and hidden parts'] = closed;
  quiet.remove();
  return out;
})
"""

STILL_MOVING = r"""
(() => document.getAnimations().filter((a) => {
  const t = a.effect && a.effect.target, k = a.effect && a.effect.getKeyframes ? a.effect.getKeyframes() : [];
  return a.playState === 'running' && t && t.checkVisibility() && k.length > 1 &&
    ['transform', 'translate', 'scale', 'rotate', 'left', 'top', 'right', 'bottom', 'marginLeft', 'marginTop', 'offsetDistance'].some((p) => new Set(k.map((f) => f[p])).size > 1);
}).slice(0, 5).map((a) => { const t = a.effect.target; return {
  forever: a.effect.getComputedTiming().iterations === Infinity,
  small: t.getBoundingClientRect().width < 60 && t.getBoundingClientRect().height < 60,
  where: t.tagName.toLowerCase() + (t.id ? '#' + t.id : '') + (typeof t.className === 'string' && t.className ? '.' + t.className.trim().split(/\s+/)[0] : ''), name: a.animationName || 'animation'}; }))()
"""

SETTLED = r"""
new Promise((done) => { let last = performance.now(); const start = last;
  const watch = new MutationObserver(() => { last = performance.now(); });
  watch.observe(document, {subtree: true, childList: true, characterData: true});
  const tick = () => { const now = performance.now(); if (now - last > 200 || now - start > 4000) { watch.disconnect(); document.fonts.ready.then(() => done(true)); } else setTimeout(tick, 50); }; tick(); })
"""

HAS_DARK = r"""
[...document.styleSheets].some((s) => { try { return [...s.cssRules].some((r) => /prefers-color-scheme:\s*dark/.test(r.cssText)); } catch { return false; } }) ||
/dark/.test(getComputedStyle(document.documentElement).colorScheme)
"""

MOVING = r"""
document.getAnimations().length > 0 || [...document.styleSheets].some((s) => { try { return [...s.cssRules].some((r) => r.type === 7); } catch { return true; } })
"""

NAMED = {"button", "link", "textbox", "searchbox", "combobox", "checkbox", "radio", "switch", "slider", "spinbutton",
         "listbox", "menuitem", "tab"}


_active = ContextVar("local_browser", default=None)
_blocked = ["http://*", "https://*", "ws://*", "wss://*"]


class CannotOpen(Exception):
    def __init__(self, *args):
        # Parts can catch this and carry on with another width.
        batch = _active.get()
        if batch is not None:
            batch.complete = False
        super().__init__(*args)


def _file(url):
    if url.startswith("file:"):
        parsed = urlsplit(url)
        if not parsed.netloc or parsed.netloc == "localhost":
            return os.path.abspath(os.fsdecode(unquote_to_bytes(parsed.path)))


def _static(path):
    # Inspect the original markup. A script can remove itself before load.
    if not path or not path.lower().endswith((".html", ".htm")):
        return False
    try:
        with open(path, "rb") as source:
            data = source.read(1_000_001)
    except (OSError, ValueError):
        return False
    return len(data) <= 1_000_000 and not re.search(
        rb"\0|<\s*(?:script|iframe|frame|embed|object|video|audio)\b|\bon\w+\s*=|javascript:|http-equiv|\bloading\s*=", data, re.I)


def browser():
    for path in [os.environ.get("PRODESIGN_BROWSER", ""), *BROWSERS]:
        found = path if os.path.isabs(path) and os.access(path, os.X_OK) else (path and shutil.which(path))
        if found:
            return found
    return None


class _Browser:
    """One private pipe. Command IDs and unread data belong to the process."""

    def __init__(self):
        self.files, self.complete = set(), True
        self.process = None

    def start(self):
        if self.process is not None:
            return
        path = browser()
        if not path:
            raise CannotOpen("no Chrome, Edge, Brave or Chromium was found")
        self.profile = tempfile.mkdtemp(prefix="prodesign-browser-")
        in_read, self.write_end = os.pipe()
        self.read_end, out_write = os.pipe()
        give, take = fcntl.fcntl(in_read, fcntl.F_DUPFD, 20), fcntl.fcntl(out_write, fcntl.F_DUPFD, 20)

        def connect():
            os.dup2(give, 3)
            os.dup2(take, 4)

        self.count, self.buffer, self.pages = 0, b"", {}
        try:
            self.process = subprocess.Popen(
                [path, "--headless=new", "--remote-debugging-pipe", f"--user-data-dir={self.profile}", "--no-first-run",
                 "--no-default-browser-check", "--disable-extensions", "--disable-gpu", "--hide-scrollbars", "--mute-audio",
                 "--disable-background-networking", "--use-mock-keychain", "--password-store=basic", "--allow-file-access-from-files",
                 "--no-startup-window" if _active.get() is self else "about:blank"],
                preexec_fn=connect, close_fds=False, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL, start_new_session=True)
        except BaseException:
            os.close(self.write_end)
            os.close(self.read_end)
            shutil.rmtree(self.profile, ignore_errors=True)
            raise
        finally:
            for end in (in_read, out_write, give, take):
                os.close(end)

    def close(self):
        if self.process is not None:
            self.process.kill()
            self.process.wait()
            self.process = None
            os.close(self.write_end)
            os.close(self.read_end)
            shutil.rmtree(self.profile, ignore_errors=True)


@contextmanager
def shared(existing=None):
    """Run local checks offline in fresh contexts, launching only if needed."""
    batch = existing.driver if existing else _Browser()
    token = _active.set(batch)
    try:
        yield batch
    except BaseException:
        batch.complete = False
        raise
    finally:
        _active.reset(token)
        if not existing:
            batch.close()


class Page:
    """One tab. Only plain Pages in a local batch borrow its browser."""

    def __enter__(self):
        self.batch = _active.get() if type(self) is _plain_page else None
        self.driver = self.batch or _Browser()
        self.events, self.session, self.context = [], None, None
        self.mode, self.asked, self.later, self.changes, self.home, self.dialogs = "", 0, {}, 0, "", 0
        try:
            self.driver.start()
            options = {}
            if self.batch:
                self.context = self.call("Target.createBrowserContext", proxyServer="http://127.0.0.1:9",
                                         proxyBypassList="<-loopback>")["browserContextId"]
                options["browserContextId"] = self.context
                self.call("Browser.setDownloadBehavior", behavior="deny")
            target = self.call("Target.createTarget", url="about:blank", **options)["targetId"]
            self.session = self.call("Target.attachToTarget", targetId=target, flatten=True)["sessionId"]
            if self.batch:
                self.driver.pages[self.session] = self
                self.call("Network.enable")
                self.call("Network.setBlockedURLs", urls=_blocked)
            for domain in ("Page", "Runtime", "Accessibility", "DOM"):
                self.call(domain + ".enable")
        except BaseException:
            self.driver.complete = False
            self.driver.close()
            raise
        return self

    def __exit__(self, error=None, *_):
        if error is not None:
            self.driver.complete = False
        if not self.batch or error is not None:
            self.driver.close()
            return
        try:
            self.call("Target.disposeBrowserContext", wait=2, browserContextId=self.context)
        except BaseException:
            self.driver.complete = False
            self.driver.close()
            raise
        finally:
            self.driver.pages.pop(self.session, None)

    def receive(self, deadline):
        driver = self.driver
        while b"\0" not in driver.buffer:
            ready, _, _ = select.select([driver.read_end], [], [], max(deadline - time.time(), 0))
            if not ready:
                raise CannotOpen("the browser took too long")
            chunk = os.read(driver.read_end, 1 << 20)
            if not chunk:
                raise CannotOpen("the browser closed")
            driver.buffer += chunk
        raw, driver.buffer = driver.buffer.split(b"\0", 1)
        message = json.loads(raw)
        # A standalone subclass may attach its own target after __enter__.
        owner = driver.pages.get(message.get("sessionId")) if self.batch else self
        if owner:
            owner.handle(message)
        if owner is not self and "sessionId" in message:
            return {}  # another tab's load event must never satisfy this tab's navigation
        return message

    def handle(self, message):
        if self.batch and message.get("method") == "Network.requestWillBeSent":
            path = _file(message["params"]["request"]["url"])
            if path:
                self.batch.files.add(path)  # includes requests that will fail
        elif message.get("method") == "Fetch.requestPaused":
            self.meddle(message["params"])
        elif message.get("method") == "Page.javascriptDialogOpening":
            self.dialogs += 1
            self.send("Page.handleJavaScriptDialog", accept=False)  # an open dialog would hold up everything
        elif message.get("id") in self.later:
            self.later.pop(message["id"])(message.get("result") or {})

    def send(self, method, then=None, **params):
        """Without waiting for the answer, so it can be used while something else is awaited."""
        self.driver.count += 1
        if then:
            self.later[self.driver.count] = then
        os.write(self.driver.write_end, json.dumps({"id": self.driver.count, "method": method, "params": params, "sessionId": self.session}).encode() + b"\0")

    def data(self, mode):
        """What happens to the data a page asks for: as it is, held back, failing or empty."""
        self.mode, self.asked = mode, 0
        self.call("Fetch.disable")
        self.call("Fetch.enable", patterns=[{"resourceType": kind, "requestStage": "Response" if mode == "empty" else "Request"} for kind in ("XHR", "Fetch")])

    def nothing_leaves(self, answer="never"):
        """For pressing things: whatever could change data is counted and never sent. The page is told nothing, a failure or a yes."""
        self.mode, self.changes, self.answer = "nothing leaves", 0, answer
        self.call("Fetch.disable")
        self.call("Network.enable")
        self.call("Network.setBlockedURLs", urls=["ws://*", "wss://*"])
        self.call("Fetch.enable", patterns=[{"urlPattern": "*", "requestStage": "Request"}])

    def rest(self, seconds):
        """Wait, while still answering the browser."""
        until = time.time() + seconds
        while time.time() < until:
            ready, _, _ = select.select([self.driver.read_end], [], [], max(until - time.time(), 0))
            if ready:
                self.receive(until + 5)

    def meddle(self, request):
        self.asked += 1
        name = {"requestId": request["requestId"]}
        if self.mode == "nothing leaves":
            what = request["request"]
            if what["method"] not in ("GET", "HEAD") or request.get("resourceType") == "Ping":
                self.changes += 1
                if self.answer == "failure":
                    self.send("Fetch.failRequest", errorReason="Failed", **name)
                elif self.answer == "yes":
                    self.send("Fetch.fulfillRequest", responseCode=200, responseHeaders=[{"name": "content-type", "value": "application/json"}],
                              body=base64.b64encode(b"{}").decode(), **name)
                return  # otherwise left hanging, as on a very slow line
            if request.get("resourceType") == "Document" and self.home and what["url"].split("#")[0] != self.home:
                return self.send("Fetch.failRequest", errorReason="Aborted", **name)
            return self.send("Fetch.continueRequest", **name)
        if self.mode == "held back":
            return
        if self.mode == "failing":
            self.send("Fetch.failRequest", errorReason="Failed", **name)
        elif self.mode == "empty" and request.get("responseStatusCode"):
            def answer(found):
                try:
                    text = found.get("body", "")
                    value = json.loads(base64.b64decode(text) if found.get("base64Encoded") else text)
                except ValueError:
                    return self.send("Fetch.continueRequest", **name)
                from states import hollow
                self.send("Fetch.fulfillRequest", responseCode=200, responseHeaders=[
                    {"name": "content-type", "value": "application/json"}, {"name": "access-control-allow-origin", "value": "*"}],
                    body=base64.b64encode(json.dumps(hollow(value)).encode()).decode(), **name)
            self.send("Fetch.getResponseBody", then=answer, **name)
        else:
            self.send("Fetch.continueRequest", **name)

    def call(self, method, wait=15, **params):
        self.driver.count += 1
        mine = self.driver.count  # other messages may go out while this one is awaited
        if self.batch and method == "Network.setBlockedURLs":
            params["urls"] = list(dict.fromkeys(_blocked + params.get("urls", [])))
        if self.batch and method == "Browser.setDownloadBehavior":
            params["browserContextId"] = self.context
        message = {"id": mine, "method": method, "params": params}
        if self.session and not method.startswith(("Target.", "Browser.")):
            message["sessionId"] = self.session
        os.write(self.driver.write_end, json.dumps(message).encode() + b"\0")
        deadline = time.time() + wait
        while True:
            answer = self.receive(deadline)
            if answer.get("id") == mine:
                if "error" in answer:
                    raise CannotOpen(answer["error"].get("message", method))
                return answer["result"]
            self.events.append(answer.get("method"))

    def run(self, script):
        answer = self.call("Runtime.evaluate", expression=script, awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in answer:
            raise CannotOpen(answer["exceptionDetails"].get("exception", {}).get("description", "script failed")[:200])
        return answer["result"].get("value")

    def open(self, url, width, dark=False, calm=False, height=900):
        self.call("Emulation.setDeviceMetricsOverride", width=width, height=height, deviceScaleFactor=1, mobile=False)
        self.call("Emulation.setEmulatedMedia", features=[
            {"name": "prefers-color-scheme", "value": "dark" if dark else "light"},
            {"name": "prefers-reduced-motion", "value": "reduce" if calm else "no-preference"}])
        self.events, self.home = [], url.split("#")[0]
        found = self.call("Page.navigate", url=url)
        if found.get("errorText"):
            raise CannotOpen(f"{url} did not open: {found['errorText']}")
        deadline = time.time() + 15
        while "Page.loadEventFired" not in self.events:
            self.events.append(self.receive(deadline).get("method"))
        if url == "about:blank":
            return
        if _static(_file(url)) and self.run(
                "document.documentElement.offsetHeight; document.fonts.ready.then(() => !document.getAnimations().length)"):
            return
        self.run(SETTLED)

    def grow(self, width, least=900):
        """Make the window as tall as the page, so everything can be measured in place."""
        height = min(max(int(self.run("document.body.scrollHeight" if not least else "document.documentElement.scrollHeight")), least, 1), 12000)
        self.call("Emulation.setDeviceMetricsOverride", width=width, height=height, deviceScaleFactor=1, mobile=False)

    def nameless(self):
        """Controls that have no name for a screen reader, as the browser itself works it out."""
        found = []
        for node in self.call("Accessibility.getFullAXTree")["nodes"]:
            role = node.get("role", {}).get("value", "")
            if node.get("ignored") or role not in NAMED or str(node.get("name", {}).get("value", "")).strip():
                continue
            try:
                handle = self.call("DOM.resolveNode", backendNodeId=node["backendDOMNodeId"])["object"]["objectId"]
                where = self.call("Runtime.callFunctionOn", objectId=handle, returnByValue=True, functionDeclaration=(
                    "function(){const c=typeof this.className==='string'&&this.className.trim()?'.'+this.className.trim()"
                    ".split(/\\s+/)[0]:'';return this.tagName?this.tagName.toLowerCase()+(this.id?'#'+this.id:'')+c+"
                    "(this.name?'[name='+this.name+']':''):''}"))["result"].get("value")
            except (CannotOpen, KeyError):
                continue
            found.append({"rule": f"{'field' if role in ('textbox', 'searchbox', 'combobox') else role} without a name",
                          "where": where or role, "text": "", "detail": "a screen reader cannot say what it is"})
        return found

    def picture(self, path):
        with open(path, "wb") as f:
            f.write(base64.b64decode(self.call("Page.captureScreenshot", format="png")["data"]))


_plain_page = Page  # replacing Page with a subclass must not opt it into a shared process


def measure(url, pictures="", page=None, visit=None, size=None):
    """Measure phone and desktop views, or an exact canvas, also in dark mode when available."""
    if page is None:
        with Page() as page:
            return measure(url, pictures, page, visit, size)
    result = {"proven": [], "look": [], "unchecked": {}, "views": [], "pictures": []}
    seen = set()

    def keep(kind, found, view):
        for fault in found:
            key = (fault["rule"], fault["where"], fault["text"])
            if (kind, key) not in seen:
                seen.add((kind, key))
                result[kind].append({**fault, "view": view})

    dark, moving_parts = False, True
    views = ((size[0], False), (size[0], True)) if size else ((NARROW, False), (WIDE, False), (NARROW, True))
    height = {"height": size[1]} if size else {}
    for width, is_dark in views:
        if is_dark and not dark:
            continue
        view = (f"{width}x{size[1]}px" if size else f"{width}px") + (" dark" if is_dark else "")
        page.open(url, width, dark=is_dark, **height)
        if visit:
            visit(width, is_dark, "opened")
        if not size:
            page.grow(width)
        found = page.run(f"({MEASURE.strip()})({width})")
        keep("proven", found["proven"], view)
        keep("look", found["look"], view)
        for why, count in found["unchecked"].items():
            result["unchecked"][why] = max(count, result["unchecked"].get(why, 0))
        if not is_dark:
            keep("proven", page.nameless(), view)
        result["views"].append(view)
        if (size or width == NARROW) and not is_dark:
            dark, moving_parts = bool(page.run(HAS_DARK)), page.run(MOVING)
        if visit:
            visit(width, is_dark, "measured")
        if pictures:
            os.makedirs(pictures, exist_ok=True)
            path = os.path.join(pictures, view.replace(" ", "-") + ".png")
            page.picture(path)
            result["pictures"].append(path)
    if moving_parts:
        page.open(url, size[0] if size else WIDE, calm=True, **height)
    for moving in page.run(STILL_MOVING) if moving_parts else []:
        fault = {"rule": "ignores reduced motion", "where": moving["where"], "text": "",
                 "detail": f"\"{moving['name']}\" keeps moving for people who asked for less motion"}
        keep("proven" if moving["forever"] and not moving["small"] else "look", [fault], "reduced motion")
    return result
