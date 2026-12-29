"""Press everything once and follow every link, to find what does nothing or leads nowhere."""
import re
import time

import faults
import feel
import parts

MOST, SECONDS = 14, 9

PRESSABLE = r"""
(() => { const names = {}, out = []; window.__controls = [];
  const on = (e) => e.matches('[aria-selected=true],[aria-pressed=true],[aria-checked=true],[aria-current]:not([aria-current=false])') || /(^|[\s_-])(active|selected|current|on)($|[\s_-])/i.test(e.getAttribute('class') || '') || e.matches('[data-state=active],[data-state=on]');
  for (const e of document.querySelectorAll('button,[role=button],[role=tab],[role=switch],[onclick],input[type=button],a[href^="#"],a:not([href])')) {
    const r = e.getBoundingClientRect(), s = getComputedStyle(e), href = e.tagName === 'A' ? e.getAttribute('href') : null;
    if (r.width < 8 || r.height < 8 || e.disabled || e.getAttribute('aria-disabled') === 'true' || !e.checkVisibility() || s.pointerEvents === 'none' || on(e)) continue;
    if ((e.type === 'submit' || e.type === 'reset') && e.closest('form') || e.matches('[popovertarget],[commandfor]') || e.closest('summary')) continue;
    if (href === '#top' || href && href.startsWith('#') && href.length > 1 && !href.startsWith('#/') && (document.getElementById(decodeURIComponent(href.slice(1))) || document.getElementsByName(href.slice(1)).length)) continue;
    if (e.tagName === 'A' && href === null && !e.hasAttribute('onclick') && s.cursor !== 'pointer' && !e.hasAttribute('role')) continue;
    const name = (e.innerText || e.value || e.getAttribute('aria-label') || e.title || e.tagName).replace(/\s+/g, ' ').trim().slice(0, 40);
    if (names[name]) continue; names[name] = 1; window.__controls.push(e); out.push({name, link: href});
  } return out; })()
"""
LISTEN = r"""
(() => { const w = window.__signs = {seen: 0, copied: 0, broke: ''}, saw = () => { w.seen++; };
  w.fields = [...document.querySelectorAll('input,textarea,select')].map((e) => e.value + e.checked).join('|');
  if (window.__heard) return; window.__heard = true; const now = () => window.__signs;
  new MutationObserver(() => { now().seen++; }).observe(document, {subtree: true, childList: true, attributes: true, characterData: true});
  for (const name of ['scroll', 'toggle', 'beforetoggle', 'play', 'fullscreenchange', 'input', 'change', 'submit']) addEventListener(name, () => { now().seen++; }, true);
  addEventListener('error', (e) => { if (e.message) now().broke = String(e.message).slice(0, 90); }); addEventListener('unhandledrejection', (e) => { now().broke = String(e.reason && e.reason.message || e.reason).slice(0, 90); });
  for (const [o, k] of [[window, 'open'], [window, 'print'], [navigator, 'share'], [navigator, 'vibrate']]) try { Object.defineProperty(o, k, {configurable: true, value: () => { now().seen++; return k === 'share' ? Promise.resolve() : null; }}); } catch {}
  for (const k of ['pushState', 'replaceState', 'back', 'go']) { const was = history[k].bind(history); history[k] = (...a) => { now().seen++; if (k.endsWith('State')) was(...a); }; }
  const board = {writeText: () => { now().copied++; return Promise.resolve(); }, write: () => { now().copied++; return Promise.resolve(); }}; try { Object.defineProperty(navigator, 'clipboard', {configurable: true, value: board}); } catch {}
  try { const run = document.execCommand.bind(document); document.execCommand = (c, ...a) => { if (c === 'copy') now().copied++; return run(c, ...a); }; } catch {} })()
"""
SIGNS = r"""
(() => { const w = window.__signs; if (!w) return {seen: 1, copied: 0, broke: ''}; if ([...document.querySelectorAll('input,textarea,select')].map((e) => e.value + e.checked).join('|') !== w.fields) w.seen++;
  return {seen: w.seen, copied: w.copied, broke: w.broke}; })()
"""
LINKS = r"""
(async (site) => { const out = [], tried = {}; for (const a of document.querySelectorAll('a[href]')) { const raw = a.getAttribute('href');
    if (!raw || raw.startsWith('#') || /[{}$]|%7B/i.test(raw) || !site && raw.startsWith('/') || a.hasAttribute('download') || !a.checkVisibility()) continue; let u; try { u = new URL(a.href); } catch { continue; }
    const to = u.origin + u.pathname + u.search; if (u.origin !== location.origin || !u.protocol.startsWith('http') || tried[to] || u.pathname === location.pathname || Object.keys(tried).length >= 12) continue; tried[to] = 1;
    try { const r = await fetch(to, {signal: AbortSignal.timeout(2500)}); if ((r.status === 404 || r.status === 410) && (/\.\w+$/.test(u.pathname) || !(await fetch(to.replace(/\/$/, '') + '.html', {signal: AbortSignal.timeout(2500)})).ok)) out.push([(a.innerText || a.getAttribute('aria-label') || raw).replace(/\s+/g, ' ').trim().slice(0, 40), raw.slice(0, 60)]); } catch {} }
  return out; })(%s)
"""


def walk(address, page, site=True):
    """Returns (proven, look, how many were pressed). A single file, not `site`, cannot know its site's addresses. Only for pages on this computer, and nothing that changes data is sent."""
    feel.only_here(address)
    proven, unsure, until = [], [], time.time() + SECONDS
    page.nothing_leaves()
    page.open(address, 390)
    for name, to in page.run(LINKS.replace("%s", "true" if site else "false")):
        proven.append(("a link leads nowhere", f"\"{name}\"", f"there is no page at {to}. Make it, or take the link out"))
    controls, dead, pressed, fresh = page.run(PRESSABLE), [], 0, True
    for i, control in enumerate(controls[:MOST]):
        if time.time() > until:
            break
        if not fresh:
            page.open(address, 390)
            if [c["name"] for c in page.run(PRESSABLE)][:MOST] != [c["name"] for c in controls][:MOST]:
                break  # it opens differently each time, so numbers mean nothing
            fresh = True
        spot = page.run(feel.SPOT % i)
        if not spot:
            continue
        page.rest(0.05)  # scrolling to it is not an answer
        page.run(LISTEN)
        page.asked = page.dialogs = 0
        feel.press(page, spot)
        feel.release(page, spot["x"], spot["y"])
        page.rest(0.12)
        signs = page.run(SIGNS)
        if not signs["seen"] and not page.asked and not page.dialogs and not signs["broke"]:
            page.rest(0.7)  # slow ones get a second chance
            signs = page.run(SIGNS)
        pressed += 1
        if signs["broke"]:
            proven.append(("breaks when pressed", f"\"{control['name']}\"", f"it stops with an error: {signs['broke']}"))
        elif signs["copied"] and not signs["seen"]:
            unsure.append(("copies without a word", f"\"{control['name']}\"", "it copies something and shows nothing, so nobody knows it worked"))
        elif not signs["seen"] and not page.asked and not page.dialogs:
            dead.append(control["name"])
            continue
        fresh = False
    if dead:
        found = ("does nothing when pressed", ", ".join(f"\"{d}\"" for d in dead[:6]), "make it work, take it out, or show plainly that it is not ready")
        # A page that draws itself can answer in ways that leave no trace.
        (unsure if page.run("!!document.querySelector('canvas,video,audio,iframe')") else proven).append(found)
    return proven, unsure, pressed


def nothing_in(path, text):
    """In code: taps that lead to nothing at all. Yields where."""
    if path.endswith((".tsx", ".jsx", ".vue", ".svelte")):
        pattern = r"\bon(?:Press|Click|LongPress|SubmitEditing)=\{\s*(?:async\s*)?\(\w*\)\s*=>\s*(?:\{\s*(?:console\.\w+\([^)\n]*\);?\s*)?\}|undefined|null|console\.\w+\([^)\n]*\))\s*\}"
    elif path.endswith(".dart"):
        pattern = r"\bon(?:Tap|Pressed|LongPress):\s*\(\)\s*(?:async\s*)?(?:\{\s*(?:(?:debugP|p)rint\([^)\n]*\);\s*)?\}|=>\s*(?:null|(?:debugP|p)rint\([^)\n]*\)))"
    elif path.endswith(".swift"):
        text = re.sub(r"#Preview\b.*", " ", text, flags=re.S)
        pattern = r"\bButton\((?:\"[^\"\n]*\"(?:,\s*(?:systemImage|role):[^,)\n]*)*)\)\s*\{\s*(?:print\([^)\n]*\)\s*)?\}|\bButton\(action:\s*\{\s*(?:print\([^)\n]*\)\s*)?\}\s*[,)]|\.onTapGesture\s*\{\s*\}"
    elif path.endswith(".kt"):
        text = re.sub(r"@Preview\b.*", " ", text, flags=re.S)
        pattern = r"\bonClick\s*=\s*\{\s*(?:println\([^)\n]*\)\s*)?\}|\.clickable\s*\{\s*\}"
    else:
        return
    for match in re.finditer(pattern, text):
        before = text[max(match.start() - 300, 0):match.start()]
        if path.endswith(".swift") and ("role: .cancel" in match.group() or re.search(r"\.(?:alert|confirmationDialog)\(", text[max(match.start() - 1200, 0):match.start()])):
            continue  # every button of an alert closes it
        # An empty tap around a dialog's content is there on purpose: it keeps the dialog open.
        holder = re.findall(r"<(\w[\w.]*)\b|(\b[A-Z]\w*)\(", before)
        if holder and (holder[-1][0] in ("Pressable", "TouchableWithoutFeedback", "View", "div") or holder[-1][1] in ("GestureDetector", "AbsorbPointer")):
            inside = text[match.end():match.end() + 700]
            if path.endswith(".dart") or re.search(r"<(?:Pressable|Touchable\w+|Backdrop|Modal|View|div)\b[^<]*$", before.rsplit("<", 1)[0]) or re.search(
                    r"<(?:TextInput|ScrollView|Pressable|Button|button|input|form)\b", inside.split("</" + holder[-1][0])[0]):
                continue
        yield match.start()


def new_dead_taps(path, old, new):
    if parts.SKIP_FILES.search(path):
        return []
    before, text = sum(1 for _ in nothing_in(path, faults.quiet(old))), faults.quiet(new)
    now = [{"kind": "look", "rule": "does nothing when pressed", "where": f"{path}:{text.count(chr(10), 0, at) + 1}", "text": "",
            "detail": " ".join(new[at:at + 60].split())} for at in nothing_in(path, text)]
    return now[before:]
