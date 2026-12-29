# Say when you changed what they typed

**Use it when** the code corrects a value by itself: a number too high, a date moved, a text cut off, a coupon removed.
**Not when** only the look changed, such as spaces in a phone number, or a slider that simply cannot go further.

## Why it goes wrong

Someone types 12, looks away, and orders 10. The page knew better and said nothing. People find out when the parcel comes. Whoever hears the page instead of seeing it has no chance at all.

## Method

1. Find the places in the code: `Math.min`, `Math.max`, `maxlength`, `.slice(0,` or a value set again after typing.
2. Decide: **refuse** or **correct**?
   - Refuse is the safer way: leave 12 there and say what is possible.
   - Correct only if the new value is surely what they want.
3. If you correct, say three things: what they typed, what it is now, and why. "You can order up to 10. We changed 12 to 10."
4. Leave the message until they change something. Do not let it fade away.
5. Let screen readers hear it: a place on the page that exists from the start, with `role="status"`.
6. Never cut a pasted text. Keep it all, show how many signs are too many, and check before sending.

## Worked example

"Limit the quantity field to 10 per customer."

- **Field:** Quantity, and beside it "up to 10 per customer". Most people never see an error.
- **Someone types 12:** the 12 stays, and below it: "You can order up to 10 per customer. For more, write to us." The order button leads back to this field.
- **Someone presses + at 10:** the button is switched off, and the line beside the field already says why.
- **In the basket,** when two orders together reach 12: "You had 6 and added 6. You can order up to 10, so there are 10 in your basket now."

The last one is a correction. It names both numbers.

## Check

- Type a value beyond each limit and leave the field. Did it change? Is there text that says so?
- Paste a text that is too long. Is the end still there?
- Do it with a screen reader, or read the page's status text.

**Source:** WCAG 3.3.1 with its explanation, a standard. The example is ours. See [sources](sources.md).
