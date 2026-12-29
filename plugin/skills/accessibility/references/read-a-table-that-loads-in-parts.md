# Read a table that loads in parts

**Use it when** a page draws only nearby rows or readers lose their place when new rows arrive.

**Not when** a complete table only needs a row count. Let the browser count.

## Method

1. Start with the question the table answers. Use a short `<caption>` to identify what the table lists and connect each value to its row and column headings. For simple HTML tables use header cells with `scope="row"` or `scope="col"`.
2. Decide what the current set contains. Include every header row in the total. Put that number in `aria-rowcount` on the table. If the total is unknown, use `-1`.
3. Put `aria-rowindex` on every row in the page, starting with 1 for the first header. Keep positions increasing. Count earlier rows even if the page has discarded them. Recalculate after filtering and sorting.
4. Keep a focused control available as the window of rows changes. Check that someone reading sequentially can reach the next block. Row numbers alone cannot fetch it. Give a paged route if necessary.

## Worked example

A workshop has 860 parts and one header row. Only parts 81 through 90 are drawn. Give the table 861 rows. The header is row 1. Part 81 is row 82 and part 90 is row 91.

![Ten drawn records follow a gap of eighty. Row numbers include the header](../assets/figures/count-the-header.svg)

Filtering to 14 bolts changes the total to 15. The first bolt now has row index 2, whatever its stock number.

## Check

Move across the gap from part 80 to 81. Check position, headers, focus and what a screen reader reports. Try the last row and an empty result. Remove the filter and check the total again. Scroll back to the header and make sure you can still tell what each number measures.

**Source:** ARIA Authoring Practices Guide on tables and grids. WCAG 2.2, 1.3.1 A, covers relationships. The fallback is our craft. See [sources](sources.md).
