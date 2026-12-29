"""Print a local HTML file. Read only the tagged PDF format our Chromium just made."""
import base64
import locale
import math
import os
import re
import shutil
import sys
import tempfile
import time
import zlib
from collections import Counter
from pathlib import Path

import render
import store

SETTING = "print"
SIZES = {"a3": (297 / 25.4, 420 / 25.4), "a4": (210 / 25.4, 297 / 25.4),
         "a5": (148 / 25.4, 210 / 25.4), "letter": (8.5, 11), "legal": (8.5, 14)}

# Let the browser parse the rules. A comment, a string and a print button don't count.
FOR_PRINT = r"""
(() => {
  const specific = m => [...m].some(q => /^(only\s+)?print\b/i.test(q));
  const seen = new Set();
  const result = {print:false, size:false};
  function visit(rule) {
    if (!rule || rule.disabled || seen.has(rule)) return;
    seen.add(rule);
    if (rule.media && specific(rule.media)) result.print = true;
    if (rule.media && rule.media.length && !matchMedia(rule.media.mediaText).matches) return;
    if (rule instanceof CSSPageRule) {
      result.print = true;
      const size = rule.style.getPropertyValue("size");
      if (size && !rule.selectorText) result.size = !/^(auto|portrait|landscape)$/i.test(size);
    }
    try {
      visit(rule.styleSheet);
      for (const child of rule.cssRules || []) visit(child);
    } catch {}
  }
  for (const sheet of document.styleSheets) visit(sheet);
  return result;
})()
"""

# Test the same print job again without filters. Nothing is changed on disk.
FILTERED = r"""
(() => {
  const words = el => (el.innerText || '').replace(/\s+/g,' ').trim();
  const all = words(document.body);
  return [...document.querySelectorAll('*')].some(el => {
    if (getComputedStyle(el).filter === 'none' || !el.checkVisibility({opacityProperty:true})) return false;
    const text = words(el);
    return /[\p{L}\p{N}]/u.test(text) && all.indexOf(text) >= 0 && all.indexOf(text) === all.lastIndexOf(text);
  });
})()
"""
NO_FILTER = """
(() => {
  const style = document.createElement('style');
  style.textContent = '* { transition:none !important; filter:none !important }';
  document.head.append(style);
})()
"""


def objects(pdf):
    """Use Skia's offset table. Binary images and user-supplied titles can contain PDF-like words."""
    end = re.search(rb'startxref\s+(\d+)\s+%%EOF\s*$', pdf)
    if not end:
        raise ValueError("incomplete PDF")
    lines = pdf[int(end[1]):].splitlines()
    if lines[:1] != [b"xref"] or not lines[1].startswith(b"0 "):
        raise ValueError("unrecognised PDF index")
    offsets = [(int(line[:10]), n) for n, line in enumerate(lines[2:2 + int(lines[1][2:])]) if n]
    result = {}
    for start, n in offsets:
        body = pdf.index(b'obj', start) + 3
        stop = pdf.index(b'endobj', body)
        stream = pdf.find(b'stream\n', body, stop)
        head = pdf[body:stream if stream >= 0 else stop].strip()
        result[n] = (head, stream + 7 if stream >= 0 else None)
    return result


def reference(head, field):
    match = re.search(rb'/' + field + rb' (\d+) 0 R\b', head)
    return int(match[1]) if match else None


def tables(index, pages):
    """Collect the page references of marked cells, including repeated marked content (MCR)."""
    columns, rows = {}, {}
    for node, (head, _) in index.items():
        if not head.startswith(b'<</Type /StructElem'):
            continue
        numbers = {pages.get(int(n)) for n in re.findall(rb'/Pg (\d+) 0 R', head)} - {None}
        if not numbers:
            continue
        kind = None
        for _ in range(40):
            if b'/S /TH\n' in head and b'/Scope /Column' in head:
                kind = columns
            if b'/S /TD\n' in head:
                kind = rows
            if b'/S /Table\n' in head:
                if kind is not None:
                    kind.setdefault(node, set()).update(numbers)
                break
            node = reference(head, b'P')
            if node not in index:
                break
            head = index[node][0]
    for table, first in columns.items():
        missing = sorted(page for page in rows.get(table, set()) - first if page > min(first))
        if missing:
            yield f"Table on page {min(first)} has no tagged column heading on page {missing[0]}. Repeat it with a thead."


def painting(stream, index, number):
    """Follow the graphics stack for direct placements and painted strokes, in PDF points."""
    matrix = (1, 0, 0, 1)
    width, fill, stroke = 1, None, None
    stack = []
    for line in stream.splitlines():
        args = line.split()
        if not args:
            continue
        op = args.pop()
        if op == b'q':
            stack.append((matrix, width, fill, stroke))
        elif op == b'Q':
            matrix, width, fill, stroke = stack.pop()
        elif op == b'cm':
            a, b, c, d = matrix
            x, y, u, v = map(float, args[:4])
            matrix = (a*x + c*y, b*x + d*y, a*u + c*v, b*u + d*v)
        elif op == b'Do' and re.fullmatch(rb'/X\d+', args[0]):
            image = index[int(args[0][2:])][0]
            if b'/Subtype /Image' in image:
                pixels = [int(re.search(rb'/' + side + rb' (\d+)', image)[1]) for side in (b'Width', b'Height')]
                inches = [math.hypot(*matrix[:2]) / 72, math.hypot(*matrix[2:]) / 72]
                if min(inches) > 0:
                    yield "ppi", min(px / size for px, size in zip(pixels, inches)), number
        elif op == b'gs' and re.fullmatch(rb'/G\d+', args[0]):
            found = re.search(rb'/LW ([.\d]+)', index[int(args[0][2:])][0])
            if found:
                width = float(found[1])
        elif op == b'w':
            width = float(args[-1])
        elif op in (b'k', b'K'):
            ink = sum(map(float, args[-4:])) * 100
            if op == b'k':
                fill = ink
            else:
                stroke = ink
        elif op in (b'rg', b'g', b'cs', b'scn'):
            fill = None
        elif op in (b'RG', b'G', b'CS', b'SCN'):
            stroke = None
        elif op in (b'S', b's', b'B', b'B*', b'b', b'b*', b'f', b'f*'):
            if op not in (b'f', b'f*'):
                if width == 0:
                    yield "hairline", 0, number
                if stroke is not None:
                    yield "ink", stroke, number
            if op not in (b'S', b's') and fill is not None:
                yield "ink", fill, number


class Proof:
    def __init__(self, pdf):
        index = objects(pdf)
        pages = {n: head for n, (head, _) in index.items() if head.startswith(b'<</Type /Page\n')}
        if not pages:
            raise ValueError("no readable PDF pages")
        self.count, self.glyphs, self.size = len(pages), 0, "size unknown"
        self.facts, self.faults = [], list(tables(index, {n: i for i, n in enumerate(pages, 1)}))
        self.tagged = any(head.startswith(b'<</Type /StructTreeRoot') for head, _ in index.values())
        self.forms = any(b'/Subtype /Form' in head for head, _ in index.values())
        for number, page in enumerate(pages.values(), 1):
            box = re.search(rb'/MediaBox \[0 0 ([.\d]+) ([.\d]+)\]', page)
            if box and number == 1:
                self.size = " × ".join(f"{float(n)*25.4/72:.1f}" for n in box.groups()) + " mm"
            head, start = index[reference(page, b'Contents')]
            length = int(re.search(rb'/Length (\d+)', head)[1])
            data = pdf[start:start + length]
            if b'/FlateDecode' in head:
                data = zlib.decompress(data)
            # Count glyph codes, not bytes in embedded fonts, annotations or accessibility tags.
            for text in re.findall(rb'(?m)^(<[^\n]*>|\[[^\n]*\]) T[Jj]$', data):
                self.glyphs += sum(len(code) // 4 for code in re.findall(rb'<([\da-fA-F]+)>', text))
            self.facts.extend(painting(data, index, number))
        self.images = sum(kind == "ppi" for kind, _, _ in self.facts)

    def limits(self, job):
        for kind, value, page in self.facts:
            if kind == "hairline":
                self.faults.append(f"Page {page} strokes a zero-width line. Give it a width the printer can hold.")
            if kind == "ppi" and job.get("printer") and job.get("ppi") and value + .01 < job["ppi"]:
                self.faults.append(f"Page {page} has an image at {value:.1f} ppi, below the job minimum of {job['ppi']:g} ppi.")
            if kind == "ink" and job.get("printer") and job.get("ink") and value > job["ink"] + .001:
                self.faults.append(f"Page {page} uses {value:g}% ink, over the job limit of {job['ink']:g}%.")
        self.faults = list(dict.fromkeys(self.faults))


def regional_size():
    """Use the paper locale ahead of the language. Assume A4 if the region is unknown."""
    region = (os.getenv("LC_ALL") or os.getenv("LC_PAPER") or os.getenv("LANG") or locale.getlocale()[0] or "")
    country = re.split("[-_]", region.split(".")[0].split("@")[0])[-1].upper()
    return "letter" if country in {"US", "CA", "MX", "PH", "CO", "VE", "CL", "CR", "GT", "PA", "PR", "SV", "NI"} else "a4"


def export(page, path, job, explicit=False):
    size = job.get("size") or regional_size()
    width, height = SIZES[size]
    page.call("Network.enable")
    page.call("Network.setBlockedURLs", urls=["http://*", "https://*", "ws://*", "wss://*"])
    page.open(path.as_uri(), round(width * 96))
    page.call("Emulation.setEmulatedMedia", media="print")
    css = page.run(FOR_PRINT)
    if not explicit and not css["print"]:
        return None
    page.run("document.fonts.ready.then(() => true)")

    def print_pdf():
        return base64.b64decode(page.call("Page.printToPDF", printBackground=True, generateTaggedPDF=True,
                                         preferCSSPageSize=True, paperWidth=width, paperHeight=height)["data"])

    filtered = page.run(FILTERED)
    pdf = print_pdf()
    proof = Proof(pdf)
    proof.size_source = "@page" if css["size"] else f"{size.upper()} from " + ("the job" if job.get("size") else "the system region")
    proof.limits(job)
    if filtered and proof.images and not proof.forms:
        before = page.run("document.body.innerText")
        page.run(NO_FILTER)
        control = Proof(print_pdf())
        if (not control.forms and control.count == proof.count and control.images < proof.images and
                control.glyphs > proof.glyphs and before == page.run("document.body.innerText")):
            proof.faults.append(f"The PDF loses selectable text. With filters it has {proof.glyphs} glyph codes, without them {control.glyphs}. Keep effects off the text.")
    return proof, pdf


def record(path):
    """Jobs stay in the project, keyed by relative name so an edit or a move of the project preserves them."""
    root = Path(store.project_root(path.parent))
    cwd = Path.cwd().resolve()
    if cwd in root.parents and not any((root / name).exists() for name in (".git", store.FOLDER)):
        root = cwd
    return str(root / store.FOLDER / "print.json"), path.relative_to(root).as_posix()


def report(proof, job, ask):
    print(f"{proof.count} page(s). First sheet {proof.size} ({proof.size_source}). Web requests were blocked.")
    if job.get("printer"):
        print(f"Printer {job['printer']}. Paper {job.get('paper') or 'unknown'}.")
    for fault in proof.faults:
        print("CERTAIN", fault)
    for kind, value, page in dict.fromkeys(proof.facts):
        if kind == "ppi":
            print(f"Page {page} · image at {value:.1f} ppi on its lower-resolution axis.")
        if kind == "ink":
            print(f"Page {page} · solid colour at {value:g}% total ink.")
    missing = [label for key, label in (("size", "finished size"), ("printer", "printer"), ("paper", "paper"),
                                      ("ppi", "minimum image ppi"), ("ink", "total ink limit")) if not job.get(key) and not (key == "size" and proof.size_source == "@page")]
    if missing:
        print(("Ask once for " if ask else "Still unknown · ") + ", ".join(missing) + ".")
    if not job.get("printer") or not job.get("ppi") or not proof.images:
        print("NOT CHECKED · resolution against printer requirements.")
    if not job.get("printer") or not job.get("ink") or not any(k == "ink" for k, _, _ in proof.facts):
        print("NOT CHECKED · total ink against printer requirements.")
    if proof.forms:
        print('NOT CHECKED · text in a PDF containing nested drawings.')
    if not proof.tagged:
        print("NOT CHECKED · table headings. No PDF structure tags.")
    print("NOT CHECKED · small white type, ink in photos or RGB colours, patterns and nested drawings.")
    print("NOT CHECKED · tables with bold text in ordinary cells as headings, or lists laid out with divs.")
    print("Text check covers filters that turn text into images.")


FAILED = (OSError, ValueError, IndexError, KeyError, TypeError, zlib.error, render.CannotOpen)


def run(args):
    path = Path(args.page).expanduser().resolve()
    if not path.is_file() or path.suffix.lower() not in (".html", ".htm"):
        sys.exit("Supply a local HTML file to print.")
    if (args.ppi is not None and not 0 < args.ppi < math.inf) or (args.ink is not None and not 0 < args.ink <= 400):
        sys.exit("Use a positive minimum ppi and a total ink limit above 0 and at most 400%.")
    try:
        saved, key = record(path)
        jobs = store.load_state(saved, {})
        job = jobs.get(key, {}).copy()
        if args.printer and args.printer != job.get("printer"):
            job = {}  # A different printer may have different limits.
        job.update({k: getattr(args, k) for k in ("size", "printer", "paper", "ppi", "ink") if getattr(args, k)})
        with render.Page() as page:
            proof, pdf = export(page, path, job, explicit=True)
        target = Path(args.output) if args.output else Path(tempfile.mkdtemp(prefix="prodesign-print-")) / (path.stem + ".pdf")
        with target.open("xb") as f:
            f.write(pdf)
        print(f"PDF {target.resolve()}")
        report(proof, job, key not in jobs)
        if jobs.get(key) != job:
            Path(saved).parent.mkdir(exist_ok=True)
            store.save_state(saved, {**jobs, key: job})
    except FAILED as error:
        sys.exit(f"Print check incomplete. {error}")


def add(commands):
    parser = commands.add_parser("print", help="export a local HTML file and inspect the PDF",
                                 description="Job options are saved by page in .prodesign/print.json. Changing printer starts a new job.")
    parser.add_argument("page")
    parser.add_argument("--output", help="new PDF path, otherwise a temporary file")
    parser.add_argument("--size", type=str.lower, choices=SIZES, help="sheet size if CSS @page gives none, otherwise use the system region")
    parser.add_argument("--printer")
    parser.add_argument("--paper")
    parser.add_argument("--min-ppi", "--ppi", type=float, dest="ppi", help="printer's minimum pixels per inch")
    parser.add_argument("--max-ink", type=float, dest="ink", help="printer's total ink limit in percent")
    parser.set_defaults(run=run)


def fault_key(fault):
    """Adding a footer can change page numbers and glyph totals without introducing a fault."""
    return re.sub(r'\b[Pp]age \d+', 'page', fault.split(". With filters")[0])


def finish(work):
    if not work.pages or not render.browser():
        return []
    from faults_check import as_it_was
    root = Path(work.root).resolve()
    jobs = store.load_state(root / store.FOLDER / "print.json", {})
    paths = []
    for name in work.pages:
        path = (root / name).resolve()
        if not path.is_file() or root not in path.parents:
            continue
        source = work.texts.get(name) or path.read_text(errors="replace")
        if name in jobs or re.search(r'@page\b|@media\b[^{}]*\bprint\b|<(?:style|link)\b[^>]*\b(?:media|stylesheet)\b|@import\b',
                                     re.sub(r'(?s)<!--.*?-->|/\*.*?\*/', '', source), re.I):
            paths.append((name, path))
    if not paths:
        return []
    found, mirror = [], None
    deadline = time.monotonic() + 9
    try:
        with render.Page() as page:
            for name, path in paths:
                if time.monotonic() >= deadline:
                    break
                try:
                    job = jobs.get(name, {})
                    current = export(page, path, job, explicit=name in jobs)
                    if not current or not current[0].faults:
                        continue
                    old = Counter()
                    if name not in work.changed or work.changed[name] is not None:
                        if not mirror:
                            mirror = as_it_was(str(root), work.changed)
                        previous = export(page, Path(mirror) / name, job, explicit=name in jobs)
                        if previous:
                            old.update(map(fault_key, previous[0].faults))
                    for fault in current[0].faults:
                        key = fault_key(fault)
                        if old[key]:
                            old[key] -= 1
                        else:
                            found.append((f"{name}:{key}", f"{name} · {fault}"))
                except FAILED:
                    continue
    finally:
        if mirror:
            shutil.rmtree(mirror, ignore_errors=True)
    return found
