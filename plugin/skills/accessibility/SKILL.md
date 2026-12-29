---
name: accessibility
description: Design accessible pages and test complete tasks. Use for site accessibility audits, WCAG, blind users, keyboard, screen readers, voice control, captions, zoom, focus, small buttons, drag and drop, live updates, timeouts, form errors and accessible exports.
---

# Accessibility

For a site review, [choose the sample and rank barriers](references/check-a-website-for-accessibility.md). To make a site work for blind people, start with [page structure](references/make-a-page-easy-to-navigate-by-ear.md) and follow a task through a mistake, a wait and a return.

## Tools: run these first

For one symptom, see **Fault to fix**. Use the path to a local HTML file with sample data for `<file>`.

| To | Run |
|---|---|
| Try Tab in both directions, long text in a textarea and removal of a row, offline at 390px | `prodesign handle <file>` |
| Look for unnamed controls and possible focus problems and see which views were measured | `prodesign check <file>` |

The tools sample controls. Read their limits and open other states yourself. On a sketch, mark intended focus and speech. For documents, inspect the delivered file.

## Process

1. **Name the finish.** Can a reader change their collection day, confirm it saved and check it later? Respect the user's brief and existing decisions.
2. **Map the path.** Write the starting place, action, visible result, spoken information and next place for each step. Include an empty result and a failed save.
3. **Choose the simplest control that does the job.** Give it a visible name and a way back. Make changes easy to discover.
4. **Walk separate routes.** Put the mouse aside. Then try a pointer without holding a button down. Read with a screen reader, try voice commands and enlarge the page. Use the devices available and list any gaps.
5. **Repair the earliest barrier.** Change one thing at a time. Try the same starting state and steps again. Check what comes next, including what happens to answers already given.
6. **Hand over evidence.** Name the browser, device, access tool, settings and steps. Separate observations from guesses and untested routes.

## Core rules

- Make the next useful action reachable. Count the effort it takes to get there.
- Leave a person enough time to read, decide and correct an answer. Keep work where it is safe to do so.
- Name controls in instructions. A position or colour alone can be lost. On advice pages, put “Do not” on each forbidden action so it makes sense without its heading.
- Test the browser's account of the page and listen to the result. A correct name in the accessibility tree tells you little about when someone hears it.

## Fault to fix

| Symptom | First repair |
|---|---|
| A site audit needs a starting point | [Pick pages and states](references/check-a-website-for-accessibility.md) |
| Blind readers cannot jump between sections | [Set landmarks and headings](references/make-a-page-easy-to-navigate-by-ear.md) |
| A video loses meaning without sound or sight | [Check captions and descriptions](references/make-a-page-easy-to-navigate-by-ear.md#recorded-video) |
| People hit adjacent buttons | [Check the 24px square and exceptions](references/check-small-web-targets.md) |
| Only a drag handle moves a row | [Offer single presses](references/move-items-without-dragging.md) |
| Tab vanishes under the top bar or crosses dozens of filters | [Clear and shorten the route](references/keep-keyboard-focus-in-sight.md) |
| A dialog opens at its end or Close, Back or Delete loses the place | [Choose where focus returns](references/return-to-the-right-item.md) |
| Dictation triggers commands or cannot find a button | [Check shortcuts and names](references/match-controls-to-spoken-commands.md) |
| A paste loses its end or an error points at the wrong box | [Keep and repair the answer](references/help-people-correct-an-answer.md) |
| The spinner stops in silence | [Report the result](references/say-when-a-request-finishes.md) |
| Time runs out or a list moves during reading | [Give control over time](references/give-people-time-to-finish.md) |
| Enlarged text disappears | [Test zoom and spacing](references/keep-text-visible-at-zoom.md) |
| A screen reader counts only visible rows | [Expose the whole table's size](references/read-a-table-that-loads-in-parts.md) |
| Each arrow in a picker reloads the page | [Wait for Apply](references/explore-choices-before-applying-them.md) |
| A quick exit leaves the page readable | [Check the wait before navigation](references/give-people-time-to-finish.md) |
| The PDF or edited copy loses meaning | [Compare structure after saving](references/keep-reading-order-through-export.md) |

## Done when

- Each tested route has a recorded finish or a barrier with steps to reproduce it.
- The person can tell what changed, what persists and whether they need to act.
- The handover names what was tested and what remains unknown. A sample cannot establish WCAG conformance.

## Leave alone

Keep working native behaviour. Avoid rebuilding controls to satisfy a warning. Use `colour` for contrast, `interface-words` for wording, `mobile-apps` for native touch behaviour and `motion` for movement. Bring questions about testing with people to `research-with-people`.

## References

### Site reviews and structure

- [Check a website for accessibility](references/check-a-website-for-accessibility.md)
- [Make a page easy to navigate by ear](references/make-a-page-easy-to-navigate-by-ear.md)

### Acting and returning

- [Check small web targets](references/check-small-web-targets.md)
- [Explore choices before applying them](references/explore-choices-before-applying-them.md)
- [Move items without dragging](references/move-items-without-dragging.md)
- [Keep keyboard focus in sight](references/keep-keyboard-focus-in-sight.md)
- [Return to the right item](references/return-to-the-right-item.md)
- [Match controls to spoken commands](references/match-controls-to-spoken-commands.md)

### Understanding and responding

- [Help people correct an answer](references/help-people-correct-an-answer.md)
- [Say when a request finishes](references/say-when-a-request-finishes.md)
- [Give people time to finish](references/give-people-time-to-finish.md)

### Reading

- [Keep text visible at zoom](references/keep-text-visible-at-zoom.md)
- [Read a table that loads in parts](references/read-a-table-that-loads-in-parts.md)
- [Keep reading order through export](references/keep-reading-order-through-export.md)

### Looking things up

- [Glossary](references/glossary.md)
- [Sources and limits](references/sources.md)
