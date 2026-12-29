# Return to the right item

**Use it when** someone opens details, closes a dialog, returns from another page or removes an item.

**Not when** the action starts a different task. Find its own first useful place.

## Why it goes wrong

Rebuilding a list can remove the button that held focus. Tab can then restart at the top.

## Method

1. Before leaving, record the item's stable identifier, the control, list filters, sort order and where the item sits on screen. A row number can change while someone is away.
2. When a new view replaces a list, put focus at its heading if reading begins there. For a preview beside a list, people comparing items may want focus to stay in the list.
3. For a web modal, start with a native `<dialog>`. Link its title with `aria-labelledby`. Open it with `showModal()`. For long text, give the heading `tabindex="-1"` and focus it after opening. Let the browser make the background inert. Offer a visible close button and keep Escape working.
4. On close, check where the browser returned focus. If the list was rebuilt, restore it first. Wait for the item to exist. Bring it back into view and focus its original control. Check that focusing has not shifted the page again.
5. If the item went away, choose the next one, then the previous one if needed. For an empty list, give focus to a useful action.

## Worked example

Lee filters 46 repair requests down to 8. The fourth, “Gate latch”, opens a dialog with 12 notes. Start at “Gate latch” above note 1. Close returns to its details button. If Lee resolves the request, it leaves the list. Focus the details button for “Loose shelf”, previously fifth and now fourth of 7.

## Check

While open, check that Tab and Shift+Tab never enter the background. Try a harmless background button with a pointer and screen reader. It should be unreachable until close. Confirm it works again afterwards.

Try Close, Escape and removal separately. Test the last item and the only item. For a full page, also use browser Back. Check filter values, scroll position and the next Tab.

**Source:** ARIA Authoring Practices Guide on dialogs and Professional Web Accessibility Auditing Made Easy on transitions. The recovery order is our craft. See [sources](sources.md).
