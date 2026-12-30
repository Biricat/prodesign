---
name: explore
description: Works out the UX an app needs before it is built and gives it as screens people can walk through, each with the need and source behind it. Use for "I have an app idea", "what should this app do", "explore the UX for", "how should this work", research for a new app, or a new part of an old one.
---

# Explore

The user says a few sentences about an app. **They get its UX:** every flow and screen, what is on it, what happens after each press, and what the other people in it notice. Research is the reason behind a screen, never the result. A report without screens is not finished.

**It builds no app and chooses no look.** Order, words and behaviour are settled here. Arrangement and look come after, and the user chooses them.

## Tools: run these first

| To | Run |
|---|---|
| Begin | `prodesign explore start "<their words>" --for "<who, and the moment they reach for it>" --guess "<what nobody told you>"` |
| Get the next area, its questions and nothing else | `prodesign explore next` |
| Note a page you opened | `prodesign explore source '<json>'` |
| Save what the UX has to do | `prodesign explore need '<json>'`. How sure it is follows from the sources |
| Close an area | `prodesign explore done <area> --looked "<where>" --not "<what you could not open or find>"` |
| Check the UX for dead ends, needs no screen meets, and empty words | `prodesign explore ux` |
| Open each source a second time | `prodesign explore check`, then `check <id> "<what it says>"`, or `--closed "<why>"` if it won't open |
| Make the page to walk through | `prodesign explore show` |
| Hand it to the project after a yes | `prodesign explore accept --said "<their words>"` |

If the command is missing, take the areas in the order below from `areas/`, and keep the same form.

## Process

1. **Start from their words.** Ask one question only if two answers would lead to two different apps. Otherwise guess, and write the guess down with `--guess`.
2. **Research, five areas:** people, today, others, elsewhere, dangers. Stop when new pages repeat what you have. See [judge a source](references/judge-a-source.md).
3. **Needs.** Eight to twelve sentences that would change a screen. See [turn findings into needs](references/turn-findings-into-needs.md).
4. **The UX, four areas:** main flow, first day, bad days, words. Write `ux.json`, see [write the UX file](references/write-the-ux-file.md).
5. **Walk it as each person.** Make the page, press everything, look at pictures of it. See [walk it as each person](references/walk-it-as-each-person.md). Repair, and walk again.
6. **Check** what you claim against the sources.
7. **Show the page, not a summary.** Say in a few lines what surprised you, what is a guess, and the one decision that is theirs.

Helpers may read pages for you. One person writes the UX, or the parts will not fit.

## Core rules

- **Each screen has a reason,** and each need a screen. What meets no need goes out.
- **Say how each thing is known.** Never invent a person, a quote, a number or a test. Example names on screens are examples.
- **Everyone in it counts,** also the one who did not install it. What does one person's press do to the other?
- **The bad days are the design.** No answer, only half done, nothing left, changed their mind. A usual day alone is a demo.
- **People may say no.** Refusing, pausing and leaving are as easy as agreeing, and nobody is told more than was promised.
- **Not everyone needs an app.** A call, a message or a sheet of paper can be a screen.
- **Where a mistake can harm,** the app gives no advice of its own. An expert walks through before anything is built.
- **A page that refuses you stays closed.** Look for an open one, and say what you could not see.

## Fault to fix

| Symptom | First repair |
|---|---|
| You have findings and no screens | [Write the UX file](references/write-the-ux-file.md), the usual day first |
| The app is a copy of the biggest one | [Learn from other apps](references/learn-from-other-apps.md) |
| Needs such as "easy to use" | [Turn findings into needs](references/turn-findings-into-needs.md) |
| Everything rests on company blogs | [Judge a source](references/judge-a-source.md) |
| It works, but nobody would answer it twice | [Walk it as each person](references/walk-it-as-each-person.md), on day ten |
| Far too many screens. Above about 60 in the app itself, doubt them | Cut what no need asks for. Then join screens that are answered in one breath |

## Done when

- `prodesign explore ux` shows no fault, and each open point is named.
- A usual day, the first day and at least three bad days can be walked from start to end by every person in them.
- You looked at pictures of it and changed something because of them.
- Guesses, what could not be seen, and tests with real people stand on the page.

## Leave alone

An app that exists and should be judged: `audit`. One flow or a dead end: `user-flows`. Asking and watching real people: `research-with-people`, which this does not replace. A single screen: `interface-design`.

## References

- [Write the UX file](references/write-the-ux-file.md)
- [Judge a source](references/judge-a-source.md)
- [Learn from other apps](references/learn-from-other-apps.md)
- [Turn findings into needs](references/turn-findings-into-needs.md)
- [Walk it as each person](references/walk-it-as-each-person.md)
- [Glossary](references/glossary.md)
- [Sources and limits](references/sources.md)
