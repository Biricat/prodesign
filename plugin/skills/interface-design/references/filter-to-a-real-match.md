# Filter to a real match

**Use it when** people combine filters, especially when a result has several versions, locations or time slots.

**Not when** someone needs a broad directory of providers and is happy for different branches to supply different things.

## Method

1. Decide what one result promises. If someone wants a class they can attend, a single session must meet every condition, including availability.
2. Write down how choices combine. For acceptable alternatives such as districts, accept any selected value. For requirements such as equipment, require all selected features. Apply every active group. An empty group leaves the list alone.
3. Test each session once against all those conditions. Return the class if any session passes. Show which session qualified. Count distinct classes when a class is the result.
4. Preview choices before a click. For alternatives, show how many results have each value with the other groups applied. Ignore its own group for that count. For a new requirement, keep the existing requirements and add it. Name what the count means.
5. Show zero choices clearly. Keep selected values removable even when stock or availability changes. If counting would take too long, show active choices and an easy way to remove a restriction.

## Worked example

Two classes have these open sessions. A member needs a Saturday class with a wheel.

| Class | Day | Equipment |
|---|---|---|
| Bowl | Friday | Wheel |
| Bowl | Saturday | Hand tools |
| Cup | Saturday | Wheel |
| Cup | Saturday | Wheel and hand tools |

Saturday alone gives two classes. Adding Wheel gives one, Cup. Adding Hand tools as a second requirement still gives one. The last session has both. With both tools required the Friday count is zero. With Wheel alone the Friday count is one, even while Saturday is selected.

![Separate sessions cannot be combined to satisfy Saturday and Wheel. Two matching Cup sessions still count as one class.](../assets/figures/session-match.svg)

## Check

Close the last session. With Saturday and Wheel active, Hand tools should now preview zero. Verify that Bowl never appears for Saturday with Wheel.

**Source:** Virginia M. Tucker on combining terms and keeping related fields together. The application to sessions and the counting rules are our craft. See [sources](sources.md).
