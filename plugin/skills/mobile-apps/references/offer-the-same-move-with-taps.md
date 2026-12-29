# Offer the same move with taps

**Use it when** a gesture changes an item, its position, the current view or the scale of a picture.

**Not when** the system supplies ordinary scrolling or the path itself is the work, as in freehand drawing. A drawing app still needs a way to undo a stroke.

## Method

1. Write down all possible results. For a board this includes both the new column and the exact place within it. For a swipe, include actions hidden behind a partial swipe.
2. Add an ordinary control at the item. Two arrows suit a short queue. For a long list, let the person tap Move, then choose a destination. Include the end of the list and empty sections.
3. Use one move operation for both routes. Identify the item and its new neighbour by stable IDs. Remove the item before looking up the new insertion point. If the neighbour has gone, show fresh choices.
4. Let the person cancel before placing the item. Keep the original order until they choose. Announce the new position, bring the item into view and keep focus with it. Offer Undo where a slip is costly.
5. Give a swipe action a visible menu entry. For pinch zoom, offer zoom buttons with a way to reset the view.

## Worked example

A volunteer moves “Stack chairs” before “Lock up” in a closing list. The starting order is Sweep, Lock up, Count keys, Stack chairs. They tap Move on row 4, then “Before Lock up”. The result reads Sweep, Stack chairs, Lock up, Count keys. The app reports “Stack chairs moved to 2 of 4”.

Try the reverse. The menu needs “At end” because no row follows the last position.

## Check

Put the phone on a table. Starting with no menus open, use single taps alone to reach each position. Repeat by dragging. Compare the saved order after reopening. Keyboard shortcuts and screen reader actions need separate checks.

**Source:** WCAG 2.5.1 and 2.5.7 for the web. Android accessibility guidance for gesture alternatives. The move operation and test are our craft. See [sources](sources.md).
