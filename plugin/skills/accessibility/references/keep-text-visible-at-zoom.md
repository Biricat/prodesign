# Keep text visible at zoom

**Use it when** labels vanish, lines overlap or a page needs sideways scrolling as someone enlarges it.

**Not when** someone wants a starting type size for a new design. See the skill `typography`.

## Method

1. Open the longest real labels, errors and expanded sections. Start at 100% and record the available width in CSS pixels. Allow browser zoom.
2. Test text enlargement up to 200%. Check for lost words and actions. The resize criterion excludes captions and pictures of text.
3. Separately, check a vertically scrolling page at 320 CSS pixels wide. A 1280px browser content area at 400% zoom gives that width. For horizontal reading progression, test at 256 CSS pixels high. Keep any necessary two-way scrolling local to the part that needs it, such as a map.
4. At normal size, override all four text settings together. Change nothing else. Use at least 1.5 times the font size for line height, 2em after paragraphs, 0.12em between letters and 0.16em between words. Use the properties the writing system supports. These are test settings.
5. As an extra check, combine spacing and zoom. Step back from 400% to 100%. Pause where columns change. Replace clipping fixed heights with room to grow. Check the next control as well.

## Worked example

A repair card says “Awaiting replacement wheel”. With 20px text and line height 1.5, each line needs 30px. At a width where this label wraps to three lines, its text alone needs 90px. A fixed 60px text area loses the last 30px if overflow is hidden. Keep a 60px minimum and let the action below move down.

![A fixed box hides the last line while a growing box keeps it and moves the action down](../assets/figures/three-lines.svg)

## Check

Hold the wording and width constant. Switch only the height rule. Verify that the whole label and the button below can both be reached, including with the keyboard.

**Source:** WCAG 2.2, 1.4.4, 1.4.10 and 1.4.12, all AA. NHS guidance suggests testing on the way back. The card is our calculation. See [sources](sources.md).
