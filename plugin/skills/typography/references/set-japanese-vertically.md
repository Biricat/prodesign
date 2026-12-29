# Set Japanese from top to bottom

**Use it when** Japanese stands vertically: a menu, a sign, an invitation, a book page. Traditional Chinese works much the same.
**Not when** it is a table, a caption, a form or a page number. Those usually stay horizontal, also in a vertical book.

## Method

1. `writing-mode: vertical-rl` and `lang="ja"`. The first line is on the **right**. Then use `block` and `inline` in CSS, not width and height.
2. **Choose what each number looks like.** This is the part that is nearly always forgotten:

| Number | Setting |
|---|---|
| One digit | upright, wide form: ５ |
| **Two digits**, in dates, hours, ages | **side by side in one square, upright**: `text-combine-upright: all` on a `span` |
| Three or more, such as prices | one below the other: 一二〇〇円, or in words 千二百円, or wide digits １２００円 |

   Four digits squeezed into one square cannot be read. `digits 2` does not work in Chrome, so every pair needs its `span`.
3. **Use one way for all prices.** Chinese digits look traditional. Wide digits are quicker to compare. Ask the owner.
4. **Hours:** 11時30分, not 11:30. Then each pair can stand upright.
5. **Latin:** single letters and short names in capitals stand upright in wide form, ＢＢＱ. Longer words lie on their side, as the browser does by itself.
6. **Quotes are 「 」.** “ ” do not fit.
7. **Lines:** at most about 52 signs, for a menu far fewer. Line height 1.5 to 2.
8. **On a phone** a wide vertical page scrolls sideways, starting at the right. Keep the columns shorter than the screen, or give phones a horizontal version. Ask which one the guests will use.

![Digits that lie down, two digits in one square, and a price from top to bottom](../assets/figures/digits-in-vertical-text.svg)

## Worked example

A menu with prices and opening hours, 20px, columns 360px high.

```html
<section class="menu" lang="ja">
  <h2>お品書き</h2>
  <p class="dish"><span>季節の天ぷら</span><span>一二〇〇円</span></p>
  <p class="dish"><span>冷奴</span><span>四五〇円</span></p>
  <p>昼　<span class="two">11</span>時<span class="two">30</span>分から<span class="two">14</span>時</p>
  <p><span class="two">12</span>月<span class="two">31</span>日はお休みです。</p>
</section>
```

```css
.menu { writing-mode: vertical-rl; block-size: max-content; inline-size: 18em; font-size: 20px; line-height: 1.8; }
.menu h2, .menu p { margin-block: 8px; }
.dish { display: flex; justify-content: space-between; gap: 1em; }
.dish span:last-child { white-space: nowrap; }
.two  { text-combine-upright: all; }
```

The first dish takes 120px from the top, its price the last 100px. Both prices end level at the foot. "11" takes one 20px square. Without the `span` it lies down.

Dishes, prices and hours here are made up. Ask for the real ones.

## Check

- `prodesign type <page>` reports signs per column in reading order, text height and distance between column centres. It counts "11" as two signs. With `lang="ja"` it flags three or more digits sharing a square.
- Look for cut or touching strokes in `prodesign look <page>` or, for paper, `prodesign print <page>`.
- Search the source for two digits without the `span`, for `:` between digits, for `(` and for “.
- Read each price aloud from top to bottom.
- A person who reads Japanese has looked at it.

**Source:** W3C, *Requirements for Japanese Text Layout*, which follows a Japanese industry standard. The older custom is Chinese digits throughout. The hours, phones and code are ours, tried in Chrome. See [sources](sources.md).
