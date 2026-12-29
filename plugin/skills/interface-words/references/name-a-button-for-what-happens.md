# Name a button for what happens

**Use it when** you name a button, a link, a menu action or the page behind it.
**Not when** a sign everybody knows does the job in a small space, such as × to close. It still needs a name for people who hear the page.

## Why it goes wrong

"Submit", "OK" and "Continue" say that you press, not what follows. And friendly words promise too much: many NHS patients took an "online consultation" for a talk with a doctor, but it was a form.

## Method

1. Look in the code: what is **really** true one second after the press? Something saved, sent, paid, asked for, deleted?
2. Say that with a verb and a thing: "Send request", "Save address", "Delete photo".
3. If there is money or no way back, say it on the button: "Pay €42", "Delete for good".
4. Two buttons side by side must be understood without the question above them: "Keep booking" and "Cancel booking", never "Yes" and "Cancel".
5. Give the next page the same word. "Send request" leads to "Request sent".
6. On a page for a new account write "Create a password", not "Password". Otherwise people try the one they already have somewhere.
7. If a hidden name is added for screen readers, the visible words come first in it, unchanged: "Add to basket, blue mug". People who control by voice say what they see.

## Worked example

A restaurant site sends a mail to the owner, nothing else.

| Place | Before | After |
|---|---|---|
| Button | Book now | Send request |
| Next page | Your table is booked! | We got your request for Friday 7 May, 7 pm, 4 people |
| Below | See you soon | It is not booked yet. We answer by 6 pm today at the address you gave |

"By 6 pm" is only there because the owner promised it. If you do not know, ask.

## Check

- Read only the buttons aloud, without the page. Is each clear?
- Search the code for "booked", "confirmed", "sent". Is it true there?
- Is any text on the next page different from the button for no reason?

**Source:** NHS, tested with people, number not given. GOV.UK for the password, craft. WCAG 2.5.3 for the hidden name. See [sources](sources.md).
