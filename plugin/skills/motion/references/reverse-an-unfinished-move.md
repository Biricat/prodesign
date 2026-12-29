# Reverse an unfinished move

**Use it when** a second press causes a jump, an old panel steals focus or a control stays locked.
**Not when** the second press would repeat a purchase. [Guard the request](answer-a-press.md). For a new menu [start with a native control](a-first-move-in-five-toolkits.md).

## Method

1. Stop halfway and note the object’s actual position, size and opacity. Write down the latest requested state separately. These can differ while the object travels.
2. If retracing a path, reverse the running animation from its current time. Keep the same easing curve until an endpoint. Feeding the same time into a different curve can place the object elsewhere.
3. If the destination changed, start the new path from the current picture. For a spring, carry its velocity, including direction. A simple reversal can keep position continuous while changing velocity abruptly.
4. Let the latest action own the state. Discard obsolete finish callbacks. Commit essential changes even if an effect never starts or gets cancelled.
5. For a custom collapsing answer, move focus out to its button if necessary, mark the button collapsed and hide the contents from reading and tab order at once. Animate the empty wrapper. When reopened ensure any focused link is visible immediately.

## Worked example

A tray edge moves from 0 to 120 px. The opening curve covers a fraction `1 - (1 - t)²` by time fraction `t`. Halfway, the edge is at 90 px.

A close command arrives. Switching immediately to a curve that puts the edge at `120 × t²` lands it at 30 px. That is a 60 px jump before time advances.

Keep the first curve. Run time backwards from 0.5 to 0.25 to 0. The edge returns from 90 through 52.5 to 0 px. No jump at the turn.

## Check

Open, close and reopen quickly. Wait longer than the original close. The tray should remain open. Repeat with motion disabled. Tab through the closed version to check for hidden stops.

**Source:** Flutter animation overview and the W3C accordion example. The numbers and callback checks are ours. See [sources](sources.md).
