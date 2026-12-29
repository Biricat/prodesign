# Draw and label a chart

**Use it when** someone wants a sales graph, a chart for a report or a clearer version for a phone. [Choose the form](choose-a-chart-for-the-question.md) first if needed.

**Not when** the main question concerns where a place is. [Map the sites](put-branches-on-a-map.md).

## Method

1. Start at the narrowest intended width. Set aside room for the title, longest number, names and source. For long category names, try horizontal bars and wrap names at spaces.
2. Find the range to show, including any target. Divide its span by the number of gaps you have room for. Try a nearby round step such as 1, 2 or 5 times a power of ten. Round the limits outwards. Give bars a common zero.
3. Draw a light guide at each labelled value. Use the reader’s number format, consistent precision and the right currency or percent sign. If two labels round to the same value, increase precision or widen the step.
4. Plot the values. For a vertical scale, divide the distance above the lower limit by the full range. Multiply by plot height to get the rise from the bottom.
5. Put each name beside its line end. Separate near ties with short pointers. When many lines cross, split them into panels with matching scales. Keep each important pair together.
6. On a phone, reduce the number of labels before shrinking type. Keep the observations. Give the finding in words and put the figures in a table with headers.

7. For a static SVG placed directly in HTML, set `role="img"` and `aria-labelledby="sales-title"` on the outer `<svg>`. Give its `<title>` the matching `id="sales-title"`. Use a unique ID for each chart. If embedding through `<img>`, put the alternative text on that element instead.

## Worked example

A shop wants to compare monthly sales trends. Try four gaps across $1,600. Dividing gives $400. Try a rounder step of $500. The scale now runs from $0 to $2,000. In a plot 200 pixels high, $1,400 sits 140 pixels above the bottom.

![Monthly sales at Canal and Hill in early 2026](../assets/figures/sales.svg)

**Text version** Canal overtook Hill in February. From January to March, Canal sales doubled and Hill sales halved.

| Month in 2026 | Canal sales (USD) | Hill sales (USD) |
|---|---|---|
| January | 800 | 1,200 |
| February | 1,400 | 1,000 |
| March | 1,600 | 600 |

## Check

Open the [working SVG](../assets/figures/sales.svg) at 320 pixels wide. Follow Hill backwards across the crossing using its square marks. Match February to the table.

**Source:** ONS axes and chart text, expert guidance. W3C image tutorials cover linking the SVG title. The spacing and example are ours. See [sources](sources.md).
