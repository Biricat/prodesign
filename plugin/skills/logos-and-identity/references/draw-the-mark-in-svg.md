# Draw the mark in SVG

**Use it when** an idea is chosen and has to become a clean drawing.
**Not when** you were given a finished mark. Ask for the original file and do not trace a picture of it.

## Method

1. **Set the frame.** Whole numbers, for example `viewBox="0 0 240 240"`. Leave room at the edges.
2. **Few shapes.** Write down each part and what it is for. What has no answer goes.
3. **Make parts belong together.** Edges that face each other run parallel. Use two or three widths in the whole drawing, not nine. Repeat an angle.
4. **Curves without kinks.** Where a curve goes on, the handle before the point, the point and the handle after it lie on one line. Put points where the curve is highest, lowest or furthest out. Fewer points are smoother.
5. **Corners on purpose.** Sharp, or rounded with one radius. A curve that nearly reaches a corner looks like a mistake.
6. **Gaps are drawn too.** The smallest gap is the first thing that dies. Decide: clearly apart, or clearly joined.
7. **Where a second colour separated two parts**, one colour needs a gap instead.
8. **Look at it.** Open the picture from `prodesign look logo.svg --size 240x240`. It takes the SVG itself. Set the canvas to the width and height where the mark will stand.
9. **Then change one thing** and look again. `prodesign proof new.svg --beside old.svg` shows both. Keep every version.
10. **Clean at the end:** areas and no strokes, nothing hidden, letters as outlines, a `<title>`.

![Three steps of one mark, and equal height by eye](../assets/figures/refine-and-balance.svg)

## Worked example

The H of Haddle Ferry, 220 wide and 180 high.

- **First:** straight posts, hull with sloping ends. The gaps are wedges. Three things that happen to stand together.
- **Second:** the inner edges of the banks lean, 36 over the height of 180. The ends of the hull run parallel. Now the water has one width. But the gap is 5, and `prodesign proof` says: at 32 px 2 parts ran together.
- **Third:** gap 11, more than twice as wide. Nothing closes up at 32 any more. Lower corners of the hull rounded with 12, since a hull is not a brick. The hull 4 higher than the middle, or it seems to sink.

```
M10 30H46L82 210H10Z
M230 30H194L158 210H230Z
M69.6 92H170.4L163.2 128Q160.8 140 148.8 140H91.2Q79.2 140 76.8 128Z
```

Three shapes, 14 points. More than a dozen versions were drawn on the way.

## Check

- Before turning letters into outlines, run `prodesign check logo.svg --size 240x240`. It flags text boxes that cross the frame. Look at the outlines, masks and contrast yourself.
- Follow each outline at ten times the size.
- `prodesign proof <file> --without "#hull"` shows it without one part, if that part has an id. Is something missed? If not, leave it out.

**Source:** gap where colour used to separate: seen in the Highways Agency's marks, page 7. Curves: common craft of type design. The drawing, numbers and tool reports are ours. See [sources](sources.md).
