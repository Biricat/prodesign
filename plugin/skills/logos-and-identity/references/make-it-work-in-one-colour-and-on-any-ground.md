# Make it work in one colour and on any ground

**Use it when** the mark is printed in one ink, stamped, stitched, engraved or cut, or stands on dark, coloured or busy ground.
**Not when** the owner supplies approved one-colour files. Use those.

## A. One ink

1. Make the version **by hand in solid black**. A grey copy turns a pale accent into dirt.
2. **Where two colours met, cut a gap.** Otherwise the shapes flow together.
3. Try where the ink lies: all solid, or part solid and part line, or white on a solid field.
4. **Reversed** is a second look, not a swap. White on black looks heavier, so thin gaps close up sooner.

**Example.** A mark has a red sun behind a blue hill. In one ink they become a lump. Cut a strip of ground between them, as wide as the thinnest line of the mark, and check that it survives small.

## B. Any ground

1. Allow few pairs: dark mark on light, light mark on dark. Measure them, 3 to 1 at least.
2. **On a photo** look along the *whole* mark, since one bright spot under one letter is enough to lose it. Move the mark, or calm the photo there.
3. **On stripes or pattern** put it on a solid panel with its own room around.
4. No white outline to save it. That is a different logo.

**Example.** Haddle Ferry: red `#8F2F1F` on limewash `#F3EFE6` has 7.0 to 1, limewash on river green `#1F3B3A` 10.5. Red on river green has 1.5, so that pair does not exist. On the van's striped door the white mark stands on a black panel.

![Square, circle, and three grounds](../assets/figures/square-circle-ground.svg)

## C. Thread, metal, stencil

1. Ask the maker for two numbers: **thinnest line and narrowest gap**, in millimetres. They depend on machine and cloth.
2. Turn your thinnest parts into millimetres at the real size, and compare.
3. Too thin? Use the small version, or make the thing larger.
4. In a **stencil** the inside of a closed letter falls out. It needs bridges.
5. Ask for one trial piece before a hundred.

**Example.** The gap in the Haddle mark is 5% of its width. On a cap at 40 mm that is 2 mm. On a sleeve at 15 mm it is 0.75 mm. The embroiderer in this example says 1 mm, so everything under 20 mm wide gets the small version. It has a gap of 8%, which is 1.2 mm at 15. As a stencil, 300 mm wide on the hut, the gap becomes a bridge of 15 mm and holds.

## Check

- `prodesign proof <file>` shows ink on paper and reversed.
- `prodesign proof logo.svg --on "#1F3B3A"` puts river green behind the mark. It shows through transparent parts only.
- Copy it on an office machine, twice. Is it still the same mark?

**Source:** solid black or white files and even ground: Highways Agency, pages 7, 9 and 94. The gap: seen there on page 7. Where the ink lies: Crane, 1900. 3 to 1 is the WCAG limit for graphics, which does not bind logos. Contrasts and millimetres are calculated, the 1 mm is made up. Inks: see the skill `packaging-and-print`. See [sources](sources.md).
