# Make the small version

**Use it when** a logo has to work as a favicon, in a tab, on a stamp, a button or a pen, or when it is "unreadable" there.
**Not when** the mark is approved and may not be changed. Ask the owner for the official small version first. If there is none, propose one and get a yes.

## Why it goes wrong

At 16 pixels thin lines turn grey, gaps fill up and letters become dots. Draw it again for that size.

## Method

1. **See what dies.** `prodesign proof logo.svg --at 24` checks 24 pixels as well as 64, 32 and 16. Give the short side of the frame in whole pixels, 1 to 256. Red shows losses at 16.
2. **Choose what stays.** Keep one shape, a letter or part of the picture. Drop names, mottos, thin rings, dates and inner lines.
3. **Draw it new in the real grid**, `viewBox="0 0 16 16"`. Long edges on whole numbers. No line and no gap under 1 pixel, better 1.3 or more.
4. **Use the room.** At this size the drawing may go to the edge.
5. **Think of the tab.** It can be light or dark. A solid square or circle of your own behind the mark is safe on both.
6. **Compare at 16.** Open the proof for each version and compare the two marks at 16 pixels, before enlargement.
7. **Set the border** where the small one takes over, in pixels and in millimetres, and write it into the guide.
8. **Look at the real place**, a browser with twelve tabs, not a big white page.

![The same mark in 16 pixels: made small, and drawn for it](../assets/figures/small-version.svg)

## Worked example

Haddle Ferry. The mark is simple, three shapes, and still fails.

- **Full drawing:** the banks fill a square frame 220 wide. At 16 pixels the gap of 11 becomes 16 × 11 ÷ 220 = 0.8 of a pixel. Empty room around the mark would shrink it further. The hull joins the banks.
- **New drawing:** banks 3 pixels wide at the top and 5 at the foot, hull 4 high, gap 1.3. No round corners, since nobody can see them.
- **`prodesign proof` again:** nothing closes up at 64, 32 or 16.
- **The border:** the gap reaches 1 pixel at a width of 20. To be safe, the small one is used below 24. For thread, ask the embroiderer for the narrowest gap that stays open, and add some. The 20 mm in the guide are a guess until a sample is stitched.

In the page:

```html
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" sizes="any" type="image/svg+xml">
<link rel="apple-touch-icon" href="/icon-180.png">
```

## Check

- Show it at real size to someone who knows the full logo: "Whose is this?"
- Does it look like something else now, such as a menu, a battery or a warning?

**Source:** fewer details, same general form: *The Principles of Ornament*, 1896. GOV.UK has its own small crown for below 16 pixels. The three lines are the set that GOV.UK and the NHS use. The 1 pixel is calculated, the rest craft. See [sources](sources.md).
