# Break headings well

**Use it when** a heading takes two lines or more, holds long words, or is wider than the phone.
**Not when** it is running text. There the browser breaks well enough.

## Method

1. **Take the real headings,** the longest first. In German, Finnish or Dutch look for the longest word, not the longest heading.
2. **Break by meaning.** Keep together what is said in one breath: a name, a number and its unit, an article and its noun. Use a fixed space (`&nbsp;`) for "5 km" or "Lake Ammer".
3. **Even out the lines** with `text-wrap: balance`. It avoids one lonely word at the end. It knows no meaning, so look.
4. **Do not use `<br>`** for headings that change width. It breaks twice on a phone.
5. **Does the longest word fit at 320px?** If not, in this order:
   - make the heading smaller on phones
   - set the language and `hyphens: auto`
   - mark the best seam by hand with `&shy;` in the words that matter most, and set those headings to `hyphens: manual`. With `auto`, Chrome ignored our seam and took its own
   - `overflow-wrap: break-word` as the last net, so that nothing leaves the page
6. **Check the largest part, not the word.** After the break, "Straßenverkehrs-" must fit too.
7. **If it still looks bad, change the words.** A shorter heading is often the better one. Ask the person who wrote it.

## Worked example

"Straßenverkehrsbehörde und Bürgerbüro", bold, on a phone with 288px of room.

| Setting | What happened |
|---|---|
| 36px, nothing else | the first word needs 426px and leaves the page |
| 36px, `hyphens: auto`, `lang="de"` | Straßenver-kehrsbehörde. Allowed, but it cuts a part in two |
| the same with `lang="en"` | no hyphen at all, 426px again |
| 36px, `Straßenverkehrs&shy;behörde`, no `auto` | the right seam, but the first part needs 296px. 8px too wide |
| 34px, `&shy;` and `hyphens: auto` | Straßenver-kehrsbehörde again |
| **34px, `&shy;` and `hyphens: manual`** | Straßenverkehrs-behörde, and it fits |

A word of 19 letters such as "Verwaltungsgebühren" only fits in one line at 27px or less. Do not shrink all headings for one word. Mark its seam.

```css
h1 {
  font-size: clamp(1.875rem, 1.3rem + 2.87vw, 3rem);
  line-height: 1.2;
  text-wrap: balance;
  hyphens: auto;            /* needs lang on the page */
  overflow-wrap: break-word;
}
h1.seams { hyphens: manual; }  /* the words hold &shy; */
```

Leave `hyphens` on at wide sizes too. A heading in a narrow card is narrow on every screen.

## Check

- `prodesign type <page>` at 320px: how many letters stand in each line? One line with 3 and one with 25 needs a look.
- Search the page for anything wider than the window.
- Read each line of the heading alone. None should say something else than you meant.
- Do it again after the translation.

**Source:** the order of steps is ours. Shrinking large sizes: GOV.UK. Seams and languages: *The Elements of Typographic Style Applied to the Web*. The widths are measured in one bold sans in Chrome. See [sources](sources.md).
