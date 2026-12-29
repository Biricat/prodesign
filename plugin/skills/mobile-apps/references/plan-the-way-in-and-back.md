# Plan the way in and back

**Use it when** starting a phone app, taking an iPhone flow to Android or repairing a Back action that goes to the wrong place.

**Not when** the order or names of sections are still the problem. Start with `interface-design`.

## Method

1. List what the person came for and what counts as finished. Draw the route from the app icon and again from a link straight to an item. Mark the places they leave and may want to resume.
2. Separate destinations from actions. On iPhone try tabs for sections at the same level and a navigation stack inside each. Give an action like “Record” a button. On compact Android, a navigation bar suits three to five destinations at the same level. Check what the project already uses.
3. Map the controls on each platform. In SwiftUI inspect the selected tab and the route held in NavigationStack. In Compose inspect the navigation history behind the app bar. With Flutter or React Native check the navigator for each section and the one above it.
4. On Android, Up takes someone to the parent. System Back follows the actual history, which can lead outside the app. Respect the project's link handling. Keep the system edge gestures available. Test a cancelled Back preview before a completed one.

## Worked example

A bird club has three sections, Trips, Checklist and Me. From Trips, scroll to trip 18, “Dawn walk”, then open its details. Back should restore the row and its position. Switch to Me and return. Keep the previous trip selection if that is the app's habit.

Now open “Dawn walk” through a message. In this example the message app is immediately underneath. System Back returns to the message. Up leads to Trips. Verify the actual history because a link may also create a parent screen.

## Check

Start at each entrance. Try a cancelled edge swipe, a completed one and the visible navigation control. Record the resulting item, scroll position and any draft.

**Source:** Android Developers on navigation, translating designs and predictive back. Other platform choices and state checks are our craft. See [sources](sources.md).
