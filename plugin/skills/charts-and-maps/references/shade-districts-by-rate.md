# Shade districts by rate

**Use it when** the reader needs to see how a rate varies from one area to its neighbours.

**Not when** they need a ranking or precise differences among a handful of places. Try bars. For raw totals use [circles](map-counts-with-circles.md).

## Method

1. Match the reporting period and district codes to the boundary file. Look for unmatched codes on both sides and repeated records. Check that a familiar district lands in the expected place. Use an equal-area projection when comparing land area.
2. Before comparing dates, check whether boundaries changed under the same codes. If so, recalculate counts and bases for both dates within common boundaries. If that is impossible, flag the break and omit the comparison for affected areas.
3. Calculate a [rate for each district](compare-groups-of-different-sizes.md). Keep unknowns apart from true zeros. Check for restrictions on releasing local counts.
4. Sort the rates. Try about five bands of equal width. Count districts per band. Then try cuts at gaps in the values. Keep the rates and outlines fixed while you compare.
5. Keep meaningful official thresholds even if some bands are empty. Across dates, set the cuts once using all periods. For change, consider mapping differences around zero.
6. Show the units and exact cut points in the key. Use an ordered sequence of light and dark for increasing rates. Keep missing areas distinct with a pattern and a separate key entry.

## Worked example

Twelve districts report the percentage of homes using rain barrels. The whole percentages are 2, 3, 4, 6, 7, 9, 12, 13, 14, 21, 23 and 82.

Cuts at 20, 40, 60 and 80 give band counts of 9, 2, 0, 0 and 1. Try 5, 10, 20 and 30. The counts become 3, 3, 3, 2 and 1. Values on each cut go into the higher band. Label the isolated 82% so readers know how far it sits above 30%.

![Two keys classify the same twelve districts. The second reveals variation among the lower rates.](../assets/figures/districts.svg)

## Check

Match a district to its row. Avoid inferring anything about a particular household from the district rate. Test a value exactly on a cut and one just below. Count every area once, including missing ones.

**Source:** ONS choropleth maps and Kraak and colleagues, PDF pages 14, 16, 22 and 33. Expert craft. The boundary check and example cuts are ours. See [sources](sources.md).
