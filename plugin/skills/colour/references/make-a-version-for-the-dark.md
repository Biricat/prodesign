# Make a version for the dark

**Use it when** a page or an app should also work on a dark ground.
**Not when** it is only read on paper, or nobody asked and it would double the work. Ask.

**How sure is this?** Less than the other pages. We found few good sources on dark mode. Except for the contrast limits, this is common craft.

## Method

1. **It is a second palette, not the first one turned around.** Go through the jobs again: ground, surface, text, quiet text, line, action, states.
2. **Ground:** dark grey surfaces, as Android describes them. A little of the lead colour is fine.
3. **Layers:** a slightly lighter surface, or a thin line. Dark on dark needs that more than anything else.
4. **Strong colours** usually need more lightness, and often less chroma. A blue that is fine on white sinks into black.
5. **Text:** slightly below pure white is often calmer for long reading. Ask the people who read it.
6. **Photos, logos and drawings** each need a look. A logo in dark ink disappears. A white picture box glares.
7. **Measure everything again**, states and hover as well.

## Worked example

A blue for links and buttons, `#0B57D0`.

- On white: **6.4 to 1**. Good.
- The same blue on the dark ground `#1A1C1E`: **2.7 to 1**. Lost.
- A lighter one, `#5BA3FF`, on the same ground: **6.6 to 1**. The hue is almost the same, the lightness went from 0.50 to 0.71, and the chroma from 0.20 to 0.15.
- A button filled with the lighter blue now needs dark text, not white.

## Check

- `prodesign check <page>` measures both, but only if the page follows the setting of the device. If it has a switch of its own, open it switched to dark.
- Look for things that were never given a dark colour: icons, focus rings, charts, form fields, the scroll area.
- Look at it in a dark room and in the sun, if people will use it there.

**Source:** contrast limits WCAG. Dark grey surfaces: Android Developers, documentation. Calmer text and less chroma are craft without a strong source. See [sources](sources.md).
