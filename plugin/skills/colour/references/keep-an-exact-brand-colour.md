# Keep an exact brand colour

**Use it when** someone gives a brand colour and expects to see exactly that, above all in Material, Flutter or another theme generator.
**Not when** the colour is only a starting point and nobody will miss it.

## Why it goes wrong

A generator takes the hue from your colour and chooses the lightness itself, so that text on it stays readable. A pale brand colour lands near the "container" role and not on the main button. The theme is correct and the brand is gone.

## Method

1. Ask which part must show the exact colour: the button, the header, or only the logo.
2. Generate the theme from the colour if you like, for the quiet roles.
3. Set the role that must be exact **by hand**, and its text colour with it.
4. Choose the text by measuring, not by habit. White is not the default on a light colour.
5. Do the same for the dark theme. It has its own roles.
6. In CSS mixes, let the shares in `color-mix()` add up to 100, or give only one. 20% and 30% make a colour that is half see-through.

## Worked example

Brand yellow `#FFD54F`, "our main buttons should have it".

- White text on it: **1.4 to 1**. Not readable.
- Nearly black text `#1F1F1F` on it: **11.7 to 1**.
- So in Flutter: `ColorScheme.fromSeed(seedColor: yellow, primary: yellow, onPrimary: Color(0xFF1F1F1F))`. Without `primary:` the button would be a dark olive tone.
- On a white page the yellow button has only 1.4 to 1 against its ground. The dark label carries it. If the shape has to be seen too, give it a thin dark line.

## Check

- `prodesign colour <file> --brand "#FFD54F"` compares the largest button with the brand colour.
- Look at light and dark. The colour should be exact wherever you promised it.

**Source:** Android Developers, documentation. MDN for `color-mix()`. See [sources](sources.md).
