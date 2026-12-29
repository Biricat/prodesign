# Choose a page, a dialog, a panel or an edit in place

**Use it when** someone asks whether a task belongs in a popup, on a new page or beside the work.

**Not when** the change is a short update with no decision. Show it by the affected item.

## Method

1. Write what the person must still see or use while working. List what closing, cancelling and finishing should each do. Ask whether someone will need a link to this work.
2. **Edit in place** for a small change to a visible item. Keep its name and nearby facts in view. Show where the edit starts and ends, including any error.
3. **Open a panel** alongside the list if someone must keep using the list while inspecting details. Identify the item in the panel. Decide what happens to an unfinished edit if they select another item. If the panel would cover the facts they need, try a page with those facts repeated.
4. **Use a page** for a task with several steps, substantial reading, a direct link or a later visit. Keep a [route back](find-a-page-and-get-back.md).
5. **Use a modal dialog** for a short decision that must be resolved before work continues. On the web, use the browser’s `<dialog>` with `showModal()`. See the skill `accessibility`, `return-to-the-right-item`, step 3. Give it a title. Move focus inside and keep the background unavailable. Provide visible Cancel and support Escape. For a permanent change, consider starting on Cancel. Return focus to the opener or the next useful place if it disappeared.

## Worked example

A school lends 8 cameras. Staff need to inspect repair notes for cameras 3 and 6 while checking the loan list.

Try a modal first. Reading both records takes two openings and two closings. Try the same records with an adjacent panel. Selecting camera 6 replaces the notes for camera 3 while the list stays available. Prefer the panel here because staff can still inspect loan dates. If they need to forward a repair record, give that record its own page.

## Check

Start editing notes for camera 3 and choose camera 6. The first draft must never appear under the second camera. Try Cancel with keys alone.

**Source:** W3C guidance on modal behaviour. Choosing where the work opens and testing draft ownership are our craft. See [sources](sources.md).
