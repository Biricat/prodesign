# Fit the mark in a square and a circle

**Use it when** the mark becomes a profile picture, an app icon, a sticker or a round sign.
**Not when** the ground is meant to be cut. A full colour behind the mark has to run past the edge.

## Why it goes wrong

One square picture is uploaded everywhere. The circle takes the corners, and with them the first and last letter. Or the mark gets so small, to be safe, that nobody sees it.

## Method

1. **Take out the words.** The name already stands next to a profile picture. Use the mark, a letter, or the small version.
2. **Let the ground fill the whole square**, without round corners of your own. The place cuts them.
3. **Calculate the largest size in the circle:** the diagonal of the mark may not be longer than the diameter. For a mark `w` wide and `h` high its height is at most `h / sqrt(w*w + h*h)` of the diameter. Then take about four fifths of that, for room.
4. **Give the square its own size.** There the mark may be larger than in the circle.
5. **Place it by eye.** The middle of the box is only the start. See [balance a mark by eye](balance-a-mark-by-eye.md).
6. **If you may redraw:** bring out the corners of the idea for the square and its round side for the circle. A tall plant seen from above is a round star of leaves.
7. **Platforms cut differently** and change their rules. Read the current page of the platform for the zone that is never cut.
8. `prodesign proof <file>` shows square and circle and says how much ink the circle takes.

![In a square, cut by a circle, and whole in the circle](../assets/figures/square-circle-ground.svg)

## Worked example

Haddle Ferry, mark 220 wide and 180 high.

- **Diagonal:** the root of 220 × 220 plus 180 × 180 is 284. So at most 180 / 284 = 63% of the diameter. The tool says 64%.
- **In the square** the mark stands at 68% of the height, and its width is 83%.
- **The same picture in the circle:** the four outer corners are gone.
- **For the circle:** four fifths of 63% is 50%. A round picture of 400 pixels gets a mark 200 high and 244 wide.
- One file for both? Then 50%, and the square looks a little empty. Better two files.

A long name is not saved by this. "Friends of the Lower Weir Allotments" in three lines in the circle has capitals of about 3 pixels when the picture is shown at 40. Take the picture alone.

## Check

- Look at it at 40 pixels, in a list with other people's pictures.
- Is anything cut that the mark cannot do without?

**Source:** corners for the square and roundness for the circle, and the plant from above: Crane, 1900, and Dresser, 1870s, about ornament. The calculation is ours. Four fifths is a place to start. See [sources](sources.md).
