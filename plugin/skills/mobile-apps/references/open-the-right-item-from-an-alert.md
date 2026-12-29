# Open the right item from an alert

**Use it when** the app reports a change outside the app, groups notices or tracks an activity until it finishes.

**Not when** the information can wait for the next visit and the person has no reason to be interrupted. Consider an in-app history.

## Method

1. Separate the change worth an alert from the facts that only need updating. On Android, consider a live update for a task the person started that has a clear end. Decide when tracking stops.
2. Draft each notice by itself. Name the event and give enough context to identify the item. Hide the group title and read again. Plan what can safely appear while locked.
3. Match short and expanded versions. Keep units and time formats consistent. If a sound or vibration is warranted, the visible message should explain what changed.
4. Send a tap to the relevant item using its stable ID. Check the active account, access and current status before showing it. Handle a missing item or a late alert without opening an unrelated record.
5. Respect notification settings. Keep a route inside the app for anyone who declines alerts. See [asking for access](ask-for-access-at-the-right-moment.md).

## Worked example

A print room app tracks jobs 35 and 36. Job 35 moves from 6 minutes left to 4, then 2, then ready. Update the remaining time quietly. Only the last transition warrants an alert for someone who chose pickup notices.

“Job 35 ready” with “Collect at desk B” works alone. Tap it after job 36 has moved to the top of the list. The app should still show job 35. If it has been collected, show that current status and remove the pickup action.

## Check

Try a single notice, a group and a locked screen. Open the same notice with the app already running and after a fresh launch. Count one alert across the three changes for job 35 if settings allow it.

**Source:** Android Developers on notifications and live updates. The late arrival and account checks are our craft. See [sources](sources.md).
