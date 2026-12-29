---
name: icons-and-symbols
description: Choose, draw, repair and test icons and public symbols. Use for an SVG icon, a matching set, toolbar buttons, a jump on selection, tiny or blurry details, off states, badges, pictograms on signs and finding out what people think a picture means.
---

# Icons and symbols

Ask what someone should do when they see the picture. Someone can recognise every object in a drawing and still take the opposite action.

Follow the user's brief, the project decisions and any approved artwork first.

## Tools: run these first

| Need | Command |
|---|---|
| Find choices already made for this project | `prodesign decisions` |
| Inspect a local drawing at small sizes and in one ink | `prodesign proof <file> --as icon` |
| Put the old and new drawings on one sheet | `prodesign proof <file> --as icon --beside <other>` |

Use the commands that fit the material available. Supply the actual file paths. Use two SVGs or pictures with matching boxes for the comparison. The sheet can reveal a closed gap. It cannot show the final device rendering or tell you what people understand.

## Process

For a single drawing, start with [Draw one icon](references/draw-one-icon.md). For a ready set, [choose one family](references/balance-a-set.md). For a sign, [draw a public symbol](references/draw-a-public-symbol.md).

1. **Write the expected result.** Who sees this, where, how large, and what should they do next? Note one plausible wrong reading and its cost.
2. **Look for the same job.** Check nearby screens, other sizes, existing signs and the project library. Start with the approved symbol when one exists. Check rights before using an outside asset.
3. **Try words alone.** Keep the picture if it helps someone find a place, recognise a tool or tell choices apart. Put unfamiliar actions in words too.
4. **Sketch at the final size.** Draw the outside first. Keep the feature that separates this object from the closest alternative. Try a different object if the meaning depends on a tiny detail.
5. **Line up real neighbours.** Compare weight, corners, gaps and apparent centre. Put variants on top of each other. Watch the outer edges as the state changes.
6. **Try the actual task.** Include the labels, background and nearby distractions. Record what people expect before explaining the picture. Keep an untested idea marked as such.
7. **Hand over the files and meaning together.** Supply the editable drawing, exports, sizes, state names and label for each use. Check the exported version in place.

## Core rules

- **One result should be easy to recognise again.** Compare what the controls actually do. Similar labels can hide different actions.
- **Give the difference room.** A row of similar objects can force people to read the smallest part of each one.
- **Keep the empty parts open.** Measure the cut through a fill separately from the line around an outline.
- **A drawing, a control and a touch target can have different sizes.** A light icon can sit inside a generous button.
- **Separate finding, naming and acting.** Score each picture on the intended action. Report reversed meanings even if the rest of the set works.

## Fault to fix

| Symptom | First repair |
|---|---|
| Save looks different after opening an item | [Trace the result back to the existing control](references/choose-a-picture-for-an-action.md) |
| Everyone names the object and guesses the wrong action | [Compare the action with words alone](references/choose-a-picture-for-an-action.md) |
| Three menu entries look alike | [Draw the changing part full size](references/separate-similar-actions.md) |
| The object is hard to recognise | [Try another view of it](references/draw-one-icon.md) |
| One member looks huge or leans left | [Balance it between neighbours](references/balance-a-set.md) |
| A heart jumps when selected | [Match the outside edges](references/match-outline-and-fill.md) |
| A badge covers the clue or a slash disappears | [Test corners and cut a gap](references/add-a-badge-or-slash.md) |
| Small details merge | [Redraw the gaps at final size](references/redraw-for-a-small-size.md) |
| A sign seems to invite the forbidden action | [Put the instruction back in view](references/draw-a-public-symbol.md) |
| People like the set yet keep pressing the wrong thing | [Collect first readings per symbol](references/test-what-people-understand.md) |
| Export closes a hole or a button speaks twice | [Check the delivered asset and its label](references/deliver-icons-with-their-names.md) |

## Done when

- The smallest use retains the distinguishing feature beside real alternatives.
- Each control has a clear name. Its state is clear without colour.
- Each export opens correctly. The handoff records exceptions and untested uses.
- The report separates observed mistakes from guesses and gives a way to check remaining doubts.

## Leave alone

For an app icon, favicon or brand mark, see `logos-and-identity`.

Keep required public symbols intact. Send placement to `signs-and-exhibitions`, touch to `mobile-apps`, contrast to `colour` and control behaviour with assistive tools to `accessibility`.

## References

### Meaning and use
- [Choose a picture for an action](references/choose-a-picture-for-an-action.md)
- [Separate similar actions](references/separate-similar-actions.md)
- [Draw a public symbol](references/draw-a-public-symbol.md)
- [Test what people understand](references/test-what-people-understand.md)

### Drawing and delivery
- [Draw one icon](references/draw-one-icon.md)
- [Balance a set](references/balance-a-set.md)
- [Match outline and fill](references/match-outline-and-fill.md)
- [Add a badge or slash](references/add-a-badge-or-slash.md)
- [Redraw for a small size](references/redraw-for-a-small-size.md)
- [Deliver icons with their names](references/deliver-icons-with-their-names.md)

### Background
- [Glossary](references/glossary.md)
- [Sources and limits](references/sources.md)
