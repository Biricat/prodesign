# Buy, restore and wait for the answer

**Use it when** you build the part between "Buy" and "It's yours".

**Not when** you sell places or goods with a date. See `interface-design`, finish and reopen a transaction.

## Method

1. **Draw all answers of the shop,** not two: bought, cancelled by the person, declined, waits for approval by a parent or bank, already owned, no answer.
2. **Cancelled is no error.** Go back without a message.
3. **No answer is not a no.** Say "We're still waiting for the shop". Look it up again when the app opens. Never invite a second payment before you know.
4. **Unlock at once, and in place.** The thing they wanted is open. No restart, no search.
5. **Restore is its own flow** with three ends: found and unlocked, nothing found on this account, no answer. "Nothing found" says which account was asked and what else could be the reason.
6. **Put restoring where people look for it:** on the paywall and in the settings.
7. **Try it only with the shop's test accounts** or a pretended answer. Never with real money.

## Worked example

A star map with a one-time purchase. Olu buys it on the old phone and opens the app on the new one: everything is locked, and the paywall shows the full price again.

- "Restore purchases" stands under the button.
- Found: "Your star map is back", and the sky she was looking at opens.
- Nothing found: "No purchase on this Apple Account. Did you buy it with another one?" with a way to write to the makers, the details already filled in.
- No answer: "The App Store isn't answering. We'll try again when you open the app." And the next time it does.

## Check

Go through all six answers and the three of restoring. After each: what can the person do now, and could they have paid twice?

**Source:** Apple's review rules, 3.1.1, ask for a way to restore. The states and their ends are our craft. See [sources](sources.md).
