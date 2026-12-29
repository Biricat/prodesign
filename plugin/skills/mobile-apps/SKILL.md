---
name: mobile-apps
description: Design and repair native phone and tablet apps in Swift, Kotlin, Flutter and React Native. Use for making an iPhone app feel native with its own look, tap targets, gestures, Back, sheets, scrolling, sign-up fields, keyboard, large text, foldables, offline use, permissions and notifications.
---

# Mobile apps

Follow a finger from the first touch to the result, including a change of mind. Start with the user's task and the controls their app already uses. **Native is how an app behaves. How it looks is its own.**

## Tools: run these first

Work in the project folder. **Run only trusted project code.**

| Need | Run |
|---|---|
| Check decisions and enabled devices | `prodesign decisions` and `prodesign settings` |
| Find a capture method for an app screen | `prodesign see <screen-file>` |
| Skip device discovery for a framework preview | `prodesign see <screen-file> --preview` |
| Inspect a running web build or a supplied screenshot | `prodesign see <local-address>` or `prodesign look <image>` |
| Find an existing button to inspect | `prodesign parts "button"` |
| Check what a drag alternative must cover | `prodesign show drag-alternative` |

[Take and inspect screenshots](references/compare-four-screen-previews.md) yourself. Prefer a running app. Skip disabled methods. If `see` prints a plan, follow it. Ask before downloads and before each real phone picture.

## Process

For one fault go straight to its row below. For a new app, start with `interface-design` for the first task, screens and states, then fit them to the device here.

1. **Describe the finish.** Name the task, the person, where they start and what proves the work is saved. Check platforms and installed frameworks.
2. **Trace the route.** Sketch destinations, detail screens and temporary tasks. Include entry from a link, a refusal and the way back.
3. **Try the tightest space.** Use real labels, large text, the keyboard and the smallest supported window. Then try a wide one and a short one.
4. **Use the project's parts.** Keep content and task the same across platforms. Fit each platform's habits for going back, typing and closing, and keep the app's own look.
5. **Build one complete route.** Include press, cancellation, waiting, success and recovery. Put the app away midway, return and check what is still there.
6. **Compare on the intended device.** Change one thing at a time. Record what you actually tried and where the task first failed.

## Core rules

- **Offer taps for gestures.** A move needs every destination. A shake needs a button and an off switch.
- **Measure the area that receives the tap.** Check neighbours and system edges as well as size. Try each hand.
- **Show contact and completion separately.** A finger can start a scroll. Let the person cancel before the command takes effect.
- **Keep state with the task.** Rows move, sheets close, permissions change and windows shrink while the person is working.
- **Use the right units.** Verify the layout scale before converting screenshot pixels.
- **A platform's style is a choice.** Never report a missing large title, tab bar or glass as a fault.

## Fault to fix

| Symptom | First repair |
|---|---|
| Feels like a website or a port on iPhone | [Sort must, should and free](references/feel-at-home-on-an-iphone.md) |
| Looks like every other app | [Give it its own character](references/give-the-app-its-own-character.md) |
| Swiping back fails, or fights a slider | [Go back without losing anything](references/go-back-without-losing-anything.md) |
| Scrolling, typing or selecting feels off | [Match iPhone scrolling and typing](references/match-iphone-scrolling-and-typing.md) |
| Drag or swipe is the only route | [Offer the same result with taps](references/offer-the-same-move-with-taps.md) |
| Shake or tilt fires by accident | [Add a button and a switch](references/let-people-turn-off-shaking.md) |
| Small targets or a wrong tap | [Separate tap areas](references/separate-neighbouring-tap-areas.md) |
| A button feels dead or sends twice | [Check press and cancellation](references/show-and-cancel-a-press.md) |
| Planning navigation or fixing Back | [Trace how the person arrived](references/plan-the-way-in-and-back.md) |
| A sheet is too short or saves on swipe | [Define each exit](references/choose-and-close-a-sheet.md) |
| Adding sign-up fields, autofill or a one-time code | [Set up phone inputs](references/set-up-phone-fields-for-sign-up.md) |
| Large text cuts off a label or action | [Let rows grow and stack](references/let-rows-grow-with-large-text.md) |
| The keyboard covers an error | [Measure the visible space](references/keep-the-field-above-the-keyboard.md) |
| A fold or system bar hides controls | [Fit the panes](references/fit-panes-around-bars-and-folds.md) |
| No signal or conflicting offline changes | [Save work and reconcile versions](references/keep-working-without-a-signal.md) |
| A permission prompt keeps returning | [Handle refusal](references/ask-for-access-at-the-right-moment.md) |
| An alert opens the wrong record | [Follow the item ID](references/open-the-right-item-from-an-alert.md) |

## Done when

- Someone can complete the task by tapping, cancel safely and tell what changed.
- Back, interruption and resizing leave the expected item and draft in place.
- The last control works with larger text, the keyboard and system bars present.
- The handoff lists the platform, window, input method, observed results and any untested cases.

## Leave alone

Preserve working controls, established navigation and a look of the app's own. Leave web widths to `layout`, general screen structure to `interface-design`, animation to `motion` and full assistive technology checks to `accessibility`.

## References

### At home on iPhone

- [Feel native, keep the look](references/feel-at-home-on-an-iphone.md)
- [Give it character](references/give-the-app-its-own-character.md)
- [Go back safely](references/go-back-without-losing-anything.md)
- [Scroll, type and select](references/match-iphone-scrolling-and-typing.md)
- [Try the feel on a phone](references/try-the-feel-on-a-real-iphone.md)

### Touch

- [Move with taps](references/offer-the-same-move-with-taps.md)
- [Turn off motion input](references/let-people-turn-off-shaking.md)
- [Separate targets](references/separate-neighbouring-tap-areas.md)
- [Check presses](references/show-and-cancel-a-press.md)

### Screens and space

- [Compare screen previews](references/compare-four-screen-previews.md)
- [Plan navigation across platforms](references/plan-the-way-in-and-back.md)
- [Choose a sheet and its exits](references/choose-and-close-a-sheet.md)
- [Set up sign-up fields](references/set-up-phone-fields-for-sign-up.md)
- [Repair clipped labels](references/let-rows-grow-with-large-text.md)
- [Keep fields above the keyboard](references/keep-the-field-above-the-keyboard.md)
- [Adapt to bars and folds](references/fit-panes-around-bars-and-folds.md)

### System interactions

- [Keep working without a signal](references/keep-working-without-a-signal.md)
- [Ask for access](references/ask-for-access-at-the-right-moment.md)
- [Open an alert](references/open-the-right-item-from-an-alert.md)

### Terms and evidence

- [Glossary](references/glossary.md)
- [Sources and limits](references/sources.md)
