# Make several hues equally strong

**Use it when** tags, categories, people or chart series should weigh the same.
**Not when** one of them should lead, or when the shade shows an amount.

## First: is there an order?

- **No order** (countries, teams): different hues, similar weight. Light to dark would say "less to more".
- **An order** (ages, amounts): one hue from light to dark. Then this page is the wrong one.

## Why it goes wrong

The same HSL numbers do not look the same. In HSL, pure yellow and pure blue both have a lightness of 50%. In OKLCH they are 0.97 and 0.45. And a screen cannot show every hue equally strong. If you ask for more than a hue can do, the browser changes it without a word.

## Method

1. Work in OKLCH. Choose **one lightness** for all, to suit the text on it.
2. Choose **one chroma** that every hue can reach there. The weakest hue sets the limit:

| Lightness | Highest shared chroma in sRGB |
|---|---|
| 0.95 | 0.023 |
| 0.80 | 0.100 |
| 0.65 | 0.110 |
| 0.50 | 0.085 |
| 0.30 | 0.051 |

3. Spread the hues. Move one a little if two are hard to tell apart.
4. Add a word, a sign or a pattern. Eight hues are too many to remember, and some people cannot tell them apart.

![Eight tags with one lightness and one chroma, above the same eight with too much chroma](../assets/figures/equal-strength.svg)

## Worked example

Eight tags with dark text, all `oklch(0.80 0.09 H)`:

`#F2A7A6` `#E6B27F` `#C1C37E` `#8ECFA4` `#71D0D5` `#8CC4F4` `#BCB4F4` `#E3A8D5`

Text `#1F1F1F` has between 8.5 and 9.2 to 1 on all of them. Ask for lightness 0.65 and chroma 0.18 with the same eight hues, and five of them do not exist in sRGB: 65, 110, 155, 200 and 245. The browser would make them duller, and the set would be uneven.

## Check

- `prodesign colour --steps` prints the limits.
- Look at the set in grey. All tags should be nearly the same grey.
- Look at real words in them, with one very long and one very short.

**Source:** the idea is Munsell's, 1907, made for paint. The numbers are calculated for screens. Groups without an order: a textbook on charts. See [sources](sources.md).
