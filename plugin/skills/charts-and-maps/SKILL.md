---
name: charts-and-maps
description: Choose, draw and check charts and maps against the data. Use for graphs, dashboards, plots, report figures, survey results, pie charts, trends, missing months, rates, branch locations, shaded maps, bubbles, legends and filters, or when a chart seems to tell the wrong story.
---

# Charts and maps

Write the comparison someone needs to make. Work out the answer from the records, then see whether the picture gives the same answer.

## Tools: run these first

Use your local file. A proof shows what merges in grey. Check figures and filters separately.

| To | Run |
|---|---|
| Review saved project decisions | `prodesign decisions` |
| Inspect a drawing in grey and from a distance | `prodesign proof chart.svg --as poster` |
| See how the figure fits its page on a narrow screen | `prodesign proof chart.html --as page` |

## Process

For a sales graph, [choose a chart](references/choose-a-chart-for-the-question.md), then [draw and label it](references/draw-and-label-a-chart.md). For a map, [locate branches](references/put-branches-on-a-map.md), [shade districts by rate](references/shade-districts-by-rate.md) or [draw circles for totals](references/map-counts-with-circles.md).

1. **Identify the decision.** Find a depot, compare workloads or send help? Keep the user’s format and language. Flag any conflict that hides the answer.
2. **Read the records.** Identify the unit, source, groups, dates, existing filters and what each row represents. Mark sample figures clearly.
3. **Draft a heading.** For a report, try a finding. Check who it covers. For exploration, name the measure and what can change.
4. **Choose a view.** Sketch the comparison with actual extremes and a typical value. Trace the series most likely to get lost.
5. **Build from the data.** Set the scales, draw the marks and make the key from the same rules. Add the unit, period, coverage and source. Show what a gap means.
6. **Test a tie or incomplete group.** Change each control. Read the result at the narrowest intended size and in the final export.
7. **Deliver the figure** with its source, calculations and limits. Describe the comparison in words for readers who cannot see it.

## Core rules

- **Limit claims to the people counted.** A claim about the whole town needs wider evidence.
- **Count the expected rows too.** A missing return can look like a fall in demand.
- **Name the base of every share.** Two percentages with different bases can answer different questions.
- **Hold the data fixed when comparing two designs.** Keep a unit the same size across comparable views. Check positions, lengths, areas and map bands.
- **Explain stacked values.** Each upper edge shows a running total for positive amounts.
- **Pair each symbol with its meaning.** Test the busiest part without colour.

## Fault to fix

| What you see | First repair |
|---|---|
| A table needs its first graph | [Choose by the question](references/choose-a-chart-for-the-question.md) |
| Ratings run from 1 to 5 or waits vary widely | [Keep ratings ordered or group waiting times](references/choose-a-chart-for-the-question.md) |
| Names overlap or a graph shrinks on a phone | [Fit the axes and labels](references/draw-and-label-a-chart.md) |
| Branch pins hide each other | [Match doors to addresses](references/put-branches-on-a-map.md) |
| Slices add up to more than 100% | [Check the whole](references/show-the-parts-of-a-total.md) |
| A dashboard shows everything at once | [Start with one decision](references/build-a-dashboard-for-regular-checks.md) |
| A report says only which columns were plotted | [Test a headline against the figure](references/title-and-export-a-figure.md) |
| A narrow poll lead sounds conclusive | [State the lead and its limits](references/show-how-certain-a-lead-is.md) |
| The last total collapses or a real zero disappears | [Reconcile expected and received rows](references/find-gaps-before-adding-up.md) |
| The biggest group always leads | [Check the base of each share](references/compare-groups-of-different-sizes.md) |
| A shrinking band appears to grow | [Compare the parts on a common scale](references/choose-a-chart-for-the-question.md) |
| A long pause looks like one day | [Space observations by elapsed time](references/plot-irregular-dates.md) |
| One dot drives a trend or hides several others | [Inspect the points behind the line](references/test-a-trend-line.md) |
| Most districts look alike | [Try two sets of map bands](references/shade-districts-by-rate.md) |
| A town’s circle grows despite an unchanged count | [Fix the circle scale across years](references/map-counts-with-circles.md) |
| A filter changes only half the chart | [Follow one value through the switch](references/check-a-chart-after-filtering.md) |

## Done when

- The reader can answer the opening question and say where the data ends.
- A check by hand agrees with the marks, key, caption and export.
- The smallest view still shows exceptions, units and missing observations. The key stays readable beside the data.

## Leave alone

Keep agreed reporting thresholds and definitions. Explain their effects. Leave guesses out of missing cells. For series colours see `colour`, for keyboard access see `accessibility`, and for physical wayfinding see `signs-and-exhibitions`.

## References

### Decide what can be said

- [Title and export a figure](references/title-and-export-a-figure.md)
- [Show how certain a lead is](references/show-how-certain-a-lead-is.md)
- [Find gaps before adding up](references/find-gaps-before-adding-up.md)
- [Compare groups of different sizes](references/compare-groups-of-different-sizes.md)

### Draw and test

- [Choose a chart for the question](references/choose-a-chart-for-the-question.md)
- [Draw and label a chart](references/draw-and-label-a-chart.md)
- [Put branches on a map](references/put-branches-on-a-map.md)
- [Show the parts of a total](references/show-the-parts-of-a-total.md)
- [Build a dashboard for regular checks](references/build-a-dashboard-for-regular-checks.md)
- [Plot irregular dates](references/plot-irregular-dates.md)
- [Test a trend line](references/test-a-trend-line.md)
- [Shade districts by rate](references/shade-districts-by-rate.md)
- [Map counts with circles](references/map-counts-with-circles.md)
- [Check a chart after filtering](references/check-a-chart-after-filtering.md)

### Look up

- [Glossary](references/glossary.md)
- [Sources and limits](references/sources.md)
