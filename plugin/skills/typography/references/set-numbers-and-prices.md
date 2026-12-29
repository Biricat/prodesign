# Set numbers and prices

**Use it when** numbers are compared, counted, changed while people watch, or set large: tables, clocks, scores, prices.
**Not when** a number just stands in a sentence. Persian and Arabic digits: see [Arabic and Persian](set-arabic-and-persian.md).

## A. Digits that should stand under each other

1. In many typefaces the 1 is narrower than the 8. In five of seven we measured, "1111" was 8 to 28% narrower than "8888".
2. Ask for equal widths: `font-variant-numeric: tabular-nums`. The font must have them. Look, do not assume.
3. Align numbers to the right, with the same number of decimals. Put the unit in the heading of the column.
4. Do the same for clocks, counters and scores, or the text beside them trembles. Equal digits do not help when a digit is **added**: from 99 to 100 the number still gets wider. Reserve room for the longest value it can reach, written as it will appear, such as "1,000": `min-width: 5ch; text-align: right`. `ch` is the width of a 0, so the comma has room to spare.
5. In running text leave it off. There, equal widths leave holes around the 1.

## B. A price with large and small parts

Scaling makes thin lines thinner. A small € in the same weight looks weak beside a large 49.

1. Set the large number. Read its weight.
2. Give the small parts **more weight**, not the same.
3. The small lines may stay a little thinner than the large ones. In one measured inscription, letters twice as tall had lines only a third thicker, so the small ones had about three quarters.
4. Let the top of the small part meet the top of the large digits. A box around both does not do that by itself.

**Example.** "€ 49,90". The 49 at 160px, weight 400: its upright line is 14.1px thick.

| Small part, 64px | Line | Share of the large one |
|---|---|---|
| weight 400 | 6.0px | 42%, looks thin |
| weight 700 | 9.7px | 68% |
| **weight 800** | **10.9px** | **77%** |
| weight 900 | 12.1px | 86% |

At 48px even weight 900 reaches only 65%. Then make the small part larger, or the 49 lighter.

*Not when* the € should step back. Then leave it light, on purpose.

## C. Words that turn bold must not push

A chosen tab in bold is wider. "Ingredients" at 16px grew by 7px, and both tabs after it jumped.

- Reserve the width: put the same word in bold underneath, invisible and with no height, in the same grid cell. In our test the jump was 0.
- Or show the choice with a line under it.
- Some fonts have a grade axis. It makes letters stronger and keeps their width.

```css
.tab { display: inline-grid; }
.tab::after { content: attr(data-text); font-weight: 700; height: 0; visibility: hidden; overflow: hidden; }
```

## Check

- Put 111.11 above 888.88. Do the points stand under each other?
- Watch a counter run from 98 to 111, and up to the longest value. Does anything move?
- Squint at the price. No part should fall away unless you meant it.
- Press through the tabs and watch the last one.

**Source:** strength at two sizes: Johnston, one measured inscription. Grade: MDN. The rest is craft, ours. All widths and thicknesses are our measurements, and other typefaces will differ. See [sources](sources.md).
