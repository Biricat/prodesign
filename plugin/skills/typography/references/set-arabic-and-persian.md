# Set Arabic and Persian

**Use it when** Arabic or Persian appears, alone or beside another script.
**Not when** the language is Urdu in its hanging style. We have no source for that. Ask someone who reads it.

## Method

1. **Set direction and language in the page:** `<html lang="ar" dir="rtl">` or `lang="fa"`. In CSS write `margin-inline-start`, not `left`. Put names and codes in another script into `<bdi>`.
2. **Choose a face that is drawn for the language.** Persian needs پ چ ژ گ. Look at the word in it, never at single letters.
3. **Letters stay joined.**
   - `letter-spacing: 0`, also in headings, labels and buttons
   - one coloured letter: a plain inline `span`
   - moving text: by word or line, never each letter in its own `inline-block`
4. **Match the size by eye** beside Latin. Arabic often looks smaller at the same size. Try it larger, in steps of 5%.
5. **Give it height.** Vowel marks and deep tails need more room than Latin. Measure the ink, then set the line height.
6. **Stress with weight or colour,** not with slant or capitals. There are none.
7. **Pale or outlined words:** a colour with transparency shows dark joints. Use a solid pale colour, or `opacity` on the whole element. For an outline: `paint-order: stroke fill` with a solid fill.
8. **Straight edges:** spaces alone tear holes. Align to the start unless the program can stretch the joins.
9. **Digits by country:**

| Where | Digits | Code |
|---|---|---|
| Morocco, Algeria | 0 1 2 3 4 5 6 | U+0030 |
| Egypt, Saudi Arabia, Iraq | ٠ ١ ٢ ٣ ٤ ٥ ٦ | U+0660 |
| Iran, Afghanistan | ۰ ۱ ۲ ۳ ۴ ۵ ۶ | U+06F0 |

4, 5 and 6 differ between the last two. Many products use 0 to 9 everywhere. Ask what these people use, then keep to one.

## Worked example

A shop writes "from 456,789" for customers in Iran, and moves the slogan in, letter by letter.

- The number: `new Intl.NumberFormat('fa-IR').format(456789)` gives ۴۵۶٬۷۸۹. With `ar-EG` it gives ٤٥٦٬٧٨٩, which looks nearly right and is the wrong set. With `ar-MA` it gives 456.789.
- The slogan: with each letter in its own box, مست was 198px wide instead of 172, and in pieces. Now each word fades in as a whole. The English version may still move by letter.
- The label "جدید" had `letter-spacing: 0.08em` from the English style. One line takes it away: `:lang(ar), :lang(fa) { letter-spacing: 0 }`.

## Check

- `prodesign type <page>` finds words split into boxes, mixed digits and see-through joints.
- Enlarge one word to 300%. Every join is closed, no dark spots.
- Look at a line with a Latin name, a number and a bracket. Is the order right?
- A person who reads the language has looked at it.

**Source:** W3C, *Arabic and Persian Layout Requirements*, a draft that describes books. The CSS ways and the widths are ours, tried in Chrome. Matching the size is craft. See [sources](sources.md).
