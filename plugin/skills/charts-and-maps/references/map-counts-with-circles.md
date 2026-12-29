# Map counts with circles

**Use it when** the question concerns totals in particular places, such as deliveries at each yard, especially over several years.

**Not when** the quantity can be negative. A circle has no negative area. For gains and losses consider bars extending in opposite directions.

## Method

1. Match the location codes to verified coordinates. Check a known place near each edge of the map. Say whether a mark identifies a site or represents a whole district. Keep the background quiet enough to see the counts.
2. Find the largest count across every year and panel. Choose a radius for that maximum by trying it in the most crowded region. If all counts are zero, show that explicitly and skip scaling.
3. Make the area proportional to the count. Use `radius = largestRadius × √(count / largestCount)`. Generate the size key with the same calculation. Give zero and unknown distinct labels, since neither has a measurable circle.
4. Draw larger circles first. Check that small ones remain visible on top. Where exact placement matters, enlarge the local view. Otherwise try shifting a symbol and drawing a line back to its site.
5. Hold the map extent and symbol rule steady for a year switch. Test the map and the size key together at the final width.

## Worked example

The largest parcel yard handled 900 bundles in 2025. Set that radius to 30 pixels. A yard with 225 bundles gets 15 pixels, and one with 100 gets 10 pixels.

The yard with 225 bundles handles the same number in both years. In 2026 the busiest yard handles 400 bundles. Its radius should be 20 pixels. Recomputing the maximum for 2026 would enlarge it to 30 and make 400 look like last year's 900.

## Check

Measure a circle for 225 on both maps and in the key. Each diameter should be 30 pixels before outlines. Try a missing count and a confirmed zero.

**Source:** Kraak and colleagues, PDF pages 31 and 39, on layout and symbol area. Using one maximum and the example sizes are our application of that geometry. See [sources](sources.md).
