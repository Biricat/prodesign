# Deliver icons with their names

**Use it when** sending assets to another person, reviewing exports or checking a silent button or a repeated announcement.  
**Not when** the project already supplies a working component for this use. Reuse it and check it in place.

## Method

1. Keep an editable master. Give each export the project name for the object, size and variant. Record its permitted uses, source, version and any required credit.
2. Export in the requested format. In SVG keep a complete `viewBox` with left edge, top edge, width and height. Keep the same box across states. If a renderer needs strokes converted to shapes, do it on a copy. Check holes and crossings before changing how fills work.
3. Reopen the result at final size in the receiving app. Compare against the master on the same ground. Then switch grounds. Check clipping, filled holes, changed line widths and stray background patches.
4. List each use and its meaning. Hide a picture from assistive tools if it repeats the button text. If it carries information on its own, provide equivalent words. Name each control and document any state it reports.
5. Verify the assembled control with `accessibility`. Inspect the announced name, role and state. Check the visible wording too.

## Worked example

A library ships `printer-20.svg` with `viewBox="0 0 20 20"`. The kiosk also needs a bitmap 2 pixels per layout unit. Export 40 by 40 pixels for the same 20 unit slot.

The visible words “Print receipt” name the button. Put `aria-hidden="true"` on the redundant inline SVG. In a toolbar with pictures alone, give the button the accessible name “Print receipt”. Keep a visible label if the picture could mean printer status.

For a heart beside a book, choose one pattern.

- **Toggle.** Keep the name “Favourite”. Set `aria-pressed="false"` for the empty heart and `aria-pressed="true"` for the filled one.
- **Action button.** Change the label from “Add to favourites” to “Remove from favourites” after saving. Omit `aria-pressed`.

## Check

- Does each button announce its name once? Check before and after pressing.
- Does the downloaded file work outside the editor? Record any platform still unchecked.

**Source:** WCAG 2.2 covers names and alternatives. W3C's Button Pattern explains toggles. GOV.UK Icons covers handoff. The export checks and library are ours. See [sources](sources.md).
