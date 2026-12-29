# Measure text on a plain ground

**Use it when** text, an icon or the edge of a field stands on one even colour, and someone asks whether it can be read.
**Not when** a photo or a gradient is behind it. Then see [keep text readable on a photo](keep-text-readable-on-a-photo.md).

## What the number means

Contrast compares how much light two colours send out, weighted the way eyes see it. That is called relative luminance. Green counts most, blue least. The result runs from 1 to 1 (equal) to 21 to 1 (black on white). It says nothing about hue, so a red and a green can have 1.1 to 1.

## Which limit

| What | At least |
|---|---|
| Text | 4.5 to 1 |
| Large text: from 24px, or from 18.66px if it is bold | 3 to 1 |
| Icons, field edges and other parts people need to use something | 3 to 1 |
| Switched-off parts, pure decoration, logos | no limit |

The size is the one on the screen, after the page has been made narrow. A heading of 28px that becomes 20px on a phone is no longer large unless it is bold.

## Method

1. Find the **real** ground. A box may be see-through, and then the colour behind it counts.
2. Measure text and ground together, never a text colour alone.
3. Too low: move the lightness of the text, keep its hue. Go a little past the limit, so that a later change does not break it.
4. Do the same for quiet text, the hint inside a field, errors, links in a line of text, and every hover.
5. Repeat for the dark version.

## Worked example

A hint in 15px, grey `#8A8F98` on white: **3.2 to 1**. That would do for a large heading, not for a hint. The same grey, darker: `#6A6F78` has **5.05 to 1** and still looks quieter than the text around it, because that one is nearly black.

## Check

- `prodesign check <page>` opens the page at a phone and a desktop width and names text that is too weak on its ground.
- Look at the smallest and palest text on a phone in daylight.

**Source:** WCAG 1.4.3 and 1.4.11, a standard. The example is calculated. See [sources](sources.md).
