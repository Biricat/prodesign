# Check a photo at print size

**Use it when** a photograph, screenshot or painted image will be printed.

**Not when** the entire drawing stays vector. Check its [finest lines](protect-fine-lines-and-white-type.md) instead.

## Method

1. Get the shop's required pixels per inch (ppi) at output size. Include the expected viewing distance for a large print. If the target is unknown, report what the file can deliver and leave suitability open.
2. Record original pixel width and height. Find the crop that actually fills the frame. With proportional filling, compare image and frame shapes. A wide photo filling a square loses width. A tall photo loses height.
3. Divide **retained pixels** on each axis by the matching printed inches. Divide millimetres by 25.4 to get inches. Include any picture area used for bleed. Use the lower result. Check for distortion if the two values differ unexpectedly.
4. If the image falls short, calculate the largest print size at the requested density. Compare that layout with a higher resolution original at the intended size. Adding pixels by software cannot recover missing detail.
5. Inspect the exported image again. Compression or resampling at export can spoil a perfectly adequate source. A PDF/X check alone cannot settle this.

![A wide photograph loses its sides when cropped square. The retained crop has 900 pixels across.](../assets/figures/used-pixels.svg)

## Worked example

A 1,600 × 900 pixel image fills a 127 × 127 mm square on a seed packet display. The crop keeps 900 × 900 pixels. Each side prints at 5 inches.

The result is 180 ppi. Dividing the full width by 5 would give a misleading 320 ppi. This shop requests 250 ppi. Either supply a crop with at least 1,250 pixels each way or reduce the square to 90 mm. At 90 mm the original crop gives 254 ppi.

## Check

Look at the printed detail that matters, such as serrations on the leaf. Report the crop, physical dimensions, achieved density and required density together.

**Source:** Adams and colleagues for print sampling. Jeffery and colleagues on PDF/X. Our crop arithmetic. See [sources](sources.md).
