# Make a layout hold on a phone

**Use it when** a page has to work from about 320 pixels up to a wide screen.
**Not when** you build an app for phones only. See the skill `mobile-apps`.

## Method

1. **Write the order in the code first**, as it makes sense when read aloud: a heading before its text, a label before its field, a picture with its own text. Move things with the layout only where the order does not matter.
2. Begin narrow, in one column. Is level 1 still first?
3. Make it wider and watch. Change the layout **where the content needs it**, not at the widths of known devices.
4. **Nothing gets lost.** What a wide screen shows must be reachable on the phone, and more room may never show less.
5. **Only the wide part scrolls.** A table, a chart or code gets a box of its own. The page never moves sideways.
6. Two things in a row, one of them a name? Let them wrap when they do not fit, `flex-wrap: wrap`, and not at a fixed width.
7. Use a grid that needs no widths: `repeat(auto-fill, minmax(min(100%, 280px), 1fr))`. The `min(100%, …)` keeps it from overflowing on narrow screens.
8. Go through every change of layout: one pixel before, one pixel after.
9. **Two more tests, and they are not the same.** Zoom the whole page to 400% in a window 1280 wide: that gives the room of 320 pixels. Then go back and enlarge **only the text** to 200%: the boxes keep their width and the words need twice the room. A page can pass one and fail the other.

## Worked example

A price table with six columns: name, size, material, stock, price, delivery.

- **Hiding three columns** on the phone would be the quick way. Stock and delivery are exactly what people ask for there.
- **If people compare rows:** keep the table, let it scroll in its own box, and hold the first column. Give the box a name and let the keyboard reach it: `<div role="region" aria-label="Prices" tabindex="0" style="overflow-x:auto">`.
- **If people look for one product:** make each row a small card, with the name as a heading and five lines, each with its label.
- Here people ask "Is the oak one in stock?" So: cards on the phone, the table from the width at which all six columns fit.
- **Count:** six things in the table, six on the card.

## Check

- `prodesign check <page>` finds overflow at 320 and 1280. The widths in between you have to try yourself.
- Pull the window slowly from wide to narrow. Where does it hurt before it changes?
- Go through the page with the Tab key. Does the focus jump about?

**Source:** WCAG 1.3.2 and 1.4.10, a standard. Android for "more room never shows less", craft, for the web our step. NHS for the wrapping, live since 2025. See [sources](sources.md).
