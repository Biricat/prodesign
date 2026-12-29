# Fit panes around bars and folds

**Use it when** a phone app opens on a tablet, folds, rotates or shares the screen, or when text or buttons slip behind system controls.

**Not when** a web page needs a new column layout. See `layout`.

## Method

1. Measure the app window in layout units after resizing. Draw the space needed by system bars, camera openings, hinges and system gestures. Backgrounds can run to the edge. Keep important text and controls clear.
2. Check the last row at the end of its scroll. Reserve space for any bar covering it. On Android leave both side edges available for Back. Move drag handles inward.
3. Find how much room each part needs with real text and actions. Try a single list that opens details, then list and details side by side. Count the navigation rail and all gaps. Check height too.
4. Keep the selected item, draft and list position outside the parts that get replaced. On narrowing, show the part where the person was working.
5. Scroll under the status icons. For different pane backgrounds check readability over each pane and an open drawer separately. Account for protection the top bar already provides before adding any.

## Worked example

A tablet stock list needs 300 dp and item details need 400. A rail uses 80 and a central hinge takes 24. That totals 804 dp before outer margins.

A usable window of 824 dp seems wide enough. But the hinge starts at 412 and ends at 436. The list has 412 − 80 = 332 dp. Details have 824 − 436 = 388 dp, short by 12. Keep one active pane in the larger clear region and reflow details to a compact version there. Try two panes again when both fit.

## Check

Resize with item 31 open and an unsaved count of 9. Return to the original size. Check the item, count, selected section and last row. Compare both sides of every layout change.

**Source:** Android Developers on adaptive layout, edge-to-edge design and foldable postures. The width test and stock list are ours. See [sources](sources.md).
