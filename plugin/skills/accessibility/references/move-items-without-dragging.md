# Move items without dragging

**Use it when** someone sorts a list, rearranges panels, moves a booking or places a mark on a map.

**Not when** the browser handles ordinary scrolling unchanged, or the movement itself is essential to the task. Check that claim by naming the result.

## Why it goes wrong

Someone can press and release a finger on the right spot twice yet lose the item halfway through a drag. They might have no keyboard. Test the pointer and the keyboard separately.

## Method

1. List every result the drag can produce. Include moving between groups, the first and last places and an empty group.
2. Choose a route of single clicks or taps. Give a short list Up and Down buttons. For a long one, let someone choose the item and then the destination. Make a way to cancel before the move.
3. Use buttons people can reach and operate from a keyboard too. Keep the item name with the action, especially in a list of identical buttons.
4. Send both routes through the same move operation. Update the reading order and visible order together. Keep focus with the item and [tell people its new position](say-when-a-request-finishes.md).
5. Handle a failed save. Restore the prior order and identify the move that failed.

## Worked example

A baker's five stops are Mill, School, Pool, Library and Park. A bridge closes. Library needs to come before School.

1. Press Move beside Library. The choices include Before School and After Park.
2. Press Before School. The new route starts Mill, Library, School.
3. Return focus to Move beside Library. Report “Library moved to stop 2 of 5.” If the save fails, put Library back at stop 4.

## Check

Make that change with taps alone. Undo it using only keys. Move the first item to the end and check that the old position has disappeared from the reading order.

**Source:** WCAG 2.2, 2.5.7 AA and 2.1.1 A. Reporting the position comes from Web Accessibility for Developers. Recovery is our craft. See [sources](sources.md).
