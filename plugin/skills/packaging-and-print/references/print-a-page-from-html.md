# Print a page from HTML

**Use it when** a browser must produce a flyer, list or programme that prints reliably.

**Not when** the printer requires named ink plates or a validated PDF/X export. Arrange a [production export](hand-over-a-print-file.md).

## Method

1. Load the actual fonts, pictures and data locally. Remove controls, fixed heights and scroll limits in print styles. Set paper size explicitly. Disable browser headers and footers. Keep print scale at 100%.
2. For a table use real heading cells in a header group. Keep short rows together. Break oversized entries into smaller groups. Check the breaks in the exported PDF.
3. Select and copy a distinctive heading from the PDF. If letters became an image, remove filters from the text and its ancestors in a trial copy. Put decorative effects on a separate shape. Export again and check font embedding.
4. Expect RGB artwork from this browser route. Ask whether the printer accepts that RGB PDF and who converts it. If CMYK is required, agree on the output profile and arrange [one conversion](trace-a-colour-cast.md) in production software or at the shop. Check the resulting proof.

## Worked example

A workshop wants a tinted A5 parts list. The shop accepts an oversized page with at least 3 mm of bleed on each edge. Set the sheet in whole points, 437 × 614 pt (about 154.2 × 216.6 mm). Ask the shop to centre the 148 × 210 mm trim. This PDF carries no separate trim instructions.

```html
<!doctype html>
<html lang="en">
<title>Workshop parts</title>
<style>
  @page { size: 437pt 614pt; margin: 0 }
  body { margin: 0; background: #eff4ea; print-color-adjust: exact }
  table { width: 100%; border-spacing: 0 }
  th, td { text-align: left; padding: 2mm 10mm }
  thead { display: table-header-group }
  th { padding-top: 10mm }
  tfoot { display: table-footer-group }
  tfoot td { height: 10mm; padding: 0 }
  tr { break-inside: avoid }
</style>
<table>
  <thead><tr><th scope="col">Part</th><th scope="col">Count</th></tr></thead>
  <tbody>
    <tr><td>Brass hinge</td><td>18</td></tr>
    <!-- Add the remaining rows here. -->
  </tbody>
  <tfoot><tr><td colspan="2"></td></tr></tfoot>
</table>
</html>
```

## Check

Enable background printing. Fill the list until it breaks onto another page. Measure the exported size and inspect every edge at high magnification. Check repeated headings, row order and the count beside “Brass hinge”. For accessible reading order see `accessibility`.

Our test PDF measured 154.178 × 216.577 mm, with repeated headings above 21, 21 and 3 rows and all 12 edges fully tinted at 6× magnification.

**Source:** Chang School on text export and repeated headers. Filter behaviour observed in a project trial. CSS and list example are ours. See [sources](sources.md).
