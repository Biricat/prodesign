---
name: user-flows
description: Plan, connect and repair user flows and the structure of an app or site. Use for onboarding, sign-in, paywalls, trials, purchases, cancellation, account deletion, returning users, errors, dead ends, user journeys, navigation structure, information architecture, or "what happens after this screen?".
---

# User flows

An app is not a set of screens. It is several **flows** that begin with a reason and end with a result, joined into **superflows** people live through over days. Two things matter most: **no dead ends**, and **nothing lost where one flow hands over to the next**.

## Tools: run these first

| To | Run |
|---|---|
| See the flows the project has, and their faults | `prodesign flows check` |
| Read places and calls from the code as a start | `prodesign flows suggest` |
| Get the next flow that is open or unclear | `prodesign flows next` |
| See everything as one picture | `prodesign flows map` |

**Try buying, cancelling and deleting only with test accounts and pretended answers.**

The map is a file, `.prodesign/flows.json`, see [how to write it](references/write-the-flow-file.md). It holds what people want and what they get, so somebody has to write that. Code shows calls, not reasons.

## Process

1. **What exists?** Run `check`. Without a map run `suggest`, then talk about reasons: who comes, when, for what?
2. **Write the main flow first,** from every way in to its result. Then the detours it needs, such as signing in.
3. **Join the flows into superflows.** Say for each handoff why someone would go on, and what comes along.
4. **Run `check` and close what it proves.** Then look for what no map shows: empty, waiting, refused, gone.
5. **Decide on places** only now: tabs and menus follow what people do and come back to.
6. **Draw screens** with `interface-design`. A step can be a line on an existing screen.
7. **Walk it in the product,** with an interruption in the middle. Correct the map where it was wrong.

For a small change only follow the flow it touches, one step before and one after.

## Core rules

- **Every flow has a reason, a result and a safe way out at each step.**
- **Finish and leave are two questions.** Cancel alone does not rescue a flow that cannot be finished.
- **Every detour brings people back** to the same thing in the same state, also after "Not now".
- **A flow may end.** A finished receipt needs no offer.
- **Nobody is pushed.** Leaving is as easy to find as joining, prices stand where the button is, and praise is true.
- **No flow is needed because others have it.** An app without accounts needs no sign-in.

## Fault to fix

| Symptom | First repair |
|---|---|
| Nobody can say what happens after a screen | [Map the flows](references/map-the-flows-of-an-app.md) |
| Each part works, the app does not hold together | [Join flows into superflows](references/join-flows-into-superflows.md) |
| People quit, reload, or meet a lonely OK | [Find and close dead ends](references/find-and-close-dead-ends.md) |
| After signing in or paying they are somewhere else | [Keep what they came for](references/keep-what-people-came-for.md) |
| Many leave on the first day | [Lead to a first result](references/lead-a-new-person-to-a-first-result.md) |
| The account stands in the way | [Sign in and come back](references/ask-to-sign-in-and-bring-people-back.md) |
| An error throws people out | [Recover where it broke](references/recover-and-come-back.md) |
| The offer comes at the wrong time | [Choose the moment](references/make-an-offer-at-the-right-moment.md) |
| Refunds and anger after the trial | [An honest paywall](references/build-an-honest-paywall-and-trial.md) |
| Paid, and still locked | [Buy, restore, wait](references/buy-restore-and-wait.md) |
| "How do I cancel?" | [Let people cancel](references/let-people-cancel.md) |
| No way to delete the account | [Delete and take along](references/delete-an-account-and-take-things-along.md) |
| People come back once and leave | [Welcome people back](references/welcome-people-back.md) |
| Nobody finds things in the menu | [Group and name places](references/group-and-name-the-places.md) |

## Done when

- `prodesign flows check` shows no trap, and each open point is named.
- The main flow was walked from every way in, refused once and interrupted once.
- Every flow belongs to a superflow, or its reason to stand alone is written down.

## Leave alone

An app that is only an idea: `explore`, which writes the first flows. One screen: `interface-design`. Sheets, swipes and system Back: `mobile-apps`. The words on buttons: `interface-words`. Watching people: `research-with-people`.

## References

- [Write the flow file](references/write-the-flow-file.md)
- [Glossary](references/glossary.md)
- [Sources and limits](references/sources.md)
