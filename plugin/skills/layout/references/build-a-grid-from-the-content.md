# Build a grid from the content

**Use it when** several pages, screens or sizes should belong together, or many things stand side by side.
**Not when** there is one column of text and one picture. Then two edges are enough.

## Method

1. Take the parts that decide: the longest line of text people have to read, the smallest card that still works, the widest table.
2. **Text first.** Its column gets a comfortable line length, see the skill `typography`. The rest is arranged around it.
3. Find the smallest unit the other parts share. If cards need 280 and text needs 640, columns of about 300 with a gap of 32 carry both: one for a card, two for text.
4. Set the outer edge and the gap. The gap is larger than the space inside a card, and the outer edge at least as large as the gap.
5. Let parts **span** several columns. Not everything has to be equally wide.
6. Break the grid on purpose, once, for the thing that comes first.
7. For screens, describe what each part **needs** instead of naming widths: `grid-template-columns: repeat(auto-fill, minmax(min(100%, 280px), 1fr))`.
8. Do not show the grid. Nobody should think of columns.

## Worked example

A site for a repair workshop: a text about how it works, six opening times, nine things they repair.

- **What decides:** the text, 640 wide, and the cards with 280.
- **Grid at 1280:** four columns of 280, gaps of 32, so 4 × 280 + 3 × 32 = 1216. That leaves 32 on each side.
- **Text:** two columns and one gap, 592 wide. That is a little less than 640 and reads well.
- **Opening times:** one column beside the text, because people look for both together.
- **The nine cards:** four, four and one. The lonely one looks forgotten. With three columns of 384 it is three times three, 3 × 384 + 2 × 32 = 1216. The rule from step 7 would go on making four, so the wide page says it itself: `@media (min-width: 1216px) { .cards { grid-template-columns: repeat(3, 1fr); } }`. The cards stay in those three, and the text spans two of them as well: 800 wide would be too long, so it gets a limit of 640.

So the final grid has three columns. The content decided, at the last step.

## Check

- Do sums come out? Columns plus gaps plus edges make the width.
- Count the left edges on the page. More than four are seldom needed.
- What does the last row look like with one entry less, or one more?

**Source:** Graphic Design and Print Production Fundamentals and Highways Agency manual, craft. The numbers are calculated for the example. See [sources](sources.md).
