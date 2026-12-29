# Check small web targets

**Use it when** someone presses a neighbouring button by mistake, or a review flags a small web control.

**Not when** setting sizes for a native app. See `mobile-apps`.

## Method

1. Find the area that actually responds to a pointer. A small icon can sit inside a much larger button. Exclude any part covered by a different action. Measure in CSS pixels.
2. Try fitting a 24 by 24 square entirely inside the active shape, aligned to the page axes. This is the WCAG 2.2 AA size test. A round target exactly 24 across cannot hold that square.
3. Check the spacing exception for smaller targets. Centre a circle 24 CSS pixels across on the middle of the smallest rectangle that encloses each small target. Each circle must avoid overlap with every other target and every other small target's circle. Check above and below too.
4. Check the other exceptions. An equivalent control on the same page can meet the criterion. A target may sit in a sentence or be limited by the line height of surrounding non-target text. Its size may be set entirely by the browser and left unchanged. The particular presentation may be essential or legally required for the information.
5. If none applies, enlarge the active area or separate the targets. Allow more space where mistakes are costly.

## Worked example

An archive has square Previous and Next buttons, each 18px across. They share a centre line with a 3px gap. Their centres are 9 + 3 + 9 = 21px apart. The test circles overlap by 3px along that line.

Keep the buttons the same and increase the gap to 7px. Their centres are now 25px apart. The circles clear each other by 1px. Check the other neighbours before accepting the spacing.

## Check

Repeat after the toolbar wraps. Try each edge with a pointer. If an exception applies, record which one and any remaining difficulty.

**Source:** WCAG 2.2, 2.5.8 AA, including all five exceptions. The toolbar calculation is ours. See [sources](sources.md).
