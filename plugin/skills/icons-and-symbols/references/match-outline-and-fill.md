# Match outline and fill

**Use it when** a selected icon jumps, swells or loses a small opening.  
**Not when** the action changes to another shape, such as play becoming pause. Balance those as [members of a set](balance-a-set.md).

## Method

1. Put both drawings in identical boxes. Hold the control size, colour and alignment fixed. Turn off temporary motion. Flip between the two resting states.
2. Mark the left, right, top and bottom of the visible ink. Compare those edges and the gaps between them and the frame. Equal file dimensions can hide a large difference here.
3. For a simple shape, keep the same path and stroke in both states and change only the fill. If the filled asset needs a separate path, trace the visible outside of the stroked version. Check pointed joins individually.
4. Inspect the holes. A line in the open drawing may need to become a cut in the solid. Measure the width of ink and the width of clear space separately.
5. If the subject is already a single line, try a heavier line for selection. Use a separate selection indicator if the difference is hard to see. Check the state with colour removed.

## Worked example

A board lets people choose round counters. The open counter is a circle centred at (12, 12), radius 8, with a centred stroke 2 units wide. The outside radius is 9. The visible diameter is 18.

Filling the circle and removing the stroke gives a diameter of 16. Both edges retreat by 1 unit. Retain the stroke when filling, or export a solid circle of radius 9. Both repairs bring the outside back to x = 3 and 21.

![An outline, a smaller solid disc and a corrected disc against the same guides](../assets/figures/counter-edges.svg)

## Check

- Overlay the exports at the same origin. Inspect individual curves even if the overall widths agree.
- Return to the control. If both drawings align and the button still jumps, check the layout and padding in each state.

**Source:** GOV.UK Icons, toggle states and wallet diagram. The circle calculation is geometry. Our repair uses a centred stroke. See [sources](sources.md).
