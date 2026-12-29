---
name: colour
description: Choose, judge and repair colour in interfaces, posters, logos, charts and print. Use for palettes, brand colours, themes, text on photos, contrast, dark mode, states and tags, or when something looks muddy, loud, dull, flat or "the wrong green".
---

# Colour

Colour is a relationship: between neighbours, between amounts, and between a colour and its job. Solve light and dark first. Most colour problems are really that.

The user's words, their brand and the decisions in the project come before anything here.

## Tools: run these first

They measure. They do not say whether it is good. A dark version is measured only if the page follows the setting of the device. If it has a switch of its own, open it switched to dark.

| To | Run |
|---|---|
| See how much area each colour takes, and the contrast of text over photos and gradients in the upper part of the page | `prodesign colour <file>` |
| Find text that is too weak on a plain ground | `prodesign check <page>` |
| Compare amounts and lightness with a reference | `prodesign colour <file> <reference>` |
| Compare a brand colour with what is on the page | `prodesign colour <file> --brand "#RRGGBB"` |
| See how strong several hues can be and still match | `prodesign colour --steps` |
| See a mark or poster squinted, in grey and in one colour | `prodesign proof <file>` |

## Process

1. **Name the subject.** Its place, material, moment. A palette that would suit any product says nothing about this one.
2. **List the jobs** a colour has to do: ground, surface, text, quiet text, line, main action, states.
3. **Settle light and dark in grey**, until the order of importance is right.
4. **Give jobs a hue**, one at a time, keeping the lightness.
5. **Set the amounts.** One colour leads, the accent stays small.
6. **Look at it small and in grey.** Then at real size, on each ground, at each width.
7. **Measure** with the tools above. Repair only what fails.

## Core rules

- **Hue, lightness and chroma are three controls.** Name the one you are changing. "Too loud" is seldom the hue.
- **Lightness carries order and legibility.** Two colours that only differ in hue can be the same grey.
- **The amount is part of the colour.** The same swatches in other shares are another design.
- **Neighbours change how a colour looks.** Read the values before you repaint.
- **Colour alone carries no meaning.** If people must name it, add a word or a sign.
- **A theme generator keeps the hue, not the colour.** Check that the brand colour really arrives.
- **Reference numbers are limits, not taste.** 4.5 to 1 can still be ugly, and beauty does not excuse 2 to 1.

## Fault to fix

| What you see | Do this |
|---|---|
| Everything competes | Quiet the supporting colours. Do not strengthen the main one. |
| The accent looks dull | Gather it in one or two places instead of ten. |
| It borrowed the photo's colours and still feels different | Compare the amounts, not the swatches. |
| The brand yellow came out pale or brown | The theme moved its lightness. Set that role by hand. |
| Tags look uneven | Use one lightness and one chroma that every hue can reach. |
| Text is fine on a laptop, lost on a phone | Look at it line by line at 390px. The layer is weaker where the text now stands. |
| Two colours shimmer where they meet | Move one in lightness, or put a thin line between them. |
| The wrong pair catches the eye | Move the middle colour towards the quiet one. |
| The same green looks different in two places | Read both. If they are equal, the surroundings do it. |
| Chart groups look like a ranking | Different hues of similar weight, not light to dark. |
| Hover shows on white and nowhere else | Choose it on the darkest and the lightest ground it stands on. |

## Done when

- In grey, the order of importance is still the one you meant.
- Every colour has a job you can say in two words.
- Text holds on every ground, at every width, in light and dark.
- States can be told apart without seeing colour.
- The accent is still the smallest amount.

## Leave alone

Often taught, not reliable: fixed shares for harmony (8 blue to 5 red to 3 yellow), complementary colours as proof that a palette works, and fixed feelings for colours, such as blue for trust.

## References

Open only the one or two that match the task. Each holds the method, a worked example with real numbers, and a check.

### Building
- [Colour a finished grey page](references/colour-a-finished-grey-page.md)
- [Build a palette from jobs](references/build-a-palette-from-jobs.md)
- [Keep an exact brand colour](references/keep-an-exact-brand-colour.md)
- [Carry over the amounts from a reference](references/carry-over-the-amounts-from-a-reference.md)
- [Make several hues equally strong](references/make-several-hues-equally-strong.md)
- [Make a version for the dark](references/make-a-version-for-the-dark.md)

### Reading and meaning
- [Measure text on a plain ground](references/measure-text-on-a-plain-ground.md)
- [Keep text readable on a photo](references/keep-text-readable-on-a-photo.md)
- [Show a state without relying on colour](references/show-a-state-without-relying-on-colour.md)

### Repairing
- [Settle colours that touch](references/settle-colours-that-touch.md)
- [Find out why a colour looks wrong](references/find-out-why-a-colour-looks-wrong.md)

### Looking things up
- [Glossary](references/glossary.md)
- [Sources, and how sure each one is](references/sources.md)
