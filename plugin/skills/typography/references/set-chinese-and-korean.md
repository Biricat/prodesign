# Set Chinese and Korean

**Use it when** a page, app or sheet has Chinese or Korean text.
**Not when** it is Japanese. It shares signs with Chinese and has its own page: [Japanese](set-japanese.md).

## A. Chinese

1. **Ask for the region, not "Chinese".** `zh-CN`, `zh-TW` or `zh-HK`, each with its own font order. The same sign is drawn differently, and with plain `zh` or `en` you get whatever the computer has. In Taiwan and Hong Kong the comma and full stop stand in the middle of their square, in the Mainland in the corner.
2. **Lines hold 17 to 40 signs,** never under 10 or over 48. A width made for English is too wide in signs or too tight in height, so set both again.
3. **Line height 1.5 to 2.** No letter spacing in running text. Straight edges are normal here.
4. **Marks:** no line starts with 。，、」 or ）, none ends with （ or 「. Browsers do this until someone writes `line-break: anywhere` or cuts the text into single signs to move them.
5. **Stress with weight.** `em` is slanted by default: `em:lang(zh) { font-style: normal; font-weight: 600 }`. Dots go **under** the signs: `text-emphasis-position: under right`.
6. **Latin words inside:** one small gap, always the same way. Either `text-autospace: normal`, or typed spaces everywhere. Never beside a Chinese mark.
7. **Paragraphs:** in stories an indent of 2em, also in the first one, and no gap. On service pages a gap and no indent.
8. **No single sign alone** on the last line. `text-wrap: pretty` helps.

**Example.** Help texts for a team in Taipei. `lang="zh-TW"`, 17px, line height 1.8, `max-width: 34em`, so 34 signs in a line. The draft had 使用GitHub和 Slack 工作, one join without a space and one with. Now: 使用 GitHub 和 Slack 工作, with spaces in all five texts.

## B. Korean

1. **Korean has spaces between words.** Browsers still break inside a word.
2. **Headings, buttons, cards:** `word-break: keep-all`, with `overflow-wrap: break-word` as a net.
3. **Long text in narrow columns** may break inside words. Whole words would leave large gaps. Choose one way for each kind of text.
4. **No space** between a Latin word and the Korean ending after it: GitHub에서.
5. **Stress with weight.** The slant for Latin does not belong to it.

**Example.** "주말에도 늦게까지 진료합니다" ("we also see patients late at weekends"), 28px, in a card with 200px.

- As the browser does it: 주말에도 늦게까 / 지 진료합니다. A word is cut.
- With `keep-all`: 주말에도 / 늦게까지 / 진료합니다. Three lines, all whole.
- At 26px the first two words fit side by side, and two lines are enough.

## Check

- `prodesign type <page>` prints the signs per line, warns about a missing region and about Korean words that are split.
- Turn the page narrow, 320px. Look at the first sign of every line.
- Is the font the one for this region? The command names it.
- A person from that place has looked at it.

**Source:** W3C drafts for Chinese and for Hangul, which describe books. That Korean headings want whole words, and that slant is wrong, is our reading of them. Breaks tried in Chrome. See [sources](sources.md).
