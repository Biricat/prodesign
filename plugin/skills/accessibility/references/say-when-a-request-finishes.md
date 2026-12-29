# Say when a request finishes

**Use it when** a result arrives, a wait ends or a save fails while the person stays on the same part of the page.

**Not when** a page change or a dialog receiving focus already gives the result clearly. Listen for repetition.

## Why it goes wrong

A disappearing progress mark gives useful information to a person looking at it. Someone listening to the page might still be waiting. Reading every new row aloud can drown out the one fact they need.

## Method

1. Write what people need at each point. Include the wait, success, empty result and failure. For failure, give the next useful action.
2. Put a small, initially empty `role="status"` region near the initiating control before the request starts. Use it for ordinary feedback. Keep it visible so someone looking at a magnified part of the page can see the change.
3. Replace the phrase as a whole. Include what was counted or saved. Keep the result list outside the region. Leave focus with the person who started the action.
4. When requests overlap, identify the current one. Ignore older replies for both the page and the announcement. If a request fails, distinguish any previous results still shown.
5. For streamed text, choose useful milestones and let people read the finished answer at their pace.

## Worked example

A reader searches a tool library for “drill” and then “hand drill”. The second request finishes first.

| Event | Status |
|---|---|
| Second request starts | Looking for hand drill |
| Second reply arrives | 3 hand drills available |
| Earlier reply arrives with 18 drills | Keep the message about 3 hand drills |
| Retry fails | Could not refresh hand drills. Showing previous results. |

## Check

Slow the first reply in a test copy. Repeat with zero matches. Listen to the whole exchange using a screen reader, including a successful search. Confirm the visible count and spoken count agree.

**Source:** WCAG 2.2, 4.1.3 AA, covers status messages. The location, wording and handling of late replies are our craft. See [sources](sources.md).
