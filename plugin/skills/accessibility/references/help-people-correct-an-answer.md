# Help people correct an answer

**Use it when** a form has limits, a choice opens more questions or a submission comes back with errors.

**Not when** someone cannot fix the cause. For a closed application, tell them when it opens again if known.

## Method

1. Keep instructions and limits beside the answer. Support password managers and paste at sign-in so someone can proceed without recalling or copying a password by hand. If a choice uncovers a question, try one directly related field. Move a longer branch to a separate step. Check that changing the choice removes irrelevant answers from validation and submission.
2. For a short message with a firm limit, accept the whole paste for editing. Avoid a cutting `maxlength`. Show how far over it is and announce the count after typing pauses. Agree how characters are counted with the service. Check the limit before sending and on the server.
3. Preserve good answers. Identify each problem in words beside the field and give a correction when known and safe. Associate that text using `aria-describedby` and set `aria-invalid="true"` on the wrong field.
4. For several errors, focus a summary above the main heading. Repeat the field messages as links to the first wrong part of each answer. Use the first option for an unanswered radio group. Remove stale errors after correction.

## Worked example

A tailor allows 54 characters in collection instructions. Someone pastes this message.

> Please leave the mended coat at reception after lunch. Ask for Jo.

Keep all 66 characters, including spaces and punctuation. Show “Remove 12 characters from collection instructions.” Cutting at 54 would lose who to ask for.

The collection date also lacks a year. Link “Enter the collection year” to Year, leaving Day and Month intact. Fix the year and send again. Only the length error remains.

## Check

Paste, submit and follow both links by keyboard. Check that focus reaches a visible field. Replace the note with “Leave coat at reception after lunch. Ask for Jo.” Check that it now fits.

**Source:** WCAG 2.2, 3.3.1 A, 3.3.3 AA and 3.3.8 AA. GOV.UK Design System for counts and summary links. GOV.UK tested short follow-ups with people. See [sources](sources.md).
