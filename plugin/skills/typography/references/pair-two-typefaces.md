# Pair two typefaces

**Use it when** one typeface is not enough, or something should feel warm, handmade, festive or old, and still be read.
**Not when** weight and size already show the difference. One family is enough for most pages.

## Why it goes wrong

A lively typeface is chosen for its mood and then set on `body`. Now the steps of an exercise stand in it too. In a study, students who got exercise steps in a brush typeface expected the exercise to be harder, and were less willing to try it.

## Method

1. **Give each typeface a job.** Reading text gets the plain one. Always choose that first.
2. **The second one gets short words only:** the title, one large number, a signature. Never steps, labels, prices or small text.
3. **Make the difference clear.** Two that are nearly alike look like a mistake. They should differ in build (thick and thin, wide and narrow, drawn and written), and share something, such as the width of the o or the slant of the thin parts.
4. **Match by the height of the small letters,** not by the size. If they stand in one line, set the second to `size × height of A ÷ height of B`. In CSS, `font-size-adjust` does it.
5. **Match the darkness.** Squint. If one looks like a black bar, take a lighter weight.
6. **Look for the warmth elsewhere too:** paper colour, drawings, uneven edges, friendly words. The letters do not have to carry it alone.

![Two typefaces at the same size, and at the same height of the small letters](../assets/figures/same-size-other-height.svg)

## Worked example

"A card with our five yoga exercises for beginners. Warm, made by hand."

| Part | Typeface | Why |
|---|---|---|
| "Five calm minutes" | the handwritten one, 40px | three words, seen as a picture |
| Names of the five exercises | the plain one, bold, 20px | people look for them |
| Steps | the plain one, 18px, line height 1.5 | read from the mat, one metre away |
| Numbers 1 to 5 | the handwritten one, 32px | single large signs |

The hand is also in the crooked frame and the ink drawings. In code: the plain family on `body`, the lively one on `h1` and `.number` only. If it is on `body`, it is wrong.

**Matching heights.** In A the small letters are 0.545 of the size, in B 0.481. Beside A at 18px, B needs 18 × 0.545 ÷ 0.481 = 20.4px.

## Check

- Look at the CSS: which rule holds the lively typeface? It should name short things.
- Cover the title. Can you still follow the steps with wet hands, in poor light?
- Ask someone: "How hard does this look?" That is what the letters change, more than reading itself.

**Source:** Song and Schwarz, 2008, tested with students, told in *Leveraging Data Visualization to Communicate Effectively*. It measured what people expected, not what they did. Pairing rules are craft, ours. See [sources](sources.md).
