# Separate neighbouring tap areas

**Use it when** a small icon is hard to hit, an adjacent control fires or a row opens when someone means to save it.

**Not when** people reliably hit the intended spot but expect another result. Check the label and the grouping with `interface-words` and `interface-design`.

## Method

1. Draw the visible mark and the rectangle that receives the tap. Inspect the control itself in the running app. Include space added inside the button. Check whether its parent clips that space.
2. Measure both dimensions in the platform's layout units. Android recommends at least 48 by 48 dp. On iPhone start with the project's standard button. For a trial, give a 20 pt square icon 12 pt inside each edge for a 44 pt square target. Enlarge for the actual task and grip.
3. Draw adjacent targets together. Where their boxes overlap, even a large button can lose part of its area. Reserve space in the layout. Move an occasional action to a menu if necessary.
4. For a row with two actions, make two neighbouring controls. Keep the text and the empty part of the row in the first. Give the second its own accessible name including the item.

![Two enlarged hit areas overlap until their centres move apart](../assets/figures/overlap.svg)

## Worked example

An Android player has previous and next icons, each 20 dp square. Add 14 dp on each side inside each button for 48 dp. The original centres are 36 dp apart. Extending their tap areas in place would give 12 dp of overlap.

Reserve two 48 dp cells and an 8 dp gap, 104 dp altogether. The centres now sit 56 dp apart. Keep the icons at 20 dp. That gap is a choice for this player.

## Check

Tap the centre, then just inside every edge. Try the gap. Check which track starts each time and whether a nearby parent also acts. Repeat with both hands in turn, including while scrolling stops.

**Source:** Android Developers for the Android minimum. The iPhone starting box, spacing and checks are craft. See [sources](sources.md).
