# Turn a manuscript into a book

**Use it when** a manuscript needs its first reading page and a complete interior.

**Not when** the publisher supplies a working interior template. Fill and proof that first.

## Method

1. Keep the original. List chapters, front matter, notes and pictures. Preserve emphasis and intentional breaks. In a word processor, use paragraph styles and start chapters on fresh pages.
2. Confirm available sizes. For left-bound English prose, try 148 × 210 mm. Allow 22 mm inside and below, 18 mm outside and above. Set one column 108 mm wide in 12 point type on lines 16 points apart. These are our trial values.
3. Set ordinary prose and a difficult passage. Print at actual size with browser headers and footers off. Fold or bind a sample. If words disappear into the spine, widen the inside margin. If you lose the next line, try a narrower column. If lines touch, increase line spacing. [Change one thing at a time](proof-a-long-read.md).
4. Apply the chosen settings across the book. Check all chapter starts and [repair bad breaks](fix-a-bad-page-break.md). Update contents and numbering before export.

## Worked example

Save as HTML. Insert several pages of real text with a heading per chapter.

```html
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<title>The night bus</title>
<style>
@page {
  size: 148mm 210mm;
  margin: 18mm 18mm 22mm;
  @bottom-center { content: counter(page); }
}
@page :left  { margin-right: 22mm; }
@page :right { margin-left: 22mm; }
body { margin: 0; font: 12pt/16pt serif; }
h1 { margin: 0 0 16pt; font: bold 18pt/24pt serif;
     break-before: page; break-after: avoid; }
p { margin: 0; }
p + p { text-indent: 1em; }
</style>
<h1>Last stop</h1>
<p>Only the driver knew the way back.</p>
<p>Ida watched the last house disappear.</p>
</html>
```

The 108 × 170 mm text area fits 30 whole lines (170 × 72 ÷ 25.4 ÷ 16), before extra spacing or breaks.

## Check

Our test used 40 paragraph pairs, then a second heading and one pair. We got four pages. Fonts affect pagination.

Check page size, inside margins and consecutive footer numbers. If the browser omits numbers, insert an automatic page number field in a word processor footer and export again. Compare chapter names, notes, blanks and opening and closing sentences with the manuscript. Check the cover separately.

**Source:** Our trial settings and HTML. Gress on sample pages. See [sources](sources.md).
