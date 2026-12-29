# Redraw for a small size

**Use it when** a large drawing gets fuzzy, closes up or loses its identity in a tab, row or map key.  
**Not when** an asset already exists for that size. Check the loaded file, scale and placement first.

## Method

1. Put the large drawing in the smallest real slot and inspect it at normal viewing size. Then enlarge a screenshot until the individual pixels show. List the joins that merged and the openings that vanished.
2. Scale the critical gap on paper. Multiply its width in drawing units by the displayed width and divide by the drawing box width. This gives a starting estimate for a square drawing fitted to a square slot.
3. Keep the outside and distinguishing detail fixed. Try dropping seams, texture and repeated inner lines first. If needed, widen the main opening or enlarge the important detail relative to the body.
4. Inspect straight edges on the pixel grid at the intended scale. A 1 pixel centred vertical stroke at x = 4 spans 3.5 to 4.5. At x = 4.5 it spans 4 to 5. Compare both in the final render. Leave curves smooth.
5. Record which file is used at each tested size. Check the changeover with the same neighbours and background.

## Worked example

A camera marks photo stops. The 32 unit original has a 12 unit lens with a 1 unit clear ring around it. At 16 px the lens spans 6 px and the ring is only 0.5 px thick. The small finder and grip lines compete with the ring.

Try the same body and lens without the grip lines. Keep the raised top that separates the camera from a radio. In a second pass widen the ring to 2 units. It now gets 1 px at 16 and 1.5 px at 24. Inspect both exports before choosing which sizes need this version.

## Check

- Does the detail hold on light and dark surfaces and at the device's actual pixel density?
- If it still fails, can a simpler view preserve the subject?

**Source:** GOV.UK Icons and its separate logo size variants illustrate the approach. The camera and pixel examples are our calculations. See [sources](sources.md).
