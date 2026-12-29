# Colour a finished grey page

**Use it when** the arrangement works in grey and colour comes next.
**Not when** the order of importance does not work in grey yet. Repair that first, colour will not save it. Also not when the new look is meant to have another order and the user chose it.

## Method

1. Bring the page down to five to seven greys. Write down the lightness of each.
2. Pick one grey. Replace it with a hue of about the same lightness.
3. Look at the whole page in grey again. Did anything move forward or back?
4. If so, set the lightness back. Do not look for another hue.
5. Then the next grey. Leave some of them grey. They are what makes the colours show.

## Worked example

A sign-up page. Ground `#F5F5F5` (OKLCH lightness 0.97), side note `#777777` (0.57), button `#333333` (0.32). The colours are orange and yellow.

- **The trap:** the side note gets a strong yellow panel, `#FFD400`. It is now the most colourful thing on the page and louder than the button.
- **The side note** gets a pale yellow panel instead, `#FFF1C2`. At lightness 0.96 it is almost as light as the ground, so it stays quiet. Text on it in `#5C4600` has 8 to 1.
- **The button** gets a deep orange, `#B84500`. At 0.54 it is lighter than the old grey, so check that it still leads: white text on it has 5.4 to 1, and it is the only dark, strong area on the page.
- **The bright orange** `#E8590C` stays for one small accent. White text on it would not hold.

## Check

- Look at the page in grey. The button still comes first, the side note last.
- `prodesign colour <file>` lists each colour with its share. The strong ones should be the small ones.

**Source:** Dow, 1914. Craft. The colours in the example are ours. See [sources](sources.md).
