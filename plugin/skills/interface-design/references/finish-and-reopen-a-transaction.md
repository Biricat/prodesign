# Finish and reopen a transaction

**Use it when** people pick a calendar slot, place an order or need a receipt.

**Not when** someone changes a small preference. A visible saved state near the control can be enough.

## Method

1. Label calendar slots “Free” or “Taken”. Allow only free slots. Have the service recheck availability when booking. If someone just took the slot, explain what changed, keep the other answers and offer nearby free times.
2. Before sending, allow corrections to the item, quantity and date. Show the total. Distinguish requests from confirmed places.
3. Use the payment provider's fields if available. For custom fields, match security code help and length to the card. Test switching from three digits on the back to four on the front for American Express with provider test data.
4. Keep any request reference and block duplicate sends. If the reply is lost, check the original transaction. If that check fails too, show "Booking status unknown" with the reference, a status check and a support route. Keep resubmission blocked until the service rules out a booking.
5. Give the confirmation its own view. State what happened, what comes next and when. Highlight any required action or say clearly that nothing remains to do.
6. Reload the receipt without repeating the transaction. For expired access, offer account access or support.

## Worked example

A pottery studio confirms two places at £18 each. The review says "Book 2 places for £36". Before sending, the studio assigns request reference R19. The response contains booking K47 and two confirmed places.

The receipt starts "2 places booked for 6 May at 14:00. Your names are on the studio list. You don’t need to do anything else before the class." Keep K47, the amount and a single link to manage the booking nearby.

If the studio can only accept requests, change the action to "Request 2 places" and describe when the studio will decide. A request number alone cannot prove a booking.

## Check

Simulate losing the booking reply and first status check. Check again using R19. Recover K47, reload twice and reopen in a fresh session. Verify one booking and two places. Try expired access separately.

**Source:** GOV.UK on card details and bookmarked confirmations. NHS on reassurance after booking. Calendar handling, recovery and tests are our craft. See [sources](sources.md).
