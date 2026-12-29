# Answer a press

**Use it when** a button feels dead, an order goes through twice or a spinner keeps turning after a press.
**Not when** playing a note or drawing a stroke depends on the exact instant of first contact.

## Method

1. Hold a finger down. Compare the control with its resting and hover states. Change the surface or inset edge on contact. Keep the hit area fixed. Check whether the finger covers the entire change.
2. Slide off and release. Cancel the pressed look on departure, cancellation or loss of control. For ordinary buttons let the platform's activation event do the work once. Wiring both touch and click to the action risks two calls.
3. Separate **pressed** from **chosen**. Lift a finger off a selected favourite. The temporary edge goes away and the selected mark stays. Activate again to remove it.
4. For a send, guard against duplicate requests immediately at the point of submission. Give a local, readable waiting message and announce the change. Show progress only to the extent you know it. A server reply determines the outcome.
5. Keep entered details on failure. If a reply went missing, check the original request before offering to send again. Keep quantity buttons responsive. Two deliberate taps on “Add one” should add two items.

## Worked example

A print shop accepts a booking for 3 copies of a drawing. Put this in its order form. Keep the status element in place and update its text from the form's submit handler.

```html
<button type="submit" class="book">Reserve</button>
<p role="status" id="booking"></p>
<style>
.book:active { outline: 2px solid currentColor; outline-offset: -4px; }
</style>
```

Try these events against a test service. For an unknown wait, [show a loading state](show-a-loading-state.md).

| Time | Event | Expected result |
|---|---|---|
| 0 ms | Press Reserve | Inset edge, no request |
| 90 ms | Release inside | “Reserving 3 copies”, one request |
| 250 ms | Activate again | Still one request |
| 890 ms | Reply with booking 412 | “3 copies reserved. Booking 412.” |

The wait from release is 800 ms. Repeat with a rejection. “Only 2 copies left” belongs beside the quantity. Let the customer choose again.

## Check

- Release outside first. Count zero bookings.
- Activate by keyboard and try again with sound and motion off.
- Cover the spinner. Can the customer tell what is happening?

**Source:** W3C on pointer cancellation, local press trials and our own handling of pending requests. See [sources](sources.md).
