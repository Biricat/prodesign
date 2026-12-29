# Explore choices before applying them

**Use it when** each arrow key in a picker reloads the page, starts a search or changes a saved setting.

**Not when** browsing has no costly effect. Keep familiar behaviour for native radio groups and choices that update an immediate preview.

## Method

1. Name the consequence. Does moving the highlight just show a choice, or does it take the person away from the page? Check what happens to work already entered.
2. Try a labelled native `<select>` and an Apply button. Let the browser handle keys. Keep the value in the box local until the person applies it. Move the navigation or save action out of the selection change handler.
3. If changing a value automatically changes context, tell people before the control. A separate button still helps someone who wants to hear several choices before deciding.
4. For a custom list with focus in a text field, keep the option named by `aria-activedescendant` present. Scroll it into view when the highlight moves. In a picker with separate preview and selection, let Escape dismiss a preview without changing the old value.
5. After applying, give the new page a clear title or [report the result](say-when-a-request-finishes.md) if the page stays in place.

## Worked example

A shop lists Denmark, Finland, Norway and Sweden in that order. Denmark is current. Choosing a country changes the delivery site.

With the list open, move down three times. The reader can hear each country. No page has loaded yet. Choose Sweden and press “Apply country”. Expect one navigation to the Swedish shop. The delivery country there should be Sweden.

## Check

Repeat with a pointer. Try listening to each choice at high zoom. Check that moving past a country never sends an order or loses work.

**Source:** WCAG 2.2, 3.2.2 A, covers unexpected changes of context. ARIA Authoring Practices Guide on comboboxes. The Apply pattern is our craft. See [sources](sources.md).
