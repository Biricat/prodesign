---
name: layout
description: Arrange things so that people see what matters, in the right order, in any size. Use for grids, spacing, alignment, balance, empty space, cards, columns, phones and wide screens, one design in several formats, or when a page feels crowded, scattered, flat or "somehow off".
---

# Layout and composition

Layout answers three questions before anyone reads: what comes first, what belongs together, where do I go next. It is done with size, place and empty space. Lines, boxes and colour come after.

## Tools: run these first

| To | Run |
|---|---|
| See a page on a phone and wide, and what is loudest on it | `prodesign look <page>` |
| See it squinted, in grey and small | `prodesign proof <file>` |
| Find things that overflow, overlap or get cut off | `prodesign check <page>` |
| Make lists and repeated parts longer | `prodesign stress <page>` |
| Let the person choose between two arrangements of the same content | `prodesign options <first> <second> --usual <usual> --because "<why the first>" --because "<why the second>" --for "<screen>"` |

They find what is broken and what is loud. Whether the order is right, you have to judge.

## Process

1. **List the real content.** Everything, with the longest and the shortest case.
2. **Rank it** for the moment people meet it. One first thing, two or three second ones, the rest.
3. **Group it.** What would people look for together?
4. **Sketch in grey boxes** at the real size. Two ways that differ in what comes first.
5. **Set the space:** small inside a group, clearly larger between groups.
6. **Choose the grid** the content needs. Not the other way round.
7. **Compose the other sizes** again. Do not scale them.
8. **Squint, then look at the edges and the narrowest gaps.**
9. **Try hard content:** no picture, a very long name, one entry, two hundred.

## Core rules

- **Near means together.** Space groups better than boxes.
- **Loudness is relative.** To make one thing stand out, quiet its neighbours.
- **Differences must be clear.** 18 beside 20 looks like a mistake, 18 beside 28 like a decision.
- **Few edges.** Each new left edge is one more place where the eye has to begin.
- **Empty space has a job:** it separates, leads, or gives weight. If it has none, close it.
- **More room may never show less.**
- **The order in the code is an order too.** It is the one that people hear.
- **Real content or no judgement.** With "Lorem ipsum" every layout works.

## Fault to fix

| What you see | Do this |
|---|---|
| Everything equally loud | Rank it. Quiet two thirds, then enlarge one. |
| Crowded | Enlarge the space **between** groups and reduce it inside. Then take things out. |
| Scattered | Count the left edges. Bring them to two or three. |
| Boxes in boxes | Remove the inner frames, let space do it. |
| It leans to one side | Cover single parts and look again. Move the heavy one towards the middle. |
| Two things nearly touch | Clearly apart, or clearly overlapping. |
| A line of text nobody notices | Put it beside what it belongs to, without a line between. |
| Fine on a laptop, broken on a phone | Compare one pixel before and after each change of layout. |
| The page moves sideways | Give the wide part a box of its own that scrolls. |
| Empty grey boxes in the news | [Design the entry without a picture first](references/lay-out-content-you-do-not-know-yet.md). |
| Three layouts that also differ in size, words or colour | [Change only the arrangement](references/show-layouts-so-that-people-can-choose.md) |

## Done when

- Someone who looks for two seconds names the thing you ranked first.
- Every gap is either clearly small or clearly large.
- Each size looks as if it had been made for that size.
- The hardest real content fits, and so does the emptiest.
- Read in the order of the code, it makes sense.

## Leave alone

The golden ratio and fixed thirds as proof of beauty, "the eye always moves in a Z", "above the fold" as a law, and "users do not scroll". They can start a sketch. They cannot show that it works.

## References

### Beginning
- [Find the order before the grid](references/find-the-order-before-the-grid.md)
- [Group things with space](references/group-things-with-space.md)
- [Build a grid from the content](references/build-a-grid-from-the-content.md)
- [Show layouts so that people can choose](references/show-layouts-so-that-people-can-choose.md)

### Composing
- [Balance a layout](references/balance-a-layout.md)
- [Settle gaps and edges](references/settle-gaps-and-edges.md)
- [Compose again for another format](references/compose-again-for-another-format.md)

### Pages that live
- [Make a layout hold on a phone](references/make-a-layout-hold-on-a-phone.md)
- [Lay out content you do not know yet](references/lay-out-content-you-do-not-know-yet.md)
- [Keep a picture and its explanation together](references/keep-a-picture-and-its-explanation-together.md)
- [Place help, outlines and parts of a series](references/place-help-outlines-and-parts-of-a-series.md)

### Repairing
- [Find out why a layout feels wrong](references/find-out-why-a-layout-feels-wrong.md)

### Looking things up
- [Glossary](references/glossary.md)
- [Sources, and how sure each one is](references/sources.md)
