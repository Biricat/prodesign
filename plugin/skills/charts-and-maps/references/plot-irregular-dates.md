# Plot irregular dates

**Use it when** visits happen at different intervals, an expected reading is absent or a map plays through several years.

**Not when** the sequence shows stages with no claim about elapsed time. Label each stage by name.

## Method

1. Ask how often observations were expected. Was the team meant to take daily readings, or did they record a value only on visits? An unscheduled day differs from a missed appointment.
2. Sort by actual date and time. Check the time zone when records cross midnight. Use elapsed time from the start to place each observation along the axis.
3. Mark irregular observations with dots. Join them only if the connection makes sense. For a value known to hold until a recorded change, use a step. Break a regular series at an absent reading.
4. For playback, reserve equal screen time for equal periods. Mark gaps explicitly. A missing year gets its share of the running time even if there is nothing to plot.
5. Measure a short and a long interval in the rendered view. Check the ratio after resizing.

## Worked example

A pond keeper notes water depth on visits at noon. On 2 May it is 42 cm, on 4 May 46 cm and on 12 May 50 cm.

On an axis 400 pixels wide spanning ten days, the dots go at offsets 0, 80 and 400 pixels. Each rise is 4 cm. The first spans two days and the second spans eight. Equal spaces would make the two average rates look identical.

![Equal date spacing hides a fourfold difference in the time between visits](../assets/figures/pond.svg)

If the keeper had promised daily readings, show the breaks. The three values alone give no evidence that the pond rose steadily between visits.

## Check

Compare 80 pixels with 320 pixels. Both days and distances have a ratio of one to four. Check that dates omitted from the labels still occupy their proper space.

**Source:** ONS line charts and Kraak and colleagues, PDF page 59, on playback. Expert guidance. The measurements are from our example. See [sources](sources.md).
