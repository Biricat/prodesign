# Write an error people can repair

**Use it when** something typed cannot be used, or an action failed.
**Not when** you can accept it. Spaces in a card number or a month written as a word are not errors. Let the code tidy them up.

## Method

1. **First try to remove the error.** Accept more ways of writing. Prevent the choice that cannot work.
2. Say **what is wrong**, about the thing and not about the person: "This number has 15 digits. Your kind of card has 16." How many it has depends on the kind of card, so the code must know it.
3. Say **what to do**. If there is only one way, make it a button.
4. Say what is **kept**: "Your other answers are still here."
5. Put it **beside the field**. On a long form also at the top, as a list of links, each to its field.
6. Use the words of the label, so that both can be found together.
7. If it is your side's fault, say so, and give another way today.
8. Do not say more than is safe. At sign-in, "Email or password is wrong" may be right on purpose.
9. No "Oops", no "invalid", no codes without a sentence.

![The same form twice: one with a bare Invalid input, one that says what is wrong and how to repair it](../assets/figures/error-to-repair.svg)

## Worked example

| Moment | Before | After |
|---|---|---|
| Empty name | This field is required | Write the name for the ticket |
| Date in the past | Invalid date | 3 March is over. Choose a day from today on |
| Photo too large | Error 413 | This photo has 18 MB. Up to 10 MB is possible. Choose a smaller one |
| Card refused | Payment failed | Your bank did not accept the payment. Nothing was taken. Try another card, or pay at the desk |
| Server down | Something went wrong | We cannot save right now. Your text is still here. Try again in a few minutes |

"Nothing was taken" may only stand there if the code knows it.

## Check

- Cover the page. Can you repair it from the error alone?
- Make each error happen once. Is the text true, and is the rest still filled in?
- Read it as someone who is late and worried.

**Source:** WCAG 3.3.1 and 3.3.3, a standard. GOV.UK and NHS design systems, craft. See [sources](sources.md).
