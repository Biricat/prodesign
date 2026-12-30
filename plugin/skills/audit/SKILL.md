---
name: audit
description: Audits a whole app, website, screen, task, brand, printed piece, report or set of signs with every design skill that fits, and gives a reason for each verdict. Use for "audit my iOS app", "check the UX and UI", "what is wrong with this", a design or accessibility review, or a check before release.
---

# Audit

Find what stands in people's way, say why, and say what must stay. One skill sees one side only, so an audit goes through **all areas that fit** the request, one after the other.

**It changes nothing, in the product or in the world.** Nothing is really paid, sent, booked, invited, cancelled or deleted, by you or a helper. Use sample data or a pretended answer. On a live service stop before the last step and write that the result was not seen. Repairs come after the user has seen the report, unless they asked for both.

## Tools: run these first

| To | Run |
|---|---|
| See the kinds of audit | `prodesign audit start "<the request>"` without `--kind` |
| Begin. `--skip "<area>: <reason>"` leaves one out, `--area iphone` adds one, for a single screen on a phone too | `prodesign audit start "<the request>" --kind iphone-app --about "<what is looked at, and what not>" --goal "<who should be able to do what>"` |
| Get the next area, its questions and nothing else | `prodesign audit next` |
| Save a finding | `prodesign audit add '<json>'`. It refuses one without evidence or reason |
| Close an area | `prodesign audit done <area> --looked "<what>" --good "<what must stay, and why>" --not "<what could not be checked>"` |
| Make the report | `prodesign audit report`, with `--html` for a page with pictures |
| Look again after repairs | `prodesign audit again`, then `audit add` with the `id`, a `status` of gone, still there or changed, and new evidence. For changed also what is different now |

If the command is missing, take the list from [kinds.json](kinds.json) and the questions from `areas/`, and keep the findings in the same form.

## Process

1. **What is audited, and for whom?** Take the kind from the request. Read who it is for, what was decided, and the product's own rules, such as a PRODUCT.md. Ask one question only if the answer changes the areas. If nobody can answer, write down your guess.
2. **See it first,** and only what was asked for: one screen, one task or the whole. That limit holds for helpers and areas too. Get real pictures in the usual moment and in bad ones, with `see` or the project's own tools. Try it on a real device if there is one and the user agreed. Write your first impression before you read code.
3. **For a whole product, name the three to five things people do most,** and the one that costs most when it fails. Everything is weighed by them. For one screen or task stay with that.
4. **One area at a time.** Open the skill it names, answer every question by looking, trying or measuring. When a question fails, open the file behind it: it holds the reason and the repair. Then close the area with what works.
5. **Weigh.** Read [weigh a finding](references/weigh-a-finding.md) once. Put one cause in many places into one finding.
6. **Doubt your own list.** Try to disprove each finding that blocks. Drop what you can't show.
7. **Report** in the user's words, the most important first. Then ask what should be repaired.

For a large product, share the areas among helpers if you may use them. Each takes whole areas and the same pictures. One person weighs all findings at the end.

## Core rules

- **Every verdict has a reason.** What happens, to whom, and why that is known: a measured number, a rule with its source, a decision of the user, or a judgement that is called one. See [give a reason that holds](references/give-a-reason-that-holds.md).
- **No finding without something to look at:** a picture, a place in the code, a value, or what you did and what happened.
- **Good things get reasons too.** People repair what nobody told them to keep.
- **A look someone chose is no fault.** Nor is a missing feature of the platform's style.
- **A passed area is a result.** Do not invent a finding to fill it.
- **Say what you could not see.** Pictures show no momentum, code shows no crowding, and an agent is no user.
- **No score.** A number out of 100 hides the one thing that matters.

## Fault to fix

| Symptom | First repair |
|---|---|
| Forty findings, nobody knows where to begin | [Weigh them by what people do most](references/weigh-a-finding.md) |
| "Improve the hierarchy", "inconsistent" | [Say what happens to whom](references/give-a-reason-that-holds.md) |
| The report reads like the platform's guidelines | Open the area's "No fault" and strike what someone chose |
| Only looks were checked | Do the main tasks by hand, with a mistake in the middle |
| The user does not agree with a finding | [Settle it by evidence or by who decides](references/turn-an-audit-into-repairs.md) |
| Everything found is to be repaired at once | [Choose the first round](references/turn-an-audit-into-repairs.md) |

## Done when

- Every area that fits is closed, or named as open with the reason.
- Each finding has a place, evidence, what happens, a reason, a weight with its reason, and the smallest repair.
- The report begins with the few things that matter most, and says what must stay.
- What needs a real device or real people is listed.

## Leave alone

An app that does not exist yet: `explore`. A single known fault needs no audit: go to the skill for it. An opinion on a draft is `ideas-and-critique`. Watching real people is `research-with-people`, and an audit does not replace it.

## References

- [Weigh a finding](references/weigh-a-finding.md)
- [Give a reason that holds](references/give-a-reason-that-holds.md)
- [Turn an audit into repairs](references/turn-an-audit-into-repairs.md)
- [Glossary](references/glossary.md)
- [Sources and limits](references/sources.md)
