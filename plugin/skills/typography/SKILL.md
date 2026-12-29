---
name: typography
description: Choose, set and repair type in any language. Use for picking or pairing fonts, sizes, line length, headings that break badly, uneven letter gaps, prices and numbers, lettering, cut-off accents, and text in Arabic, Persian, Hindi, Chinese, Japanese or Korean, also vertical.
---

# Typography

Set the real words first, in every language. Most type faults are words nobody tried: a long German heading, a Vietnamese name, a price with four digits.

The user's words, their brand and the decisions in the project come before anything here. If the project has a typeface, stay with it.

## Tools: run these first

They measure. They do not say whether it is good.

| To | Run |
|---|---|
| See fonts used and signs per line or column at three widths, plus a sheet of hard words | `prodesign type <page>` |
| See a headline, sign or wordmark squinted, small and in one colour | `prodesign proof <file>` |
| See it on paper, as a PDF | `prodesign print <page>` |

On local HTML pages, `prodesign type` checks ink only in horizontal text. Look for cut or touching vertical text and uneven letter gaps by eye.

## Process

1. **Write down four facts:** who reads, where and how far away, how long the text is, which languages and names appear.
2. **Collect the real words,** with the longest heading, the tallest accents, the largest number.
3. **Choose the typeface for the longest text.** A second one only if it has its own job.
4. **Set the reading text:** size, line length, line height, in that order.
5. **Set the levels** above and below it. Few, and clearly different.
6. **Set the details:** heading breaks, numbers, capitals, quotes.
7. **Give each script its own rules.** Open its file below.
8. **Measure and look,** on a phone, on a wide screen, and on paper if it is printed.

## Core rules

- **Reading text keeps its size on a phone.** Only headings shrink. No `vw` in the size of the text.
- **Count the letters in a line.** About 45 to 75. `65ch` gave 72 to 90 in ten typefaces.
- **Steps and instructions stand in plain letters.** Warmth goes into the title, the paper and the pictures.
- **Text needs room for its marks.** Test the tallest and deepest words of each language before you set lines tight.
- **Equal distances do not look equal.** Letters are spaced by the white between them, by eye.
- **Lowercase, Arabic and Hindi get no letter spacing.** Capitals often get a little.
- **Say the language in the code:** `lang="de"`, `lang="zh-TW"`. Hyphens, breaks and the shape of signs depend on it.

## Fault to fix

| What you see | Do this |
|---|---|
| A heading is wider than the phone | Shrink it, set the language, allow hyphens, mark the best break |
| A headline looks unevenly spaced | Even out the white, pair by pair |
| One word alone on the last line | Balance the heading, or change a word |
| Text looks small although the size is right | Compare the height of the small letters |
| Accents or tails are cut | More line height, or room inside the box |
| Some letters in a name look foreign | The font lacks them. Load more of it |
| Columns of numbers jump | Digits of equal width, aligned to one side |
| A tab moves its neighbours when it turns bold | Reserve the bold width |
| Wide holes in lines with two straight edges | Leave the right edge ragged |
| Small € beside a large number looks thin | Give the small part more weight |
| Digits lie on their side in Japanese | Two digits share one square, upright |
| Arabic letters fall apart | No spacing, no splitting into letters |

## Done when

- The real words stand in it, also the longest and the tallest.
- Squinted, the levels are still in the right order.
- At 320px nothing is wider than the page, and the text is as large as on a desktop.
- The font that shows is the font you chose, also for names.
- Every language has its `lang`. A person who reads it has seen it, or you say that nobody has.

## Leave alone

Often taught, not reliable: serifs for paper and sans for screens, a fixed ratio as proof that sizes fit, "body text must look 40% grey", and one typeface or size that is best for older people. The browser already closes the holes between Japanese marks. Leave that to it.

## References

Open only the one or two that match the task. Each holds the method, a worked example with real numbers, and a check.

### Choosing
- [Choose a typeface for a text](references/choose-a-typeface-for-a-text.md)
- [Pair two typefaces, also for a warm or handmade look](references/pair-two-typefaces.md)

### Setting
- [Set sizes and levels, on desktop and phone](references/set-sizes-and-levels.md)
- [Set line length, line height and paragraphs](references/set-line-length-and-paragraphs.md)
- [Break headings well, also long words on a phone](references/break-headings-well.md)
- [Set numbers and prices](references/set-numbers-and-prices.md)
- [Keep accents and names whole](references/keep-accents-and-names-whole.md)

### Letters
- [Even out the gaps in a headline or wordmark, and space capitals](references/even-out-letter-gaps.md)
- [Draw and correct letters](references/draw-and-correct-letters.md)

### Other scripts
- [Arabic and Persian](references/set-arabic-and-persian.md)
- [Hindi and other Indic scripts](references/set-hindi-and-indic-scripts.md)
- [Chinese and Korean](references/set-chinese-and-korean.md)
- [Japanese: lines, headings, notes, small readings](references/set-japanese.md)
- [Japanese from top to bottom: menus, dates, prices](references/set-japanese-vertically.md)

### Looking things up
- [Glossary](references/glossary.md)
- [Sources, and how sure each one is](references/sources.md)
