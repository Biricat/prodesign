# Accept and correct an answer

**Use it when** a form accepts uploads, rejects an answer or cuts off a paste.

**Not when** a provider owns the field. Check its supported settings and test data first.

## Method

1. Keep a visible label. Say the unit and any real limit before entry. For an identifier, say where it appears. Keep leading zeroes.
2. Preserve the original while editing. Make a separate value for checking. Allow the expected unit even when printed beside the box. Ask about an unexpected unit or ambiguous separator.
3. For dates typed in parts, accept local month names, abbreviations and numbers. Check the whole date. For a phone number, keep the typed spacing for review when safe to display. Preserve the original before conversion.
4. For free writing, allow the full paste. Show the excess below, let the person edit and block submission while over. Match the service's counting method. A hard limit can silently cut off the ending.
5. For uploads, list accepted file types and size limits before the picker. Show progress per file. If one fails, offer retry or replacement for that file. Keep successful uploads and other answers.
6. On submission, keep valid answers. Show the error at the field and link to that exact control from any summary. Recognise common wrong identifiers and point to the right one.

## Worked example

A repairs form asks for the job number. The slip has shelf number S041 at the top and job number J0082 beside the barcode. On S041 show "That looks like a shelf number. Enter the J number beside the barcode." Keep the value editable.

In English, 28 Sep 2026, 28 September 2026 and 28 09 2026 give the same date. Try 31 September too. September has only 30 days. Link the error to the day field and keep the month and year.

The note "Handle cracked near the hinge" has 29 characters including spaces. With a 24 character limit show "5 characters too many". Keep every word.

## Check

Paste the note, shorten it to "Handle cracked" and submit again. Check the job still reads J0082. Compare the saved note with the edited one.

**Source:** GOV.UK on dates, phone numbers, error summaries and counts. NHS on units and mixed up identifiers. Upload steps and examples are our craft. See [sources](sources.md).
