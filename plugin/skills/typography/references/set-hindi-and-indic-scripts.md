# Set Hindi and other Indic scripts

**Use it when** text or names are in Hindi, Marathi, Bengali, Tamil, Kannada, Punjabi or a related script.
**Not when** Indian names are written in Latin letters. Then the usual rules hold.

## Why it goes wrong

Code treats these scripts as a row of letters. The unit is the **syllable**: one or more consonants tied together, with the vowel sign around them. क्षि is one unit made of four characters. Cut inside it, and a broken sign is left.

## Method

1. **Set the language:** `lang="hi"`, `lang="bn"`, `lang="ta"`.
2. **Never cut by character.** No `name[0]`, no `slice(0, 1)`, no `split('')`. Take `Intl.Segmenter` with `granularity: 'grapheme'`, then join pieces that end in the tying sign with the next one.
3. **Spacing is 0.** If a design must be spaced, put the space after each syllable.
4. **Give it height.** Signs stand above the top line and below the letters. The hardest group we tried reached over 1.5 times the size, usual English 0.93.
5. **Test with hard words:** `र्स्त्र्यौं द्ध्र्यु ट्ठ्यू`, not with नमस्ते.
6. **Beside Latin,** match by the top line of the Hindi letters and the height of the small Latin ones, by eye. Then check the darkness.
7. **Line ends:** no line begins with । or ॥. Keep 10,000 and 12:59 whole.
8. **A large first letter** is the whole first syllable, over two to four lines. Its top line meets the top line of the first row. If the syllable is very wide or deep, do without.
9. **Stress** with weight. A slant is not part of the tradition as far as our source shows.

## Worked example

Round avatars for a member list. The draft takes `name[0]`.

| Name | `name[0]` | Segmenter | Wanted |
|---|---|---|---|
| क्षितिज | क | क्षि | क्षि |
| प्रिया | प | प्रि | प्रि |
| स्कूल | स | स्कू | स्कू |
| ಪ್ಪ (Kannada) | ಪ | ಪ್ | ಪ್ಪ |
| ஸ்ரீ (Tamil) | ஸ | ஸ் | ஸ்ரீ |

The last two show why the second step is needed:

```js
function firstSyllable(name, lang) {
  let out = '';
  for (const { segment } of new Intl.Segmenter(lang, { granularity: 'grapheme' }).segment(name.trim())) {
    if (out && !/^\p{L}/u.test(segment)) break;   // a space or a dot: the syllable is over
    out += segment;
    if (!/[\u094D\u09CD\u0A4D\u0ACD\u0B4D\u0BCD\u0C4D\u0CCD\u0D4D]\u200D?$/u.test(segment)) break;   // ends in a tying sign: go on
  }
  return out;
}
```

Try it with an initial and a dot as well: க். குமார் must give க் and not take the dot or the space along. In Tamil the sign often ends a syllable for real. For a word such as அக்கா the first piece is அ, so nothing changes. For a name that begins with a tied pair, ask a reader.

A wide syllable needs room. स्कू touches the edge at 66% of the circle's width, a Latin M at 100%. So start at 40%, not at 50.

## Check

- `prodesign type <page>` warns about bare signs and shows hard words in your styles.
- Search the page for ◌, a dotted circle. It means a sign has lost its letter.
- Look at the tallest and the deepest word in a cut box.
- A person who reads the script has looked at it.

**Source:** W3C, *Indic Layout Requirements*, a draft. Tall forms: *Design With FontForge*. The avatar and its numbers are ours, tried in Chrome. No fluent reader has checked the Tamil and Kannada examples. See [sources](sources.md).
