# Decide what to move

**Use it when** a request says “bring it to life” or people lose their place after a change.
**Not when** people already know where they are and only need a sign that a control responded. [Show the press](answer-a-press.md).

## Method

1. Write the question someone might ask after the change. “Where did my draft go?” calls for a destination. “Is this still my draft?” calls for a feature they can recognise at both ends.
2. Draw the two settled views. Mark what stays, what moves, what appears and what leaves. Fix the views until the answer makes sense with no travel.
3. Keep one useful landmark still. Let a single object lead the eye. Use its name or image throughout. If its destination is off screen, name the destination and offer a way there.
4. Decide what must happen together. A total and its line items belong to the same update. A demonstration may need separate beats so the viewer sees cause before effect.
5. Compare the still and moving versions during the real task. Count repeat visits, wrong turns and unnecessary waits. Keep expressive movement if the brief calls for it. Record its purpose separately.

## When the request is “make my site feel alive”

Try one small change at a useful moment. For a bakery page, let the oven illustration rise as it scrolls into view. Keep prices, opening times and links still. Compare the same page with and without the movement.

```css
@supports (animation-timeline: view()) {
  @media (prefers-reduced-motion: no-preference) {
    @keyframes rise { from { transform: translateY(8px); } }
    .oven {
      animation: rise linear both;
      animation-duration: auto;
      animation-timeline: view();
      animation-range: entry 0% entry 100%;
    }
  }
}
```

Scroll backwards, follow a direct link and disable animation. The original picture and all text should remain available.

## Celebrate a finished lesson

When the lesson first changes to complete, draw a tick once beside “Lesson complete”. Keep the message and Next button visible and usable throughout. With reduced motion, show the finished tick immediately. Reopen the lesson and check that the tick stays put. A failed save should never trigger the celebration.

## Worked example

A repair desk has 6 jobs under “Waiting” and 3 under “Ready”. A clerk marks “Lamp 27” ready. The first draft sweeps both columns away and draws them again.

Leave the headings in place. Update the counts together to 5 and 4. In a wide view let the lamp ticket travel once between the columns. Keep its number visible. If the clerk needs to work down the waiting list quickly, compare an instant change with a short line beside the list saying “Lamp 27 moved to Ready”.

On a phone only one column fits. Use the line and a link to the ticket. There is no visible landing place for a flying card.

## Check

- After one change, which job moved and how many remain?
- Across both columns the total must stay at 9.
- Repeat the task without watching the transition. Can the clerk find the lamp?

**Source:** our design exercise and checks. See [sources](sources.md).
