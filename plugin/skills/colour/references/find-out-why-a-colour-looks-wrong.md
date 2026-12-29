# Find out why a colour looks wrong

**Use it when** someone says "that is not our green", "it looks darker there" or "make it match".
**Not when** the two were not measured the same way, such as a phone photo and a file. Get two files first.

## Method

1. **Read both values** before you change anything.
2. **They are equal.** Then the surroundings do it. A colour looks darker beside white and lighter beside black.
   - Say so, and show both on the same ground.
   - If they should *look* equal, change one of the two a little, in place and by eye. There is no formula.
   - If they must *be* equal, such as a logo, leave them.
3. **They differ.** Say **how**, on three scales: lighter or darker, redder or greener, yellower or bluer. "12% off" tells nobody what to change.
4. Correct the largest of the three. Look again.
5. **On paper** ask three more things: which profile, which paper, which light. The same file differs with each.

![The same green on white and on black](../assets/figures/same-green-two-grounds.svg)

## Worked example

"Our green `#2F8F5B` looks darker in the white header than in the dark footer. Please fix it so that both look the same."

- Both are `#2F8F5B`. Nothing is broken, and "fixing the value" would make them differ.
- The answer: "Both are the same green. White makes it look darker, the dark footer lighter. I can lift the one in the header a little so they look alike. Then they are no longer the same value. Which do you want?"
- A first try for the header is a small step in lightness, about 0.03 in OKLCH: `#399864`. Judge it in the header, not beside the other one.

## Check

- `prodesign colour a.png b.png` prints the values and shares of both.
- Cover the surroundings with grey. Do they match now?

**Source:** *Graphic Design and Print Production Fundamentals*, measured. The step of 0.03 is ours, a place to start. See [sources](sources.md).
