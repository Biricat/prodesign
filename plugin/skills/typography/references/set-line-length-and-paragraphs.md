# Set line length, line height and paragraphs

**Use it when** people read more than a few lines: articles, guides, letters, terms.
**Not when** it is a label, a table or code. Chinese, Japanese and other scripts have their own numbers: open their file.

## Method

1. **Set the size first.** The other values follow from it.
2. **Then the width, by counting.** About 45 to 75 letters and spaces in a line, 40 to 50 in several columns. On a phone you get what fits, and that is fine.
3. **Do not trust `ch`.** It is the width of the zero, and most letters are narrower. Start with 28 to 30 `em` and count.
4. **Then the line height.** Longer lines need more. Start at 1.5 for 60 to 75 letters, 1.4 for short lines. Judge it by the way back: read across two lines. If you land on the wrong line, the lines are too long or too tight.
5. **Mark a paragraph once.** A gap, or an indent of about 1em. Never both. With indents, the first paragraph after a heading has none.
6. **Leave the right edge ragged.** Two straight edges only in wide columns, with hyphens on and the language set.
7. **If the edges must be straight,** compare the spaces with the word "the". A space as wide as that is a hole.

## Worked example

Guide pages at 18px. The draft says `max-width: 65ch`.

We set the same text in ten common typefaces and counted:

| Width | Letters in a middle line |
|---|---|
| `65ch` | 72 to 90 |
| `36em` | 69 to 87 |
| `33em` | 64 to 80 |
| `30em` | 56 to 72 |
| `28em` | 52 to 66 |

(The `em` rows are from four of the ten.) So `max-width: 30em` is a better start. At 18px that is 540px.

On a phone with 350px of room: 48 letters at 16px, 42 at 18px, 36 at 20px. No setting needed.

**Straight edges.** The same text at 16px, where a space should be 4.4px wide:

| Column | Widest space |
|---|---|
| 560px | 7.6px |
| 300px, with hyphens | 13px |
| 180px, with hyphens | 19.4px. "the" is 22px wide |

So a newsletter in three narrow columns gets ragged edges, or hyphens and a wider column. Hyphens alone did not save the narrowest one.

## Check

- `prodesign type <page>` counts the letters of each line at three widths and prints the middle value. Look at the wide one, and check a tablet yourself.
- Read three paragraphs aloud from the screen. Did you lose the line?
- Turn a printed page upside down. White rivers running down are holes in the lines.

**Source:** 45 to 75 is custom, from Bringhurst through *The Elements of Typographic Style Applied to the Web*. It is no limit: *Graphic Design for Course Creators* reports the fastest reading at 95. Holes: *Multimedia Communications*. The way back to the next line: Gress. The counts are our measurements. See [sources](sources.md).
