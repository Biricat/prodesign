# Give a reason that holds

**Use it when** you write down a finding, a weight, a repair, or why something should stay.

**Not when** the user only wants a quick yes or no. Give it, with one reason in half a sentence.

## Why it goes wrong

"The hierarchy is unclear" is a verdict dressed as a reason. The owner can't check it, can't argue with it and can't learn from it. So they obey or ignore it.

## Method

1. **Place.** Which screen, which part, which line of code.
2. **What is there.** Something others can see or repeat: a picture, a number, or "I did this, and that happened".
3. **What happens because of it.** Who, in which moment, does or misses what?
4. **Why you know.** Choose one and name it:
   - **Measured:** the number and its limit.
   - **Rule:** the file or standard, and what it is based on.
   - **Decision:** what the user or the product's own rules say, with its name.
   - **Platform:** a habit people bring along from everything else on their device.
   - **Judgement:** your eye. Say so, and say what would prove you wrong.
5. **The smallest repair,** and why it is enough. A larger one only if the small one leaves the cause.
6. **Ask "why?" of your own sentence.** If the answer is only another word for the same thing, go on asking.

## In the command

```json
{"area": "touch-and-press", "title": "Not now is hard to hit beside Sign in",
 "where": "Start, sign-in card", "seen": ["shots/start.png", "lib/start.dart:210"],
 "happens": "Someone who wants to dismiss the card lands in the sign-in",
 "because": {"kind": "measured", "ref": "23 points high, 4 points apart, the platform's default is 44"},
 "weight": "hurts", "weight_because": "Every new person meets it on the first day, and can come back",
 "repair": "Make the tap area 44 points high, leave the drawing", "repair_because": "The size of the area is the cause, not the look",
 "sure": "measured", "check": "Tap at the upper edge of the word ten times", "effort": "small"}
```

For a judgement: `"because": {"kind": "judgement", "whose": "the auditor", "ref": "<why, and what would prove it wrong>"}`. For something tried: `"seen": {"command": "<what was done>", "result": "<what happened>"}`. The same title and reason with a new place is added to the old finding. If the text has an apostrophe, save it in a file and use `--file`.

## Worked example

| Weak | Holds |
|---|---|
| The buttons are too small | "Not now" on the start screen accepts taps in an area 23 points high. "Sign in" is 4 points to its left. Someone who wants to dismiss it lands in the sign-in. Measured, the platform's default is 44. Repair: a larger tap area, the drawing stays |
| The app does not follow the guidelines | It has no large title. That is its look and no fault |
| Onboarding is too long | Seven screens before the first task. On the fourth it asks for energy levels that are first used in settings. Judgement: ask there. Wrong if people who answer it stay longer |

For what is good: "The tape labels stay. They divide the day at a glance, and no other list looks like this."

## Check

Give one finding to someone who does not know the product. Can they find the place, see the fault and say who it hurts, without asking you?

**Source:** our craft. The example is made up. See [sources](sources.md).
