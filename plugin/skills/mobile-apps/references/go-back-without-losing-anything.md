# Go back without losing anything on iPhone

**Use it when** a swipe never starts, skips a screen, loses a draft or takes over a sideways drag.

**Not when** the Back button itself leads to the wrong place. [Trace the route first](plan-the-way-in-and-back.md). For a panel pulled down over the current screen, [choose the sheet's exits](choose-and-close-a-sheet.md).

## Method

1. **Try the visible Back button.** Write down the screen names in the stack, the selected item and any unfinished edit. Decide where the draft will live after leaving. If leaving would throw it away, offer a choice before that happens.
2. **Separate starting from finishing.** Begin a slow swipe from the leading edge, the left in a left-to-right layout and the right in a right-to-left layout. Turn round and release. The same screen, selection and draft should remain. Start again and finish. Let the navigator remove one screen. Never remove another in the swipe handler.
3. **Find out who gets the drag.** On iOS 26, UIKit can also start Back inside the page where nothing else needs that movement. Try the same sideways drag on open space, on a slider thumb and inside a row of photos. Move from the leading side towards the other side. Keep a custom drag within its control. A full-screen layer can intercept all three.

| Framework | Where to look |
|---|---|
| SwiftUI | Keep the Back button in NavigationStack. Try Slider or a horizontal ScrollView before adding a drag to the whole detail view. |
| UIKit | Keep UINavigationController's edge gesture. On iOS 26 or later, if a custom slider loses, make interactiveContentPopGestureRecognizer wait for the slider's drag recognizer to fail. Keep the slider's recognizer on the slider. |
| React Native | With React Navigation's native stack, call `usePreventRemove` while an edit needs protection. After confirmed discard, dispatch the original `data.action` once. |
| Flutter | CupertinoPageRoute supports an edge swipe. With PopScope's `canPop` set to false, the swipe never starts. Offer confirmation on a visible exit. |
| Flutter with go_router 18.0.2 | No slide or edge swipe? With the SDK's MaterialApp or CupertinoApp, `builder` gives NoTransitionPage. Use `pageBuilder` with MaterialPage or CupertinoPage keyed by `state.pageKey`. For apps rooted in material_ui or cupertino_ui, keep `builder`. |

## Worked example

A tailor opens Orders, Coat 16, then Photos. There are 3 screens and 4 photos. Photo 2 has a draft caption that reads “Move pocket up”.

**Wrong.** Swiping towards the previous photo from photo 2 returns to Coat 16. A second handler also removes Coat 16. Only Orders remains and the caption is gone.

**Right.** The row moves from photo 2 to 1. All 3 screens remain. At photo 1 the row can yield a further drag in that direction to Back. Cancelling leaves the caption in place. Finishing returns to Coat 16 with 2 screens left. Reopen Photos and check the caption on photo 2.

## Check

Repeat in both layout directions. Leave a working edge-only swipe alone. The first screen in a stack needs no invented Back button. A protected editor may require a tap to leave.

**Source:** Apple on UIKit in iOS 26, React Navigation and Flutter documentation and Flutter 3.50.4 source. The photo handoff and draft checks are our craft. See [sources](sources.md).
