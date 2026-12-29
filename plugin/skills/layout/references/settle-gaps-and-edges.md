# Settle gaps and edges

**Use it when** a layout is nearly right but looks careless.
**Not when** order or groups are still wrong. Then begin there, tidy gaps will not save it.

## Method

1. **Look for the narrowest gaps first.** Two shapes, or a shape and the edge, that nearly touch create a tension nobody meant. Decide: clearly apart if they are separate, clearly overlapping if they belong together.
2. **Look for near misses:** edges that are 2 or 3 pixels off, sizes like 18 and 20, two greys that are almost the same. Make them equal, or clearly different.
3. **Count the edges.** Which left edges are there, and why? Move the lonely ones to a neighbour.
4. **Equal by eye, not by box.** Round and pointed shapes look smaller than square ones of the same height. As a start, let round ones pass the line by 3% and pointed ones by 5%. A play sign in a circle moves a little towards its point.
5. **Text in a button or a label:** letters have room above and below them in their box. If it looks too low or too high, trust the eye and move it by a pixel or two.
6. **Corners inside corners:** the inner radius is the outer one minus the gap. Otherwise the border looks thicker in the corner.
7. Look at it large, at 400%, then small, at 25%.

![Nearly touching, clearly apart, clearly overlapping](../assets/figures/decide-the-gap.svg)

## Worked example

A card with a radius of 20 and a picture inside, 12 from its edge.

- The picture also had a radius of 20. In the corners the white border looked thicker than along the sides.
- 20 minus 12 is 8. With 8 the border is equally thick all the way round.
- The play sign on the picture stood exactly in the middle of its circle and seemed to hang to the left. The circle is 48 wide, the triangle 18. Moved by 2 pixels to the right it looks centred. The two pixels were found by looking.

## Check

- `prodesign check <page>` names overlaps and things that are cut off. It cannot see "nearly".
- Mirror the picture. What looks wrong now was wrong before.
- Is every small difference one you would defend?

**Source:** Two-Dimensional Design and Color, craft, for gaps. Johnston, 1906, for room beside round shapes. The 3% and 5% come from type design. Using them for signs is our step. The radius is geometry. See [sources](sources.md).
