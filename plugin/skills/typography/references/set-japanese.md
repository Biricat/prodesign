# Set Japanese

**Use it when** Japanese runs from left to right: articles, headings, notes, small readings over the signs.
**Not when** it runs from top to bottom. See [Japanese from top to bottom](set-japanese-vertically.md).

## Method

1. **Set `lang="ja"`** and a Japanese font order. Without it, some signs appear in their Chinese form.
2. **Text:** at most about 40 signs in a line, so `max-width: 38em` or less. Line height 1.5 to 2, near 2 above 35 signs. Letter spacing 0.
3. **Headings break between phrases.** A name is not split, and a line does not start with は が を に の と. Use `word-break: auto-phrase`, and mark the phrases yourself where it matters. Line height 1.33 to 1.5, **also on wide screens**. Do not tighten it to 1.2 as for English.
4. **Quotes are 「 」,** and 『 』 inside them.
5. **Brackets in a Japanese sentence are the wide ones, （ ）,** also around a foreign word. The narrow ( ) belong inside an English phrase or code.
6. **A note number stands before the mark:** です¹。 and not です。¹ If the note is about the sentence, that means directly before 。
7. **Stress with weight,** or with dots **over** the signs. No slant.
8. **Latin words and digits:** one way of leaving a gap, as in Chinese. None beside a mark.
9. **Small readings (furigana):** half the size of the text. Give one to every sign of a word, not to the hard one only. Leave the room between **all** lines from the start.

## Worked example

**Notes and brackets.** "We bake with rye from the region (Alb-Dinkel). The mill is from 1890." with two notes.

```html
<p lang="ja">当店のパンは地元のライ麦（<span lang="de">Alb-Dinkel</span>）で焼いています<sup><a href="#n1">1</a></sup>。製粉所は1890年のものです<sup><a href="#n2">2</a></sup>。</p>
```

Look at the four places: （ and ） are wide, each number stands directly before 。 and after the whole sentence. The usual slip is `(Alb-Dinkel)` with narrow brackets and the number in the middle of the sentence.

The word itself deserves a question: Dinkel is spelt, not rye. Say so.

**A heading.** 春の野菜を使ったやさしいスープの作り方, 28px in 250px of room:

- by default: 春の野菜を使った / やさしいスープの作 / り方. The last word is cut
- with `auto-phrase`: 春の野菜を使った / やさしいスープの / 作り方

**Readings.** 20px text, some lines with furigana. At line height 1.4 one of the lines stood 30px apart and the others 28. From 1.6 on all were equal. We take 2, so the readings also have air.

## Check

- `prodesign type <page>` prints the signs per line and the line height.
- Search the source for `。<sup>` and for `(` right after a Japanese sign.
- Is the first reading on the page cut off at the top?
- Read the headings at 320 and 1280px, line by line.
- A person who reads Japanese has looked at it.

**Source:** W3C, *Requirements for Japanese Text Layout*, which follows a Japanese industry standard and describes books. `auto-phrase` is our addition. Tried in Chrome. See [sources](sources.md).
