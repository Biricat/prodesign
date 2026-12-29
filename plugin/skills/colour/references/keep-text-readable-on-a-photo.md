# Keep text readable on a photo

**Use it when** words stand on a photo, a film, a drawing or a gradient.
**Not when** the text has its own solid ground.

## Why it goes wrong

The words move. At 1280px the headline stands on the dark trees, at 390px on the pale sky. In our own test, a headline had 16 to 1 on a laptop and 1.2 to 1 in the worst place on a phone. And someone will change the photo next month.

## Method

1. **Assume the worst photo.** For light text that is a white one, for dark text a black one. If the text holds then, it holds with every photo.
2. Choose what carries it:
   - a solid panel. Always works, and can be part of the look
   - a dark layer over the photo, equally strong **under the whole text**
   - a calm place in the photo, only if the photo never changes and you checked each width
3. **How strong must the layer be?**

   | | Large text, 3 to 1 | Other text, 4.5 to 1 |
   |---|---|---|
   | White text, black layer | 42% | 54% |
   | Black text, white layer | 36% | 46% |

   Large means from 24px, or from 18.66px if it is bold.
4. **With a gradient,** measure the line where the layer is weakest. If it fades upwards, that is the top line.
5. Give the box a dark ground colour as well. Photos load late, or not at all.
6. **Text with an outline:** a thin outline belongs to the letter. One so wide that it fills the letters counts as the ground.

![A layer that has faded out where the headline starts, and one that holds under all of it](../assets/figures/layer-under-text.svg)

## Worked example

"Quiet houses by the lake", white, on a full-width photo. The layer runs from 70% black at the bottom to 10% at the top.

- On a laptop the headline is one line near the bottom, on about 60%. Fine.
- On a phone it breaks into three lines. The first one now stands on about 35%. On a white photo that is 2.4 to 1.
- **Repair:** 55% under the whole text block at every width, and fading only above it.

## Check

- `prodesign colour <file>` reads each line at several widths and names the worst one.
- It reads the upper part of the page, about 4000px. Look at photos further down yourself.
- Put a white picture in place of the photo, or a black one for dark text, and look again.

**Source:** an auditing guide, craft. Limits and outlines from WCAG. The layer strengths are calculated. See [sources](sources.md).
