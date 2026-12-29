"""Measure the rendered colours of local pages and pictures. Only text contrast can interrupt."""
import base64
import itertools
import json
import math
from pathlib import Path
import re
import shutil
import tempfile
import time

import direction
import render

SETTING = "colour"
WIDTHS = (320, 390, 768, 1280)

# Keep line fragments separate where ink or size changes. Measure actual line
# boxes, including wrapped text nodes. Reject effects that prevent separation.
LINES = r"""
(async () => {
  const css = document.createElement('style');
  css.textContent = '*{transition:none!important;caret-color:transparent!important}';
  document.head.append(css);
  for (const a of document.getAnimations()) a.pause();
  const c = document.createElement('canvas').getContext('2d', {willReadFrequently:true});
  function rgba(colour) {
    c.clearRect(0,0,1,1); c.fillStyle=colour; c.fillRect(0,0,1,1);
    return [...c.getImageData(0,0,1,1).data];
  }
  function filename(src) {
    if(!src) return 'image';
    try {
      const url=new URL(src,document.baseURI);
      if(['file:','http:','https:'].includes(url.protocol)){
        const name=decodeURIComponent(url.pathname.split('/').pop());
        return name.replace(/[^\p{L}\p{N}._ -]/gu,'_').trim().slice(0,80) || 'image';
      }
    } catch {}
    return 'image';
  }
  // Check the actual <img> (including srcset). For CSS Chromium serializes each
  // URL in double quotes. Decode each distinct URL once, under the same blocks.
  const checks=new Map();
  async function failure(source) {
    const css=typeof source==='string', img=css ? new Image() : source;
    const src=css ? source : img.currentSrc || img.src;
    let timer;
    try {
      if(css) img.src=source;
      const ready=await Promise.race([img.decode().then(()=>true),
        new Promise(resolve=>{timer=setTimeout(()=>resolve(false),500)})]);
      if(ready && img.complete && img.naturalWidth) return null;
    } catch {} finally { clearTimeout(timer) }
    return filename(src);
  }
  function sources(background) {
    return Array.from(background.matchAll(/url\("((?:\\.|[^"\\])*)"\)/g),m=>m[1].replace(/\\(.)/g,'$1'));
  }
  const ids=new Map([...document.querySelectorAll('html,body,body *')].map((el,i)=>[el,i]));
  const pictures = [...ids.keys()].filter(el=>{
    const s=getComputedStyle(el);
    return (el.matches('img,svg,canvas') || (s.backgroundImage!=='none' && ['absolute','fixed'].includes(s.position))) &&
      el.checkVisibility({opacityProperty:true,visibilityProperty:true});
  }).map(el=>({el,rect:el.getBoundingClientRect()}));
  const walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT), pending=[];
  while(walker.nextNode()){
    const node=walker.currentNode, el=node.parentElement;
    if (!node.data.trim() || !el || el.closest('script,style,noscript,svg,option,[aria-hidden=true],[aria-disabled=true],:disabled') ||
        !el.checkVisibility({opacityProperty:true,visibilityProperty:true})) continue;
    const style=getComputedStyle(el), ink=rgba(style.webkitTextFillColor), size=parseFloat(style.fontSize);
    const images=[];
    let photo=null, plate=null, skip=ink[3]===0;
    for(let a=el;a;a=a.parentElement){
      const s=getComputedStyle(a);
      if(s.mixBlendMode!=='normal' || s.filter!=='none' || +s.opacity<1 || s.backgroundClip.includes('text') ||
         s.transform!=='none' || s.writingMode!=='horizontal-tb') {skip=true;break}
      if(plate) continue;
      if(s.backgroundImage!=='none'){
        photo ??= a;
        images.push(...sources(s.backgroundImage));
      }
      for(const pseudo of ['::before','::after']){
        const g=getComputedStyle(a,pseudo);
        if(g.content!=='none' && g.display!=='none' && g.backgroundImage!=='none'){
          photo ??= a;
          images.push(...sources(g.backgroundImage));
        }
      }
      if(rgba(s.backgroundColor)[3]===255) plate=a;
    }
    if(skip) continue;
    const stroke=parseFloat(style.webkitTextStrokeWidth)>0 ? rgba(style.webkitTextStrokeColor) : null;
    const need=size>=24 || (size>=18.66 && +style.fontWeight>=700) ? 3 : 4.5;
    const range=document.createRange(); range.selectNodeContents(node);
    const label=el.tagName.toLowerCase()+(el.id?'#'+el.id:'')+' '+node.data.trim().replace(/\s+/g,' ').slice(0,44);
    let line=0, previous=null;
    for(const r of range.getClientRects()){
      // Chromium adds a second rectangle for the visible part of an ellipsised line.
      if(previous && Math.abs(previous.top-r.top)<.5 && previous.left<=r.left && previous.right>=r.right) continue;
      previous=r;
      line++;
      if(r.width<2 || r.height<2 || r.right<=0 || r.left>=innerWidth || r.bottom<=0 || r.top>=4096) continue;
      // A sibling picture might cover just one wrapped line. Ignore layers
      // behind a solid plate and group the overlap under its shared container.
      let owner=photo;
      const dependencies=new Set(images);
      for(const {el:pic,rect:p} of pictures){
        if(pic.contains(el) || (plate && !plate.contains(pic)) || !p.width || !p.height ||
           p.left>=r.right || p.right<=r.left || p.bottom<=r.top || p.top>=r.bottom) continue;
        if(!owner){
          owner=el;
          while(!owner.contains(pic)) owner=owner.parentElement;
        }
        if(pic.matches('img')) dependencies.add(pic);
        for(const src of sources(getComputedStyle(pic).backgroundImage)) dependencies.add(src);
      }
      if(!owner) continue;
      const block=owner.localName+(owner.id?'#'+owner.id:owner.classList.length?'.'+owner.classList[0]:'');
      const row={block,blockId:ids.get(owner),label,line,ink,stroke,need,
                 x:Math.max(0,Math.floor(r.left)),y:Math.max(0,Math.floor(r.top)),
                 right:Math.min(innerWidth,Math.ceil(r.right)),bottom:Math.min(4096,Math.ceil(r.bottom))};
      for(const src of dependencies) if(!checks.has(src)) checks.set(src,failure(src));
      pending.push({row,dependencies});
    }
  }
  const failed=new Map();
  await Promise.all([...checks].map(async ([src,check])=>{
    const name=await check;
    if(name) failed.set(src,name);
  }));
  const lines=pending.filter(({dependencies})=>![...dependencies].some(src=>failed.has(src))).map(p=>p.row);
  return {lines,missing:[...new Set(failed.values())].sort()};
})()
"""

DECODE = r"""
async function decode(url) {
  const im = new Image(); im.src=url; await im.decode();
  const canvas=document.createElement('canvas');
  canvas.width=im.naturalWidth; canvas.height=im.naturalHeight;
  if(canvas.width*canvas.height>32000000) throw Error('Picture exceeds 32 million pixels');
  const ctx=canvas.getContext('2d',{willReadFrequently:true});
  ctx.fillStyle='white'; ctx.fillRect(0,0,canvas.width,canvas.height); ctx.drawImage(im,0,0);
  const pixels=ctx.getImageData(0,0,canvas.width,canvas.height);
  return {canvas,ctx,pixels,data:pixels.data};
}
function light(rgb) {
  const [r,g,b]=rgb.map(c=>c<=10 ? c/3294.6 : ((c/255+.055)/1.055)**2.4);
  return .2126*r+.7152*g+.0722*b;
}
"""

# The two opposite fills reveal the mask even for white letters on white.
# Sampling the original ground rather than a screenshot of anti-aliased
# edges keeps the edge blur out of the ratio. Keep shadows and outlines.
CHECK = r"""
async (lines, urls, top) => {
  const [dark,bright,back]=await Promise.all(urls.map(decode)), result=[];
  function contrast(a,b){
    const x=light(a)+.05,y=light(b)+.05; return Math.max(x/y,y/x);
  }
  function over(a,b){return b.map((v,i)=>v+(a[i]-v)*a[3]/255)}
  for(const r of lines){
    let worst=Infinity, count=0, failed=0, at=null;
    const outline=r.stroke && r.stroke[3] ? r.stroke : null;
    for(let y=r.y;y<r.bottom;y++) for(let x=r.x;x<r.right;x++){
      const i=((y-top)*back.canvas.width+x)*4;
      const mask=[0,1,2].map(j=>bright.data[i+j]-dark.data[i+j]);
      if(Math.min(...mask)<160 || Math.max(...mask)-Math.min(...mask)>5) continue;
      const paper=[back.data[i],back.data[i+1],back.data[i+2]], ink=over(r.ink,paper);
      let ratio=contrast(ink,paper);
      if(outline){
        const edge=over(outline,paper);
        ratio=Math.max(ratio,contrast(edge,paper),contrast(edge,ink));
      }
      count++;
      if(ratio<worst) {worst=ratio;at=[x,y]}
      if(ratio<r.need-.02) failed++;
    }
    if(count) result.push({...r,worst,count,failed,at});
  }
  return result;
}
"""


def offline(page):
    page.call("Network.enable")
    page.call("Network.setBlockedURLs", urls=["http://*", "https://*", "ws://*", "wss://*"])


def photo(page, width, top, bottom):
    clip = dict(x=0, y=top, width=width, height=bottom - top, scale=1)
    return "data:image/png;base64," + page.call("Page.captureScreenshot", format="png", clip=clip,
                                                captureBeyondViewport=True, optimizeForSpeed=True)["data"]


def analyse(page, script, *args):
    # Keep filenames, picture data and captured pixels out of the inspected document.
    page.open("about:blank", 800)
    params = ",".join(json.dumps(arg) for arg in args)
    return page.run("(async()=>{" + DECODE + "return (" + script + ")(" + params + ")})()")


def measure(page, path, width, missing=None, dark=False, modes=None):
    page.open(path.absolute().as_uri(), width, dark=dark, calm=True)
    if modes is not None and not dark and len(modes) == 1 and page.run(render.HAS_DARK):
        modes.append(True)
    checked = page.run(LINES)
    if missing is not None:
        missing.update(checked["missing"])
    lines = checked["lines"]
    if not lines:
        return []
    top = min(r["y"] for r in lines)
    bottom = max(r["bottom"] for r in lines)
    frames = []
    for fill in ("black", "white", "transparent"):
        page.run("document.head.appendChild(document.createElement('style')).textContent=" +
                 json.dumps("*{-webkit-text-fill-color:" + fill + "!important}"))
        frames.append(photo(page, width, top, bottom))
    return analyse(page, CHECK, lines, frames, top)


def describe(line, width):
    x, y = line["at"]
    return (f"{width}px · {line['label']} · line {line['line']} · lowest {line['worst']:.2f}:1 at ({x}, {y}), "
            f"{line['failed']}/{line['count']} ink pixels below {line['need']}:1")


def alerts(lines):
    # The mask and area cutoffs are noise guards, separate from the contrast threshold.
    for line in lines:
        if line["count"] >= 16 and line["failed"] >= 4 and line["failed"] > .05 * line["count"]:
            yield line


def changes(page, path, previous, deadline):
    """Compare like widths and modes. Count distinct lines at the worst view only."""
    found = {}
    for width in WIDTHS:
        modes = [False]
        for dark in modes:
            if time.monotonic() >= deadline:
                return found
            try:
                now = list(alerts(measure(page, path, width, dark=dark, modes=modes)))
                if not now:
                    continue
                old = {}
                if previous is not None:
                    missing = set()
                    for line in alerts(measure(page, previous, width, missing, dark)):
                        k = line["label"], line["line"]
                        old[k] = min(old.get(k, 99), line["worst"])
                    if missing:
                        continue  # cannot establish a reliable baseline
            except render.CannotOpen:
                continue
            groups = {}
            for line in now:
                if line["worst"] < old.get((line["label"], line["line"]), 99) - .1:
                    groups.setdefault(line["blockId"], []).append(line)
            for key, rows in groups.items():
                worst = min(rows, key=lambda r: r["worst"])
                if key not in found or worst["worst"] < found[key][0]["worst"]:
                    found[key] = (worst, width, dark, len(rows)-1)
    return found


def finish(work):
    if not work.pages or not render.browser():
        return []
    from faults_check import as_it_was
    found = []
    deadline = time.monotonic() + 9
    before = getattr(work, "changed", {})
    mirror = None
    try:
        with render.Page() as page:
            offline(page)
            for name in work.pages:
                if time.monotonic() >= deadline:
                    break
                path = (Path(work.root) / name).resolve()
                if not path.is_file() or Path(work.root).resolve() not in path.parents:
                    continue
                previous = None
                if before and (name not in before or before[name] is not None):
                    if not mirror:
                        mirror = as_it_was(str(work.root), before)
                    previous = Path(mirror) / name
                for key, (line, width, dark, others) in changes(page, path, previous, deadline).items():
                    mode = "dark" if dark else "light"
                    more = f" and {others} other line{'s' if others != 1 else ''}" if others else ""
                    found.append((f"{name}:{key}", f"{name} · {line['block']} · {mode} · {describe(line, width)}"
                                  f"{more}. Check the background under the letters at this width."))
    finally:
        if mirror:
            shutil.rmtree(mirror, ignore_errors=True)
    return found


def linear_rgb(light, chroma, hue):
    """OKLCH (hue in degrees) to linear sRGB. Leave out-of-range channels unclipped."""
    a, b = chroma * math.cos(math.radians(hue)), chroma * math.sin(math.radians(hue))
    l = (light + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (light - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (light - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)


def steps():
    def limit(light, hue):
        low, high = 0, 0.5
        for _ in range(20):
            mid = (low + high) / 2
            if all(0 <= c <= 1 for c in linear_rgb(light, mid, hue)):
                low = mid
            else:
                high = mid
        return low, hue

    rows = ["OKLCH lightness   Shared sRGB chroma   Limiting hue (1° steps)"]
    for light in (0.95, 0.80, 0.65, 0.50, 0.30):
        chroma, hue = min(limit(light, h) for h in range(360))
        # Round down so the printed value still fits.
        rows.append(f"{light:.2f}              {math.floor(chroma * 10000) / 10000:.4f}               {hue}°")
    return "\n".join(rows)


NEAR = 0.04  # OKLab distance for grouping pixels and matching swatches between pictures


def shares(hist):
    """Represent each group by its most frequent pixel so a gradient cannot chain into one colour."""
    cells, counts, lights = {}, {}, {}
    for rgb in sorted(hist, key=lambda c: (-hist[c], c)):
        if hist[rgb] <= 0:
            continue
        lab = direction.lab(rgb)
        cell = tuple(math.floor(v / NEAR) for v in lab)
        closest, name = NEAR, rgb
        for other, point in cells.get(cell, ()):
            distance = math.dist(lab, point)
            if distance < closest:
                closest, name = distance, other
        if name == rgb:
            lights[rgb] = lab[0]
            # Index the representative in every cell within reach. Check exact distances above.
            for key in itertools.product(*(range(i - 1, i + 2) for i in cell)):
                cells.setdefault(key, []).append((rgb, lab))
        counts[name] = counts.get(name, 0) + hist[rgb]
    total = sum(counts.values())
    return [(c, counts[c] / total, lights[c]) for c in sorted(counts, key=counts.get, reverse=True)]


def swatch(rgb):
    return "#%02X%02X%02X" % tuple(map(int, rgb.split(",")))


def compare(first, second):
    """Match exact colours first, then closest neighbours once each. Rank by absolute change in area."""
    left, right = [{c: direction.lab(c) for c, _, _ in palette} for palette in (first, second)]
    pairs = sorted((d, a, b) for a in left for b in right if (d := math.dist(left[a], right[b])) < NEAR)
    before, after = [{row[0]: row for row in palette} for palette in (first, second)]
    matched = [(before.pop(a), after.pop(b)) for _, a, b in pairs if a in before and b in after]
    absent = (None, 0, None)
    matched.extend((row, absent) for row in before.values())
    matched.extend((absent, row) for row in after.values())

    def side(row):
        rgb, area, light = row
        label = f"{swatch(rgb)} L {light:.3f}" if rgb else "—"
        whole, part = divmod(round(area * 12 * 8), 8)
        bar = "█" * whole + " ▏▎▍▌▋▊▉"[part].strip()
        return f"{label:16} {area:6.1%} {bar:12}"

    shifts = [(a, b) for a, b in matched if a != b]
    if not shifts:
        return "No change in colour shares or lightness."
    shifts.sort(key=lambda pair: (abs(pair[1][1] - pair[0][1]), max(pair[0][1], pair[1][1])), reverse=True)
    lines = ["Largest changes in share, first → second (L is OKLab lightness)"]
    for a, b in shifts[:3]:
        delta = (b[1] - a[1]) * 100
        change = f"{delta:+.1f} points" if delta else "same share"
        lines.append(f"{side(a)} → {side(b)}  {change}")
    return "\n".join(lines)


PICTURE = r"""
async (url,button) => {
  const {canvas,ctx,pixels,data}=await decode(url), hist={}, control={};
  // Sample the shares for large images. Keep full resolution in the grey copy.
  const stride=Math.max(1,Math.ceil(Math.sqrt(data.length/4/180000)));
  const tone = Array.from({length:256},(_,v)=>v<=10 ? v/3294.6 : ((v/255+.055)/1.055)**2.4);
  for(let y=0;y<canvas.height;y++) for(let x=0;x<canvas.width;x++){
    const i=(y*canvas.width+x)*4;
    if(x%stride===0 && y%stride===0){
      const k=data[i]+','+data[i+1]+','+data[i+2];
      hist[k]=(hist[k]||0)+1;
      if(button && x>=button.x && x<button.right && y>=button.y && y<button.bottom)
        control[k]=(control[k]||0)+1;
    }
    const v=.2126*tone[data[i]]+.7152*tone[data[i+1]]+.0722*tone[data[i+2]];
    data[i]=data[i+1]=data[i+2]=255*(v<=.0031308 ? 12.92*v : 1.055*v**(1/2.4)-.055);
  }
  ctx.putImageData(pixels,0,0);
  return {hist,grey:canvas.toDataURL(),stride,control};
}
"""


def picture(page, path, output, brand=None):
    button = None
    if path.suffix.lower() in (".html", ".htm"):
        page.open(path.resolve().as_uri(), 1280, calm=True)
        height = page.run("Math.min(12000, Math.max(900, document.documentElement.scrollHeight))")
        if brand:
            button = page.run("""[...document.querySelectorAll('button,[role=button],input[type=submit]')]
              .filter(el=>el.checkVisibility({opacityProperty:true,visibilityProperty:true}))
              .map(el=>el.getBoundingClientRect()).filter(r=>r.width && r.height && r.right>0 && r.left<innerWidth)
              .sort((a,b)=>b.width*b.height-a.width*a.height)[0]?.toJSON()""")
        url = photo(page, 1280, 0, height)
    else:
        mime = {".jpeg": "jpeg", ".jpg": "jpeg", ".svg": "svg+xml", ".png": "png", ".webp": "webp", ".gif": "gif"}
        kind = mime.get(path.suffix.lower())
        if not kind:
            raise ValueError("Use local HTML, JPEG, PNG, WebP, GIF or SVG.")
        url = f"data:image/{kind};base64," + base64.b64encode(path.read_bytes()).decode()
    data = analyse(page, PICTURE, url, button)
    if brand and data["control"]:
        colour = max(data["control"], key=data["control"].get)
        print(f"Largest button rectangle · most frequent pixel {swatch(colour)} · supplied seed {brand.upper()}")
    output.write_bytes(base64.b64decode(data["grey"].split(",", 1)[1]))
    return shares(data["hist"]), data["stride"]


def observations(text):
    """Literal colours only. These measurements never interrupt the agent."""
    for mix in re.finditer(r"color-mix\(in\s+[^,()]+,\s*[^,()%]+?\s+([\d.]+)%,\s*[^,()%]+?\s+([\d.]+)%\s*\)", text, re.I):
        try:
            total = sum(map(float, mix.groups()))
        except ValueError:
            continue
        if 0 < total < 100:
            yield f"{mix[0]} multiplies opacity by {total / 100:g}."
    number = r"(\d*\.?\d+)"
    for match in re.finditer(r"oklch\(\s*" + number + r"(%)?\s+" + number + r"\s+(-?\d*\.?\d+)(?:deg)?\s*\)", text, re.I):
        light, percent, chroma, hue = match.groups()
        rgb = linear_rgb(float(light) / (100 if percent else 1), float(chroma), float(hue))
        if min(rgb) < -1e-6 or max(rgb) > 1.000001:
            yield f"{match[0]} falls outside sRGB."


def report(args):
    if args.steps:
        print(steps())
        return
    files = [Path(f) for f in args.files]
    if not 1 <= len(files) <= 2 or not all(p.is_file() for p in files):
        raise SystemExit("Give one or two local pages or pictures, or --steps.")
    if args.brand and not re.fullmatch(r"#[a-fA-F0-9]{6}", args.brand):
        raise SystemExit("Use a brand colour in #RRGGBB form.")
    output = Path(tempfile.mkdtemp(prefix="prodesign-colour-"))
    tables = []
    try:
        with render.Page() as page:
            offline(page)
            for index, path in enumerate(files, 1):
                grey = output / f"{index}-grey.png"
                table, stride = picture(page, path, grey, args.brand)
                tables.append(table)
                print(f"{path} · sample every {stride}px on white · grey copy {grey}")
                for rgb, area, lightness in table[:10]:
                    print(f"{swatch(rgb)}  {area:6.1%}  L {lightness:.3f}  {'█' * round(area * 32)}")
                if args.brand:
                    brand = args.brand.upper()
                    area = sum(area for rgb, area, _ in table if swatch(rgb) == brand)
                    print(f"Clusters centred on {brand} cover {area:.1%}. A theme seed can differ from a rendered button.")
                if path.suffix.lower() in (".html", ".htm"):
                    for note in dict.fromkeys(observations(path.read_text(errors="replace"))):
                        print(note)
                    print("Contrast over pictures and gradients · first 4096px · external assets blocked")
                    missing = set()
                    for width in WIDTHS:
                        modes = [False]
                        for dark in modes:
                            rows = measure(page, path, width, missing, dark, modes)
                            print("Dark" if dark else "Light", f"· {width}px · {len(rows)} measurable lines")
                            for line in rows:
                                print(describe(line, width))
                    for file in sorted(missing):
                        print(f"Not checked · the picture {file} could not be loaded here.")
    except (ValueError, render.CannotOpen) as error:
        raise SystemExit(str(error)) from error
    if len(tables) == 2:
        print(compare(*tables))


def add(commands):
    parser = commands.add_parser("colour", help="measure colours in local pages and pictures")
    parser.add_argument("files", nargs="*", help="one local file, or two to compare")
    parser.add_argument("--steps", action="store_true", help="shared chroma across hues in sRGB")
    parser.add_argument("--brand", help="compare a brand seed (#RRGGBB) with rendered colour groups")
    parser.set_defaults(run=report)
