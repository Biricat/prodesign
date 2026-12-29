# Even out the gaps in a headline or wordmark

**Use it when** a headline, sign, title or name looks unevenly spaced, or stands in capitals.
**Not when** it is running text. A good font has its gaps built in. Arabic and Hindi are never spaced out.

## Why it goes wrong

Someone sets one `letter-spacing` for all. But the eye sees the **white between** the letters, not the distance between their edges. Next to T and A, or L and O, much white opens up. Between R and I there is little.

## Method

1. **Look at the word small and squinted,** or upside down. Which letters stick together, where is a hole?
2. **Is the font's own kerning on?** `font-kerning: normal`. Try this before you do anything by hand.
3. **Find the pair that cannot get closer.** Often a T or an L is in it. It sets the measure: open the others up to it, instead of squeezing everything. In a drawing you can also change a neighbour, such as a longer leg on the R.
4. **Go through the word three letters at a time.** Is the middle one in the middle?
5. **The order that is nearly always right:** two straight letters stand furthest apart (HI), a straight and a round one closer (HO), two round ones closest (OO), open and slanted ones closest of all (TA, LO, AV).
   A start for drawn lowercase: the gap between straight letters is the white inside the m, between two round ones two thirds of it.
6. **Set the correction** on single letters: in CSS a `span` with its own `letter-spacing`. It adds space **after** the letter. In a drawing, move the shapes.
7. **Then look again, at the real size.** Large words can stand closer than small ones.

**Capitals.** A word or a short line in capitals gets 5 to 10% of its size (`0.05em` to `0.1em`). Lowercase gets nothing. The last letter also gets its space, so centred words sit too far left: take it away with a negative margin.

![The name RITALO with equal distances and with equal white](../assets/figures/even-gaps.svg)

## Worked example

RITALO, drawn 140 units high. The white of a pair was measured as an average over the height, going at most 45 units into each open letter.

| Pair | Gap 20 everywhere: white | Gap by eye | White now |
|---|---|---|---|
| R I | 33 | 40 | 53 |
| I T | 52 | 22 | 54 |
| T A | **74** | 0 | 54 |
| A L | 43 | 30 | 53 |
| L O | **71** | 10 | 61 |

Above, the name fell into RIT, AL and O. The word did not get wider: 654 and 656 units. L and O could go closer still by the numbers, but their feet would touch. There the eye decides.

## Check

- `prodesign proof <file>` shows it squinted and small. It should be one even grey band.
- Turn it upside down, or mirror it. Uneven gaps stand out when you cannot read the word.
- Does it still hold on a phone, at a third of the size?

No prodesign command measures these gaps yet. The picture is the check.

**Source:** Johnston (pairs of straight and round), Brown 1921 (the m, three letters at a time). Capitals: Bringhurst, through *The Elements of Typographic Style Applied to the Web*. All craft. The numbers in the example are ours. See [sources](sources.md).
