---
name: interface-design
description: Plan and repair screens. Use for web UI, dashboards, navigation, menus, popups, dialogs, settings, shortcuts, sign-up, login, passwords, autofill, forms, file uploads, calendars, booking, checkout, buttons, cards, lists, tables, search, filters, drag and drop, loading, empty and error states.
---

# Interface design

Follow one person with one real job through the screen. At each choice, show what it affects, what changed and how to recover.

## Tools: run these first

For one task, go straight to [the matching guide](SKILL.md#fault-to-fix). Respect the user’s request and existing decisions.

| When | Run | What to look for |
|---|---|---|
| Before choosing a direction | `prodesign decisions` | Which choices are settled and which are guesses? |
| Before making a control | `prodesign parts button` | Change button to the part you need. Look in the code too. The scan can miss unusual names or files. |
| With a local HTML file | `prodesign handle <file>` | Samples Tab in both directions, long text in text areas and one eligible Remove or Delete button offline at 390px. Check the rest by hand. |

Offline checks cannot verify saved records, filter logic or what someone understood.

## Process

1. **Find the job.** Who starts where, with what information? What would count as finished? For a repair, repeat the failure before changing the design.
2. **Trace a short path.** Write the entry, decisions, result and way back. Mark where work leaves the device or becomes hard to undo.
3. **Give each screen its content.** If the arrangement is still open, compare two choices with the same task, labels and records. Include awkward cases.
4. **Fit existing parts.** Match the project's controls and names. Show enough detail to make the next decision. Check the busiest view as well as the first visit.
5. **Connect the parts.** Walk through a change of mind, lost connection and return visit. For a mockup, show the missing screens or describe their behaviour.
6. **Try the path.** Use disposable data for changes. Report the result, any invented sample data and the steps that still need checking.

## Core rules

- Put the information that decides a choice beside it. Let people compare alternatives in the same view when that matters.
- Distinguish opening a page, changing a choice and committing a change. Give each a familiar control. Give passive status text a different look.
- Keep a person's work while they correct it. Make the consequences of leaving clear before a draft can be lost.
- Attach actions to the item they affect, even when rows move. For drag and drop, offer a way to move the same item with clicks alone.
- Say what the service actually knows. Waiting for a reply, finding nothing and losing access need different next steps.

## Fault to fix

| Symptom | Repair |
|---|---|
| A dashboard needs a starting point | [Start from a decision](references/plan-a-screen-around-a-decision.md) |
| Popup, panel or new page? | [Choose where the task opens](references/choose-a-page-dialog-or-panel.md) |
| Make a settings page or choose a control | [Decide what Save applies to](references/build-a-settings-page.md) |
| Add J and K shortcuts to an inbox | [Let people turn off letter shortcuts](references/build-a-settings-page.md) |
| Sign-up looks like login or autofill fails | [Distinguish new and saved passwords](references/separate-sign-up-from-sign-in.md) |
| A button looks stuck, disabled or fires twice | [Show what a press did](references/show-what-a-button-did.md) |
| A menu slips away or Back loses the list | [Trace the return route](references/find-a-page-and-get-back.md) |
| Follow-ups overwhelm the form or a draft looks finished | [Split the form into steps](references/split-a-form-into-steps.md) |
| Paste loses words, a date fails or a number looks wrong | [Keep the original answer](references/accept-and-correct-an-answer.md) |
| Members need to upload documents | [Handle each file separately](references/accept-and-correct-an-answer.md) |
| Someone else takes a calendar slot | [Recheck availability](references/finish-and-reopen-a-transaction.md) |
| Search suggestions miss a known article | [Separate suggestions from results](references/search-beyond-the-suggestions.md) |
| Filters promise impossible combinations or lead to zero | [Count actual matches](references/filter-to-a-real-match.md) |
| Others fill the list, and some entries have no picture | Skill `layout`, `lay-out-content-you-do-not-know-yet` |
| Rows overflow or sorting loses selections | [Follow each row](references/compare-and-select-table-rows.md) |
| Copy opens a card, drag is required or delete loses focus | [Separate list actions](references/open-move-and-remove-items.md) |
| Empty first visit, jumping list or failed save | [Show what is known](references/handle-waiting-and-failure.md) |
| Card help is wrong, a booking feels unfinished or a receipt vanishes | [Trace the submitted record](references/finish-and-reopen-a-transaction.md) |

## Done when

- Each supported entry leads to a recognisable result.
- A mistake has a route back with valid work intact.
- The actual record, the summary and the visible status agree after a change.
- Long content, missing data, keyboard use and relevant widths have been checked or clearly marked as untested.

## Leave alone

Keep working conventions. Avoid fixed counts for clicks, columns or steps. Use `layout` for space, `interface-words` for wording, `mobile-apps` for device behaviour and `accessibility` for keyboard, zoom and assistive technology checks.

## References

### Start and navigate

- [Plan a screen](references/plan-a-screen-around-a-decision.md)
- [Find a page and get back](references/find-a-page-and-get-back.md)
- [Page, modal dialog, panel or edit in place](references/choose-a-page-dialog-or-panel.md)
- [Settings and keyboard shortcuts](references/build-a-settings-page.md)

### Enter and submit

- [Sign-up, sign-in and autofill](references/separate-sign-up-from-sign-in.md)
- [Pressed, busy and disabled buttons](references/show-what-a-button-did.md)
- [Branching forms and drafts](references/split-a-form-into-steps.md)
- [Fields, uploads and corrections](references/accept-and-correct-an-answer.md)
- [First visit, empty states and failure](references/handle-waiting-and-failure.md)
- [Booking calendars, checkout and confirmation](references/finish-and-reopen-a-transaction.md)

### Find and act

- [Search](references/search-beyond-the-suggestions.md)
- [Filters](references/filter-to-a-real-match.md)
- [Tables and bulk actions](references/compare-and-select-table-rows.md)
- [Cards and lists](references/open-move-and-remove-items.md)

### Look up

- [Glossary](references/glossary.md)
- [Sources and limits](references/sources.md)
