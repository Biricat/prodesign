# Set sizes and levels

**Use it when** a page, app or sheet needs its text sizes, or everything looks equally important.
**Not when** the project has a scale. Use its steps, and add one only if a level is really missing.

## Method

1. **Start with the reading text.** On screens 16px or more, 18 to 20 for long reading. On paper, print a sample and hold it at the real distance.
2. **List the levels the content has,** not the ones HTML offers. Most pages need three or four.
3. **Make each step visible.** Under about 1.2 times, two sizes look like a mistake. If you cannot make it larger, change weight, or the space above.
4. **One size can do several jobs.** Bold, spaced capitals or a line above also make a level, and take no room.
5. **Large sizes shrink on a phone, reading sizes do not.** Write the reading size in `rem` with **no `vw` and no `clamp()`**. Text that slides from 17 to 19px with the window is the fault we see most.
6. **Line height falls as size grows:** about 1.5 for text, 1.2 to 1.3 for headings in one or two lines, less only for scripts and words you have tested.
7. **Space above a heading is larger than below it,** so that it belongs to its text.
8. **A form field stays at 16px or more.** Phones may zoom in on smaller ones.

## Worked example

The website of a town, with long guide pages. Size and line height in px.

| Level | Phone | Desktop | Factor |
|---|---|---|---|
| Page title | 32 / 35 | 48 / 50 | 0.67 |
| Section | 27 / 30 | 36 / 40 | 0.75 |
| Part of a section | 21 / 25 | 24 / 30 | 0.88 |
| **Text** | **19 / 25** | **19 / 25** | **1** |
| Note | 16 / 20 | 16 / 20 | 1 |

These are the steps of GOV.UK, made for its own typeface. Copy the pattern, not the numbers: the larger, the more it shrinks, and the text stays.

In CSS, for another typeface:

```css
body { font-size: 1.125rem; line-height: 1.5; }          /* 18px everywhere */
h1   { font-size: clamp(1.875rem, 1.3rem + 2.87vw, 3rem); line-height: 1.2; }
```

The title is 30px at 320, 32px at 390 and 48px at 1280. The `rem` part keeps it growing when people enlarge their text. Then check the longest word: see [break headings well](break-headings-well.md).

## Check

- `prodesign type <page>` prints the size of each text at 320, 390 and 1280px. The size of the text must be the same in all three.
- Squint, or use `prodesign proof`. Do you still see first, second, third?
- Take two neighbouring levels out of the page and put them side by side. Would a stranger tell which is higher?
- Set the browser's text size to 200%. Nothing may be cut.

**Source:** GOV.UK Design System, in use, tested by its makers, no numbers given. One size with several jobs: Gress. The factor 1.2 and the text sizes are craft. See [sources](sources.md).
