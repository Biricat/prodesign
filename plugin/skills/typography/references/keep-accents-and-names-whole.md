# Keep accents and names whole

**Use it when** text stands tight, in a box that cuts, or in a font you load yourself, and names or languages may vary.
**Not when** the words never change, you have seen them, and nothing is cut.

## Why it goes wrong

Tight titles are tried with "Summer sale". Then comes "Ở ĐẤY" and its hooks are cut, or a member called Łukasz gets one letter from another font. Nobody mentions it, because nobody knew the languages would come.

## Method

1. **Ask, or look: which names and languages can appear here?** A shop that ships abroad and any list of people need more than A to Z.
2. **Test the hardest words,** not usual ones:
   - Latin: `ÅÉÑ gjpq`, Vietnamese: `Ở ĐẤY ẨM ỨỚT Ngữ gỵ`
   - Hindi: `र्स्त्र्यौं द्ध्र्यु ट्ठ्यू`, Arabic: `إلى مُؤَسَّسَةٍ`
   - names: `Łukasz Nguyễn`, `Şahin`, `Đặng`, `Þór`
3. **Make room.** In a box that cuts (`overflow: hidden`, `line-clamp`), raise the line height and add padding **above**. With `line-clamp`, padding below lets the accents of the hidden line peep in. We saw it.
4. **Do it per language** if the room looks too large elsewhere: `h3:lang(vi) { line-height: 1.35 }`.
5. **For your own font files:** you control all words, then keep only the signs you use. Others type the words, then keep all the letters of the font, split into parts that load when needed.
6. **Name a fallback of similar height and width,** so that a missing sign does not shout.
7. **Let people change the spacing.** Buttons and cards grow with their text: `min-height` and padding, no fixed `height`.

## Worked example

Product titles in two lines, `line-height: 1.05`, cut after the second. How far do letters reach, as a share of the size? Measured with the fonts of one computer:

| Words | Above the line | Below | Together |
|---|---|---|---|
| Usual English | 0.72 | 0.21 | 0.93 |
| Vietnamese, first font | 0.91 | 0.21 | 1.12 |
| Vietnamese, second font | 1.04 | 0.22 | **1.26** |
| Usual Hindi | 0.87 | 0.33 | 1.20 |
| Hardest Hindi | 0.92 | 0.58 | **1.50** |

At 1.05 the English title is safe and all others touch or lose something. The repair: 1.2 for all, 1.35 for `:lang(vi)`, 1.6 for `:lang(hi)`, and `padding-top: 0.15em` on the box that cuts. That holds usual Hindi. The hardest group in the last line would need about 1.9, so decide with someone who knows the product names. Your fonts have other numbers. Measure them.

## Check

- `prodesign type <page>` prints the room above and below, warns about cut ink, and ends with a sheet of hard words in your own styles. Open that sheet.
- In the same list: does a name show two font families?
- Set line height 1.5, paragraph gap 2em, letter spacing 0.12em and word spacing 0.16em, all at once. These are the values people must at least be able to set for themselves without losing anything. They are a test, not a design. Nothing may be cut or covered. If a language does not use one of them, such as space between letters in Hindi or Arabic, only the others count.

**Source:** WCAG 1.4.12 is a standard. Loading by who controls the words: Web Sustainability Guidelines, a draft. Tall and deep forms: *Design With FontForge*, the W3C drafts, Johnston. Craft. The numbers are ours. See [sources](sources.md).
