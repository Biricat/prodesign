"""Measure HTML text in Chromium. Only reproducible damage reaches finish()."""
import json
import math
import shutil
from pathlib import Path
import tempfile
import time

import render

SETTING = "type"
WIDTHS = (320, 390, 1280)
SCRIPTS = Path(__file__).resolve().parents[1] / "reference" / "scripts.json"


def offline(page):
    page.call("Network.enable")
    page.call("Network.setBlockedURLs", urls=["http://*", "https://*", "ws://*", "wss://*"])


# Keep DOM nodes and ranges here in the tab, never serialize them as part of the report.
LINES = r"""
(() => {
  const ctx = document.createElement('canvas').getContext('2d');
  const language = el => el.closest('[lang]')?.lang?.toLowerCase() || '';
  const title = 'h1,h2,h3,h4,h5,h6,button,[role=heading],[role=button]';
  const where = el => el.localName + (el.id ? '#' + el.id : el.classList.length ? '.' + el.classList[0] : '');
  const segments = new Map();
  function* signs(text, lang) {
    if (!segments.has(lang)) {
      let locale;
      try { locale = Intl.getCanonicalLocales(lang)[0] } catch {}
      segments.set(lang, new Intl.Segmenter(locale, {granularity:'grapheme'}));
    }
    // Some segmenters still split a consonant cluster at its virama.
    let pending;
    for (const s of segments.get(lang).segment(text)) {
      if (pending && /[்್੍]$/u.test(pending.segment) && /^\p{L}/u.test(s.segment)) pending.segment += s.segment;
      else { if (pending) yield pending; pending = s }
    }
    if (pending) yield pending;
  }
  function font(s) {
    return [s.fontStyle,s.fontWeight,s.fontSize,s.fontFamily].join(' ');
  }
  function ink(text, s, top) {
    ctx.font = font(s);
    ctx.direction = s.direction;
    const m = ctx.measureText(text), baseline = top + m.fontBoundingBoxAscent;
    return {top: baseline - m.actualBoundingBoxAscent, bottom: baseline + m.actualBoundingBoxDescent,
            baseline, width:m.width};
  }
  const single = el => el && el.childElementCount === 0 && el.textContent.length < 20 &&
    [...signs(el.textContent.trim(),language(el))].length === 1;
  function block(el) {
    while (el.parentElement && !el.matches(title)) {
      const d = getComputedStyle(el).display;
      if (!['inline','contents','ruby','ruby-base'].includes(d) && !(d.startsWith('inline-') && single(el))) break;
      if (getComputedStyle(el).writingMode !== getComputedStyle(el.parentElement).writingMode) break;
      el = el.parentElement;
    }
    return el;
  }
  function collect(includeVertical=true) {
    const groups = [], walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    while (walk.nextNode()) {
      const n = walk.currentNode, el = n.parentElement;
      if (!el || el.closest('script,style,noscript,svg,option,rt,sup,sub,textarea,template') ||
          !el.checkVisibility({visibilityProperty:true,opacityProperty:true})) continue;
      const root = block(el);
      const mode = getComputedStyle(root).writingMode;
      if (mode !== 'horizontal-tb' && !(includeVertical && mode.startsWith('vertical-'))) continue;
      if (groups.at(-1)?.root !== root) groups.push({root,nodes:[]});
      groups.at(-1).nodes.push(n);
    }
    return groups.filter(g => g.nodes.some(n => n.data.trim()));
  }
  function lines(nodes) {
    const out = [];
    const vertical = getComputedStyle(nodes[0].parentElement).writingMode.startsWith('vertical-');
    let line, spaced = false;
    for (const n of nodes) {
      const el = n.parentElement, s = getComputedStyle(el), lang = language(el);
      // Combined digits share one square, even if their individual ranges lie side by side.
      let combined;
      if (vertical && s.textCombineUpright==='all') {
        const range = document.createRange();
        range.selectNodeContents(n);
        combined = range.getBoundingClientRect();
      }
      for (const {segment,index} of signs(n.data,lang)) {
        const range = document.createRange();
        range.setStart(n,index); range.setEnd(n,index+segment.length);
        const r = combined || [...range.getClientRects()].filter(b => b.width > 0 && b.height > 0).at(-1);
        const blank = !segment.trim();
        if (!r || !r.width || !r.height) { if (blank) spaced = true; continue }
        const half = (vertical ? r.width : r.height)/2;
        const middle = (vertical ? r.left : r.top) + half;
        if (!line || Math.abs(middle-line.middle) > half ||
            (line.chars.at(-1)?.el === el && Math.abs(middle-line.middle) > 2) ||
            (index===0 && n.previousSibling?.nodeName==='BR')) {
          line = {middle, chars:[], left:r.left,right:r.right,top:r.top};
          out.push(line);
        }
        line.left = Math.min(line.left,r.left); line.right = Math.max(line.right,r.right);
        line.chars.push({text:blank ? ' ' : segment,range,el,s,lang,r,spaced});
        spaced = blank;
      }
    }
    return out.filter(l => l.chars.some(c => c.text.trim())).map(l => {
      const cs = l.chars;
      while (!cs.at(-1).text.trim()) cs.pop();
      while (!cs[0].text.trim()) cs.shift();
      l.first = cs[0]; l.last = cs.at(-1);
      l.text = cs.map(c=>c.text).join('');
      l.count = cs.length; l.width = l.right-l.left;
      // Measure runs intact for shaping. Range tops can differ even on one baseline.
      const runs = [];
      for (const c of cs) {
        const prev = runs.at(-1);
        if (prev && prev.el === c.el && (vertical || prev.r.top === c.r.top)) prev.text += c.text;
        else runs.push({...c});
      }
      l.runs = runs.filter(c => c.text.trim());
      // Canvas ascent and descent only describe horizontal ink.
      if (vertical) {
        l.extent = Math.max(...cs.map(c=>c.r.bottom))-Math.min(...cs.map(c=>c.r.top));
        return l;
      }
      const marks = l.runs.map(c=>ink(c.text,c.s,c.r.top));
      l.inkTop = Math.min(...marks.map(m=>m.top));
      l.inkBottom = Math.max(...marks.map(m=>m.bottom));
      l.baseline = marks[0].baseline;
      return l;
    });
  }
  return window.__lettering = {collect,lines,ink,font,language,title,where,single};
})(),true
"""

# H2 gives candidates only. With CSS highlights, change one line from black to
# white, then the other, at the exact painted coordinates. For a clip, do that
# again with overflow released, rejecting any reflow. No screenshot goes to disk.
PIXELS = r"""
(() => {
  const t = window.__lettering;
  t.candidates = [];
  function offer(a,b,cut,edge) {
    const left = Math.max(0,Math.floor(Math.max(a.left,b.left)+scrollX-2));
    const right = Math.min(innerWidth,Math.ceil(Math.min(a.right,b.right)+scrollX+2));
    const top = Math.max(0,Math.floor((cut ? Math.min(a.inkTop,edge) : b.inkTop)+scrollY-2));
    const bottom = Math.ceil((cut ? Math.max(a.inkBottom,edge) : a.inkBottom)+scrollY+2);
    if (right<=left || bottom<=top || bottom-top>500 || !CSS.highlights) return;
    const ranges = l => l.chars.map(c=>c.range);
    const first = ranges(a), second = cut ? [] : ranges(b);
    const style = document.createElement('style');
    const old = cut?.getAttribute('style');
    const boxes = () => first.concat(second).map(r=>r.getBoundingClientRect().toJSON());
    const original = JSON.stringify(boxes());
    const candidate = {
      paint(i) {
        if (i===0) {
          document.head.append(style);
          CSS.highlights.set('pd-first',new Highlight(...first));
          CSS.highlights.set('pd-second',new Highlight(...second));
        }
        if (i===2 && cut) cut.style.setProperty('overflow','visible','important');
        const fg = i%2 ? 'white':'black';
        style.textContent = '::highlight(pd-first){color:'+(cut || i<2 ? fg:'transparent')+
          '!important}::highlight(pd-second){color:'+(i>=2 ? fg:'transparent')+'!important}';
        return original === JSON.stringify(boxes());
      },
      restore() {
        style.remove();
        CSS.highlights.delete('pd-first'); CSS.highlights.delete('pd-second');
        if (cut) old===null ? cut.removeAttribute('style') : cut.setAttribute('style',old);
      }
    };
    const id = t.candidates.push(candidate)-1;
    return {id,clip:{x:left,y:top,width:right-left,height:bottom-top,scale:1},
            edge:edge+scrollY-top, side:!cut ? 'touch' : edge<a.middle ? 'top':'bottom'};
  }
  t.overlap = (a,b) => b.inkTop<=a.inkBottom && a.middle<b.middle && offer(a,b);
  t.clip = (a,el) => {
    const s = getComputedStyle(el);
    if (!['hidden','clip'].includes(s.overflowY) || s.transform !== 'none' ||
        parseFloat(s.overflowClipMargin)>0 || el.scrollTop) return;
    const top = el.getBoundingClientRect().top+el.clientTop, bottom = top+el.clientHeight;
    if (a.middle<=top || a.middle>=bottom || el.clientHeight<=2) return;
    if (a.inkTop<top-1) return offer(a,a,el,top);
    if (a.inkBottom>bottom+1) return offer(a,a,el,bottom);
  };
})()
"""
COMPARE = r"""
async ({side,edge,clip:{width:w,height:h}},shots) => {
  const canvas = document.createElement('canvas');
  canvas.width=w; canvas.height=h;
  const ctx=canvas.getContext('2d',{willReadFrequently:true});
  const [a,b,c,d]=await Promise.all(shots.map(async s=>{
    const img=new Image(); img.src='data:image/png;base64,'+s;
    await img.decode(); ctx.drawImage(img,0,0);
    return ctx.getImageData(0,0,w,h).data;
  }));
  const mark=(p,q,i)=>q[i]-p[i]>50 && q[i+1]-p[i+1]>50 && q[i+2]-p[i+2]>50;
  let count=0;
  for (let y=0;y<h;y++) for (let x=0;x<w;x++) {
    const i=4*(y*w+x);
    if (!mark(c,d,i)) continue;
    if (side==='touch' ? mark(a,b,i) :
        !mark(a,b,i) && (side==='top' ? y+.5<edge-1 : y+.5>edge+1)) count++;
  }
  return count;
}
"""


def pixels(page, candidate):
    handle = f"window.__lettering.candidates[{candidate['id']}]"
    shots = []
    try:
        for frame in range(4):
            if not page.run(f"{handle}.paint({frame})"):
                return 0
            shots.append(page.call("Page.captureScreenshot", format="png", captureBeyondViewport=True,
                                   clip=candidate["clip"])["data"])
        return page.run(f"({COMPARE})({json.dumps(candidate)},{json.dumps(shots)})")
    finally:
        page.run(f"{handle}.restore()")


CHECK = r"""
(table, detail) => {
  const t=window.__lettering, {collect,lines,ink,language,where,title,single}=t;
  const groups=collect(detail), rows=[], faults=[], clues=[], scripts=new Map();
  const risk=/[\p{sc=Han}\p{sc=Hiragana}\p{sc=Katakana}\p{sc=Hangul}\p{sc=Devanagari}]/u;
  const hangul=/\p{sc=Hangul}/u, kana=/[\p{sc=Hiragana}\p{sc=Katakana}]/u;
  const arabic=/\p{sc=Arabic}/u;
  const note=(el,message)=>clues.push(where(el)+' '+message);
  t.parents=[]; t.examples=new Map();
  function script(lang,text='') {
    const base=lang.split('-')[0];
    const add=name=>scripts.set(name,lang);
    for (const [name,x] of Object.entries(table.samples))
      if (x.lang.split(' ').includes(base)) add(name);
    if (/\p{sc=Latin}/u.test(text) && base!=='vi') add('Latin');
    if (/[Ạ-ỹ]/u.test(text)) add('Vietnamese');
    if (arabic.test(text) && base!=='fa') add('Arabic');
    if (hangul.test(text)) add('Hangul');
    if (kana.test(text)) add('Japanese');
    if (/\p{sc=Han}/u.test(text) && !kana.test(text) && !hangul.test(text) && !['ko','ja'].includes(base)) add('Chinese');
    for (const name of ['Devanagari','Bengali','Tamil','Kannada','Gurmukhi'])
      if (new RegExp('\\p{sc='+name+'}','u').test(text)) add(name);
    // For writing systems without a curated sample, show actual words from the page.
    for (const word of text.match(/[\p{L}\p{M}]+/gu)||[]) {
      const m=word.match(/[\p{sc=Thai}\p{sc=Greek}\p{sc=Cyrillic}\p{sc=Hebrew}]/u);
      if (!m) continue;
      const name=['Thai','Greek','Cyrillic','Hebrew'].find(n=>new RegExp('\\p{sc='+n+'}','u').test(m[0]));
      if (!scripts.has(name) || word.length>scripts.get(name).length) scripts.set(name,word);
    }
  }
  if (detail) for (const el of document.querySelectorAll('[lang],link[hreflang]')) script(el.lang?.toLowerCase() || el.hreflang?.toLowerCase() || '');
  function broken(ls) {
    for (let i=1;i<ls.length;i++) {
      const a=ls[i-1].last,b=ls[i].first;
      if (b.el===a.el && b.range.startContainer.previousSibling?.nodeName==='BR' && !b.range.startOffset) continue;
      if (table.lineStart.includes(b.text) || (/[％%]/.test(b.text)&&/\p{N}/u.test(a.text)))
        return 'line starts with '+b.text;
      if (table.lineEnd.includes(a.text) || (/[¥￥$€£₹+−]/.test(a.text)&&/\p{N}/u.test(b.text)))
        return 'line ends with '+a.text;
    }
  }
  function wrapping(g,ls) {
    const el=g.root, now=broken(ls);
    if (now) return now;
    if (!el.matches(title) || !['block','inline-block','flow-root'].includes(getComputedStyle(el).display)) return;
    const old=el.getAttribute('style');
    try {
      for (let width=80;width<=420;width+=7) {
        el.style.setProperty('width',width+'px','important');
        const why=broken(lines(g.nodes));
        if (why && Math.abs(el.getBoundingClientRect().width-width)<1) return why+' at '+width+'px box width';
      }
    } finally {old===null ? el.removeAttribute('style') : el.setAttribute('style',old)}
  }
  function joins(ls) {
    for (const l of ls) {
      const word=[];
      function check() {
        if (word.length<2 || !word.every(c=>t.font(c.s)===t.font(word[0].s))) return;
        // Require a real joining pair. Ignore isolated initials, non-joiners,
        // punctuation, explicit word spaces, and differently styled runs.
        const text=word.map(c=>c.text).join('');
        const joins=/[بتثجحخسشصضطظعغفقكلمنهيپچکگی][آ-غف-يپچکگی]/u;
        if (!word.slice(1).some((c,i)=>{
          const prev=word[i];
          return prev.el!==c.el && [prev,c].some(x=>x.s.display.startsWith('inline-')) &&
            joins.test((prev.text+c.text).replace(/\p{M}/gu,''));
        })) return;
        const widths=Math.max(...word.map(c=>c.r.right))-Math.min(...word.map(c=>c.r.left));
        const normal=ink(text,word[0].s,0).width;
        if (normal>0 && Math.abs(widths/normal-1)>.05)
          return 'Arabic joins split in '+text.slice(0,30)+' ('+Math.round(widths)+'px split, '+Math.round(normal)+'px joined)';
      }
      for (const c of l.chars.concat([null])) {
        if (!c || !arabic.test(c.text) || !/\p{L}/u.test(c.text) || c.spaced || /\u200c/.test(c.text)) {
          const why=check(); if (why) return why;
          word.length=0;
        }
        if (c && arabic.test(c.text) && /\p{L}/u.test(c.text) && !/\u200c/.test(c.text)) word.push(c);
      }
    }
  }
  // fonts.check alone also succeeds when no face was declared at all
  // (for example a blocked stylesheet). Probe local availability by seeing
  // whether changing the last-resort family still changes the metrics.
  const probe=document.createElement('canvas').getContext('2d'), availability=new Map();
  function missingFamily(style) {
    const first=style.fontFamily.split(',')[0].trim();
    if (/^(system-ui|sans-serif|serif|monospace|cursive|fantasy|math|emoji|ui-[a-z-]+|-apple-system|BlinkMacSystemFont)$/i.test(first)) return '';
    const name=first.replace(/^["']|["']$/g,'');
    const spec=style.fontStyle+' '+style.fontWeight+' 32px '+first;
    if (!availability.has(spec)) {
      const declared=[...document.fonts].filter(f=>f.family.replace(/^["']|["']$/g,'').toLowerCase()===name.toLowerCase());
      let available=false;
      try {
        if(declared.length) {
          available=declared.some(f=>f.status==='loaded') && document.fonts.check(spec);
        } else {
          const widths=['monospace','serif','sans-serif'].map(fallback=>{
            probe.font=spec+', '+fallback;
            return probe.measureText('WWWiii 02846 Ångström').width;
          });
          available=new Set(widths).size===1;
        }
      } catch {}
      availability.set(spec, available ? '' : name);
    }
    return availability.get(spec);
  }
  function facts(el,ls,text) {
    const s=getComputedStyle(el), lang=language(el), name=where(el);
    const ids=[];
    for (const l of ls) for (const c of l.runs) {
      script(c.lang,c.text);
      let id=t.parents.indexOf(c.el);
      if (id<0) id=t.parents.push(c.el)-1;
      if (!ids.includes(id)) ids.push(id);
    }
    const size=parseFloat(ls[0].first.s.fontSize);
    const counts=ls.map(l=>l.count);
    if (s.writingMode.startsWith('vertical-')) {
      const mode=s.writingMode;
      if (!t.examples.has(mode)) t.examples.set(mode,el);
      rows.push({name,ids,size,mode,counts,extents:ls.map(l=>l.extent),
        pitch:ls.slice(1).map((l,i)=>Math.abs(l.middle-ls[i].middle))});
      for (const l of ls) for (const c of l.runs) {
        if (/^ja\b/.test(c.lang) && c.s.textCombineUpright==='all' && /[0-9０-９]{3,}/.test(c.text))
          note(el,'check three or more digits combined in one square');
      }
      return;
    }
    const role=el.matches(title) ? el.matches('button,[role=button]') ? 'Button':'Heading' :
      ['hidden','clip'].includes(s.overflowY) ? 'Clipped box':'Text';
    if (!t.examples.has(role)) t.examples.set(role,el);
    const r=el.getBoundingClientRect();
    const gaps=ls.slice(1).map((l,i)=>l.inkTop-ls[i].inkBottom);
    rows.push({name,ids,size,counts,gaps,above:ls[0].inkTop-r.top-el.clientTop,
      below:r.top+el.clientTop+el.clientHeight-ls.at(-1).inkBottom});
    if (arabic.test(text)) {
      for (const l of ls) for (const c of l.runs) if (arabic.test(c.text) &&
        (/^rgba\(/.test(c.s.color) || (parseFloat(c.s.webkitTextStrokeWidth)>0 && !c.s.paintOrder.startsWith('stroke fill')))) {
          note(el,'Arabic fill or stroke may show seams'); break;
        }
    }
    const a=/[٠-٩]/.test(text),p=/[۰-۹]/.test(text);
    if (a&&p || a&&/^fa\b/.test(lang) || p&&/^ar\b/.test(lang)) note(el,'check Arabic and Persian digits for '+(lang||'this language'));
    if (/\p{sc=Han}/u.test(text) && !kana.test(text) && !hangul.test(text) &&
        !/^(ja|ko)\b|^zh-.*\b(cn|hk|tw|sg|mo)\b/.test(lang)) note(el,'Han characters with no Chinese region ('+(lang||'no lang')+')');
    if (/[्্್੍]$|^\p{M}/u.test(text) && /[\p{sc=Devanagari}\p{sc=Bengali}\p{sc=Kannada}\p{sc=Gurmukhi}]/u.test(text))
      note(el,'check an isolated mark or unfinished syllable');
    if (el.matches(title) && ls.slice(1).some((l,i)=>!l.first.spaced && hangul.test(l.first.text) && hangul.test(ls[i].last.text)))
      note(el,'line splits a Korean word');
    if (!el.matches('p') || el.closest('table,code,pre')) return;
    if (ls.length>=4 && (text.match(/\p{sc=Latin}/gu)||[]).length>text.length/2) {
      const n=counts.slice(0,-1).sort((a,b)=>a-b), m=n.length>>1;
      note(el,'median '+(n[m]+n[(n.length-1)>>1])/2+' signs, final line excluded');
    }
    if (ls.length>=3 && (text.match(/[\p{sc=Han}\p{sc=Hiragana}\p{sc=Katakana}]/gu)||[]).length>text.length/2) {
      const limits=table.samples[kana.test(text)||lang.startsWith('ja')?'Japanese':'Chinese'];
      const full=Math.max(...counts), distance=(ls[1].baseline-ls[0].baseline)/size;
      if (full<limits.min || full>limits.max || distance<limits.height[0] || distance>limits.height[1])
        note(el,full+' signs on longest line, '+distance.toFixed(2)+'em between baselines (book conventions vary)');
    }
  }
  for (const g of groups) {
    const el=g.root, s=getComputedStyle(el), r=el.getBoundingClientRect();
    if (r.width<2 || r.height<2 || r.right<=0 || r.left>=innerWidth || r.bottom<=0) continue;
    const ls=lines(g.nodes);
    if (!ls.length) continue;
    const text=ls.map(l=>l.text).join('');
    const label=g.nodes.map(n=>n.data).join('').replace(/\s+/g,' ').trim().slice(0,40);
    const add=(key,why,candidate)=>{ if (why) faults.push({key,where:where(el),text:label,why,candidate}) };
    const missing=[...new Set(ls.flatMap(l=>l.runs.map(c=>missingFamily(c.s))).filter(Boolean))];
    if (detail) {
      facts(el,ls,text);
      rows.at(-1).missing=missing;
      if (s.writingMode.startsWith('vertical-')) continue;
    }
    if (risk.test(text) && (s.lineBreak==='anywhere' || g.nodes.some(n=>{
      const e=n.parentElement, st=getComputedStyle(e);
      return st.lineBreak==='anywhere' || (e!==el && st.display.startsWith('inline-') && single(e));
    }))) add('T3',wrapping(g,ls));
    if (arabic.test(text)) add('T5',joins(ls));
    if (missing.length) continue;
    for (let i=0;i<ls.length;i++) {
      const l=ls[i];
      if (i>0) {
        const pair=t.overlap(ls[i-1],l);
        if (pair) add('T1','ink touches across lines '+i+' and '+(i+1),pair);
      }
      for (let box=el;box && box!==document.body;box=box.parentElement) {
        const cut=t.clip(l,box);
        if (cut) {add('T1',where(box)+' clips the '+cut.side+' of line '+(i+1),cut);break}
      }
    }
  }
  return {rows,faults,clues,scripts:[...scripts],groups:groups.length};
}
"""


def fonts(page, expression):
    """Use Chromium's actual glyph runs, including fallback families."""
    obj = page.call("Runtime.evaluate", expression=expression)["result"].get("objectId")
    if not obj:
        return []
    try:
        node = page.call("DOM.requestNode", objectId=obj)["nodeId"]
        return page.call("CSS.getPlatformFontsForNode", nodeId=node)["fonts"] if node else []
    finally:
        page.call("Runtime.releaseObject", objectId=obj)


def measure(page, detail=False, deadline=math.inf):
    table = SCRIPTS.read_text()
    page.run(LINES)
    page.run(PIXELS)
    result = page.run(f"({CHECK})({table},{json.dumps(detail)})")
    result["unchecked"] = 0
    proven = []
    for fault in result["faults"]:
        if "candidate" in fault:
            if time.monotonic() >= deadline:
                result["unchecked"] += 1
                continue
            n = pixels(page, fault.pop("candidate"))
            if n < 2:
                continue
            fault["pixels"] = n
        proven.append(fault)
    result["faults"] = proven
    if detail:
        page.call("CSS.enable")
        page.call("DOM.getDocument", depth=0)
        seen = {}
        for row in result["rows"]:
            families = []
            for index in row.pop("ids"):
                if index not in seen:
                    seen[index] = fonts(page, f"__lettering.parents[{index}]")
                families += [f["familyName"] for f in seen[index]]
            row["families"] = list(dict.fromkeys(families))
    return result


def finish(work):
    """Compare with the old page only if there is something to report."""
    if not work.pages or not work.changed or not render.browser():
        return []
    root = Path(work.root).resolve()
    changed = {f: text for f, text in work.changed.items()
               if f and not Path(f).is_absolute() and ".." not in Path(f).parts}
    styles = any(f.endswith(".css") for f in changed)
    files = [f for f in work.pages if (f in changed or styles) and root in (root / f).resolve().parents]
    if not files:
        return []

    def key(f):
        return f["key"], f["where"], f["text"]

    found, mirror = {}, None
    deadline = time.monotonic() + 9
    try:
        with render.Page() as page:
            offline(page)
            for file in files:
                for width in WIDTHS:
                    if time.monotonic() + 1 >= deadline:
                        return list(found.items())
                    try:
                        page.open((root / file).as_uri(), width, calm=True)
                        faults = measure(page, deadline=deadline)["faults"]
                        if not faults:
                            continue
                        if file not in changed or changed[file] is not None:
                            if mirror is None:
                                from faults_check import as_it_was
                                mirror = Path(as_it_was(str(root), changed))
                            page.open((mirror / file).as_uri(), width, calm=True)
                            old = measure(page, deadline=deadline)
                            if old["unchecked"]:
                                continue
                            before = {key(f) for f in old["faults"]}
                            faults = [f for f in faults if key(f) not in before]
                    except render.CannotOpen:
                        continue
                    for f in faults:
                        issue = f"{file}/{f['key']}/{f['where']}/{f['text']}"
                        found.setdefault(issue, f"{file} at {width}px, {f['where']} “{f['text']}” — {f['why']}.")
    finally:
        if mirror:
            shutil.rmtree(mirror, ignore_errors=True)
    return list(found.items())


# Probe without clicks or input events. Style changes last only for the two
# measurements, and the original attributes are restored even on a failure.
TABS = r"""
(() => {
  const notes=[];
  const quiet=document.createElement('style');
  quiet.textContent='*{transition:none!important}';
  document.head.append(quiet);
  try {
    for (const bar of document.querySelectorAll('[role=tablist],nav,[role=menubar]')) {
      const tabs=[...bar.querySelectorAll('[role=tab],a,button,[role=menuitem]')].filter(t=>t.checkVisibility());
      const a=tabs.find(t=>t.matches('[aria-selected=true],.active'));
      const b=tabs.find(t=>t!==a);
      if (!a || !b) continue;
      const attr=a.matches('[aria-selected=true]')?'aria-selected':'class';
      const save=[a,b].map(t=>t.getAttribute(attr));
      try {
        const left=tabs.map(t=>t.getBoundingClientRect().left);
        const weight=getComputedStyle(b).fontWeight;
        if (attr==='class') {a.classList.remove('active'); b.classList.add('active')}
        else {a.setAttribute(attr,'false'); b.setAttribute(attr,'true')}
        if (weight===getComputedStyle(b).fontWeight) continue;
        const shift=Math.max(...tabs.map((t,i)=>Math.abs(left[i]-t.getBoundingClientRect().left)));
        if (shift>.5) notes.push(__lettering.where(bar)+' changes weight on selection and moves an item '+shift.toFixed(1)+'px');
      } finally {
        [a,b].forEach((t,i)=>save[i]===null ? t.removeAttribute(attr) : t.setAttribute(attr,save[i]));
      }
    }
  } finally {quiet.remove()}
  return notes;
})()
"""

SHEET = r"""
async (table,scripts) => {
  const t=window.__lettering;
  const host=document.createElement('div');
  host.style.cssText='all:initial!important;direction:ltr!important;position:absolute!important;left:0!important;top:0!important;width:1280px!important;z-index:2147483647!important';
  const shadow=host.attachShadow({mode:'open'});
  const put=(parent,style,text='')=>{
    const el=document.createElement('div'); el.style.cssText=style;
    el.textContent=text; parent.append(el); return el;
  };
  const paper=put(shadow,'background:#fff;color:#1a2227;font:16px/1.45 system-ui;padding:32px');
  put(paper,'font-size:24px;font-weight:650','Type samples');
  put(paper,'margin:4px 0 24px;color:#52636c','Examples in the page’s text styles. Ink room and line breaks depend on the words.');
  const roles=[...t.examples];
  if (!roles.length) roles.push(['Page',document.body]);
  const grid=put(paper,'display:grid;grid-template-columns:128px repeat('+roles.length+', minmax(0,1fr));gap:0 18px');
  put(grid,'','Script');
  for (const [role,el] of roles) put(grid,'font-weight:600',role+' · '+getComputedStyle(el).fontSize);
  const head='padding:18px 0;border-top:1px solid #cdd7dc;margin-top:10px;';
  for (const [name,value] of scripts) {
    const sample=table.samples[name];
    const lang=sample ? sample.lang.split(' ').includes(value.split('-')[0]) ? value : sample.lang.split(' ')[0] : '';
    put(grid,head+'color:#375b6a',name);
    for (const [role,src] of roles) {
      const s=getComputedStyle(src),cell=put(grid,head+'overflow:hidden');
      const text=put(cell,'box-sizing:border-box',sample?.text || value);
      text.lang=lang; text.dir='auto';
      for (const prop of ['fontFamily','fontSize','fontWeight','fontStretch','fontStyle','fontVariant',
         'fontFeatureSettings','fontVariationSettings','letterSpacing','wordSpacing','lineHeight','textTransform',
         'padding','overflow','whiteSpace','overflowWrap','wordBreak','lineBreak','textOverflow'])
        text.style[prop]=s[prop];
      if (s.writingMode.startsWith('vertical-')) {
        text.style.writingMode=s.writingMode;
        text.style.textOrientation=s.textOrientation;
        text.style.height=src.clientHeight+'px';
      }
      if (role==='Clipped box' || role==='Button') {
        text.style.maxHeight=src.clientHeight+'px';
        if (role==='Clipped box') text.style.maxWidth=src.clientWidth+'px';
        else text.style.width='fit-content';
        text.style.outline='1px solid #cdd7dc'; text.style.outlineOffset='-1px';
      }
      if (s.webkitLineClamp!=='none') {
        text.style.display='-webkit-box'; text.style.webkitBoxOrient='vertical';
        text.style.webkitLineClamp=s.webkitLineClamp;
      }
    }
  }
  // A Latin name in a custom font may silently switch families within a word.
  t.names=[];
  const data=new Set();
  // A subset served via @font-face local() is marked as a system font by CDP.
  const families=s=>s.split(',').map(f=>f.trim().replace(/^["']|["']$/g,'').toLowerCase());
  const faces=new Set([...document.fonts].flatMap(f=>families(f.family)));
  for (const el of t.parents) {
    if (!el.closest('[class*="name" i],[itemprop=name],[data-name],address,[class*="author" i],[class*="member" i]')) continue;
    const style=getComputedStyle(el), font=t.font(style);
    if (data.has(font) || !families(style.fontFamily).some(f=>faces.has(f))) continue;
    data.add(font);
    for (const word of ['Łukasz','Nguyễn','Şahin','Đặng','Þór']) {
      const node=put(paper,'position:absolute;left:-3000px;white-space:nowrap',word);
      node.style.font=font; t.names.push(node);
    }
  }
  document.body.append(host);
  const height=()=>Math.ceil(paper.getBoundingClientRect().height);
  height(); await document.fonts.ready;
  return {height:height(),names:t.names.map(n=>n.textContent)};
}
"""


def sheet(page, scripts):
    layout = page.run(f"({SHEET})({SCRIPTS.read_text()},{json.dumps(list(scripts.items()))})")
    notes = []
    for i, name in enumerate(layout["names"]):
        runs = fonts(page, f"__lettering.names[{i}]")
        if len({r["familyName"] for r in runs}) > 1:
            notes.append(name + " uses multiple families · " + ", ".join(r["familyName"] for r in runs))
    page.call("Emulation.setDeviceMetricsOverride", width=1280, height=min(layout["height"], 12000),
              deviceScaleFactor=1, mobile=False)
    if layout["height"] > 12000:
        notes.append("Samples cut after 12000px")
    image = Path(tempfile.mkdtemp(prefix="prodesign-type-")) / "samples.png"
    page.picture(image)
    return image, notes


def numbers(values):
    return ", ".join(f"{n:.1f}" for n in values) or "–"


def report(path):
    if not path.is_file():
        raise render.CannotOpen(f"no local page at {path}")
    words, scripts = [], {}
    with render.Page() as page:
        offline(page)
        for width in WIDTHS:
            page.open(path.resolve().as_uri(), width, calm=True)
            result = measure(page, detail=True)
            scripts.update(result["scripts"])
            words.append(f"\n{width}px · {len(result['rows'])} text blocks")
            vertical = False
            if any("mode" not in row for row in result["rows"]):
                words.append("Element | fonts used | size (px) | signs per line | gap between ink (px) | room above / below (px)")
            for row in sorted(result["rows"], key=lambda r: "mode" in r):
                if "mode" in row and not vertical:
                    vertical = True
                    words.append("Vertical text in reading order. Combined digits count separately. "
                                 "Measurements use text ranges. Vertical ink and clipping are unchecked.")
                    words.append("Element | fonts used | size (px) | signs per column | text height (px) | column centres apart (px)")
                families = ", ".join(row["families"]) or "unknown"
                for asked in row["missing"]:
                    words.append(f"{row['name']} measured with {families}, because {asked} could not be loaded here.")
                counts = ", ".join(map(str, row["counts"]))
                if vertical:
                    words.append(f"{row['name']} ({row['mode']}) | {families} | {row['size']:g} | {counts} | "
                                 f"{numbers(row['extents'])} | {numbers(row['pitch'])}")
                    continue
                words.append(f"{row['name']} | {families} | {row['size']:g} | {counts} | {numbers(row['gaps'])} | "
                             f"{row['above']:.1f} / {row['below']:.1f}")
            for f in result["faults"]:
                words.append(f"Found {f['key']} · {f['where']} “{f['text']}” — {f['why']}")
            for clue in dict.fromkeys(result["clues"] + page.run(TABS)):
                words.append("Measurement · " + clue)
        image, notes = sheet(page, scripts)
    words.extend(notes)
    words.append("Samples · " + ", ".join(scripts))
    words.append(f"Open {image}")
    words.append("Local files only. External fonts and other network resources were blocked. "
                 "For the actual measurements, put referenced font files beside the page. Ink measurements use canvas estimates. Automatic ink warnings require matching painted pixels.")
    return "\n".join(words)


def run(args):
    try:
        print(report(Path(args.page).expanduser()))
    except (render.CannotOpen, OSError) as error:
        raise SystemExit(f"Type not measured. {error}")


def add(commands):
    command = commands.add_parser("type", help="measure fonts, lines, vertical columns and horizontal ink in a local HTML page")
    command.add_argument("page")
    command.set_defaults(run=run)
