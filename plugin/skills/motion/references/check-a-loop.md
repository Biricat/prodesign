# Check a loop for jumps and flashes

**Use it when** a repeating clip stalls, a wheel seems frozen or a bright effect keeps coming back.
**Not when** checking whether titles stay on screen long enough. [Measure the readable interval](time-a-title.md).

## Method

1. Inspect the sequence as still frames before playing it. Mark cuts and abrupt changes of light, including saturated red. Count a light change and its opposite as a pair. Check every rolling second across repeated copies, including the join.
2. Prefer to remove flashes. WCAG 2.2 level AAA allows at most three in any second. Level A also permits content below both technical flash thresholds. Use a flash analyser on the full composition at the largest intended size for uncertain cases. Avoid judging a flashing sequence by watching it.
3. Track one feature across the join. If the shape looks identical after a turn, add a visible landmark such as a repair patch on a belt. Check whether it travels in the expected direction.
4. Lay the last two frames beside the first two. Compare distance and direction across all three gaps. An extra copy of the starting picture adds a hold. Keep it only if the pause belongs there.
5. Once flash concerns are resolved, inspect the exported file at its delivery speed. Check automatic playback and [pause controls](work-without-motion.md).

## Worked example

A drawn clockwork dial turns once per second. A tiny screw on the rim makes the turn visible. At 12 frames per second the screw advances 360 / 12 = 30 degrees each frame.

| Frame | 10 | 11 | Next 0 | Next 1 |
|---|---|---|---|---|
| Angle | 300° | 330° | 0° | 30° |

Export frames 0 through 11. Adding a frame at 360° places the screw at the top twice. At the same frame rate that loop lasts 13 / 12 seconds.

![The screw crosses the join once or pauses on a duplicate frame](../assets/figures/dial-join.svg)

## Check

Look for a second hold introduced by the player itself. Compare the exported frame sequence with what appears during playback.

**Source:** WCAG 2.2 flash criteria, Lutz on visible rotation and our frame count. See [sources](sources.md).
