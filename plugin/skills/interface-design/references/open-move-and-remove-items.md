# Open, move and remove items in a list

**Use it when** cards open, a board supports drag and drop, or someone can reorder or delete rows.

**Not when** each row has a single destination and no other interaction. Use a simple link.

## Method

1. Give each item a real link to its page or a button to unfold details. Keep Save, Remove and similar actions separate. Never nest a button in a link.
2. If the whole card also responds to clicks, let the main control handle its own click once. Ignore clicks from other controls, links and their labels. Ignore a gesture that selects text. Try copying a line and pressing Save separately.
3. When people can drag an item, let them achieve the same result with clicks alone. Offer Move and a destination, or up and down controls for a short sequence. Also support keyboard use.
4. Keep the moved item in view and report its new place. On removal, move focus to the next item, then the previous one if there is no next. With none left, choose a useful control or heading. Cancel returns to the original control.
5. For a reversible deletion, give a working undo. Before a permanent one, name the item and consequences and offer a way out.
6. For [keyboard shortcuts](build-a-settings-page.md) such as J and K, provide an off switch or remapping. Ignore them while people type.

## Worked example

A radio producer has a running order of four segments. The opening is followed by Weather, Interview and Travel.

Choose Move on Travel and then "Before Interview". Travel moves from fourth to third. Try dragging from the same starting order and compare. Both routes should leave Interview fourth.

Remove Travel. Interview is next and gets focus. Remove Interview too. Weather is now the last item and gets focus. After deleting the final remaining segment, focus goes to "Add segment".

## Check

Select the interview guest's name in the notes and copy it. The card should stay as it was. Try moving Travel with a pointer without dragging, then with keys alone.

**Source:** W3C guidance on cards, dragging and shortcuts. The focus order adapts the W3C tabs pattern to rows. See [sources](sources.md).
