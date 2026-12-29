# Make a page easy to navigate by ear

**Use it when** building a website for blind people or checking what a screen reader can find.

**Not when** the final file is a PDF or slide deck. [Check the exported structure](keep-reading-order-through-export.md).

## Method

1. Identify this page even among several open tabs. Set a descriptive `<title>` and the main language on the root element, such as `<html lang="en">` for English. Update the title when a new page replaces this one.
2. Mark the page header, navigation, main content and footer with `<header>`, `<nav>`, `<main>` and `<footer>` where they apply. These landmarks let people jump between areas. Give different navigation groups distinct names. Offer a way past repeated links. For example, put `<a href="#main">Skip to main content</a>` before navigation and give the destination `<main id="main">`.
3. Put the main subject in an `<h1>`. Use `<h2>` for sections, `<h3>` for their subsections. Read the headings alone to check the outline. Follow the underlying reading order through columns and cards.
4. Give an ornamental HTML image `alt=""`. For an image link with no other text, name the destination. For useful pictures, check that the same facts are available without sight. Say what the picture adds here in one or two sentences, the point first, without "image of". The same photo needs other words on another page.

### Recorded video

Generate draft captions and correct them by hand, starting with names and numbers. Check timing, speech and important sounds against the recording. The captions exception applies if the recording presents a text already available and is clearly labelled as an alternative to it. Listen without watching. Provide audio description for essential visuals missing from the talk.

## Worked example

The town pool has a page titled “Saturday swimming at North Pool”. Its two navigation areas are “Town services” and “Pool facilities”. Under “Saturday swimming”, the three section headings are “Lane times”, “Family sessions” and “Prices”.

A wave above each section adds no information. Give all three images empty alternatives. Keep “Family sessions start at 2 pm” in ordinary text beneath that heading.

## Check

Open the page in a screen reader. Find the main landmark and jump to Family sessions. Can you find the time without reading Prices? Try the links using [only a keyboard](keep-keyboard-focus-in-sight.md) too.

**Source:** W3C Web Accessibility Tutorials. WCAG 2.2, 1.1.1, 1.2.2, 1.3.1, 1.3.2, 2.4.1, 2.4.2 and 3.1.1 A, plus 1.2.5 and 2.4.6 AA. The caption review order and outline are ours. See [sources](sources.md).
