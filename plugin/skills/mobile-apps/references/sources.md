# Sources and limits

## Platform guidance

Android Developers, *Design for mobile*, under the Android documentation licence, CC BY 2.5. These are design recommendations. Check the versions, components and navigation choices of the actual project.

| Pages | Used for |
|---|---|
| Foundations, Accessibility, Design for motor skill | Android touch size and alternatives to gestures |
| Accessibility, Design for vision and Grids and units | Scalable pixels for Android text |
| Foundations, System bars and Translate iOS designs to Android | Gesture edges, platform controls, Up and Back |
| Layouts and navigation patterns, Predictive back design | Three to five destinations in an Android navigation bar, preview and cancellation |
| Layout basics, Edge-to-edge design | Keyboard, reach, cutouts and separate protection under status icons |
| Adapt layouts, Foldable Postures and orientation | Choosing panes and panels, hinge clearance |
| Onboarding, Notifications | Autofill, timing access requests, closing the invitation, grouping and opening notifications |
| Live update notifications | Finite tasks, status changes and consistent times |

## At home on iPhone

Read in December 2026.

| Source | Used for |
|---|---|
| Apple, *Human Interface Guidelines*: Branding, Gestures, Sheets, Buttons, Accessibility, Typography, Playing haptics, Edit menus | What people expect, and Apple's own word that a highly stylised app can feel familiar. 44 points is Apple's default, 28 its minimum |
| Apple, *Designing Fluid Interfaces*, WWDC 2018 | Press at touch down, following the finger, turning round halfway, momentum. Its numbers belong to its examples |
| Apple, WWDC 2025 session 284 on UIKit, and the reference pages for swiping back from the content, closing the keyboard by scrolling, scrolling to the top and marked text | Who gets a sideways drag in iOS 26, and how typing and scrolling work together |
| React Navigation, React Native and Flutter documentation, Flutter 3.50.4 source | What each framework does by itself. Check the versions the project has installed |
| go_router 18.0.2, [Material](https://github.com/flutter/packages/blob/go_router-v18.0.2/packages/go_router/lib/src/pages/material.dart#L7-L13), [Cupertino](https://github.com/flutter/packages/blob/go_router-v18.0.2/packages/go_router/lib/src/pages/cupertino.dart#L7-L12), [route builder](https://github.com/flutter/packages/blob/go_router-v18.0.2/packages/go_router/lib/src/builder.dart#L265-L287) and [page choice](https://github.com/flutter/packages/blob/go_router-v18.0.2/packages/go_router/lib/src/builder.dart#L358-L391) | go_router looks for MaterialApp from `material_ui` or CupertinoApp from `cupertino_ui`. With the same names from `package:flutter/material.dart` or `package:flutter/cupertino.dart`, a GoRoute with `builder` falls back to NoTransitionPage. An explicit page from `pageBuilder` takes precedence |
| Heuwing, Köller, Schanz and Mandl, *Usability of Gesture-based Mobile Applications for First-time Use*, 2015 | 30 people, two to-do apps. 50 against 19 errors that are hard to undo over eight tasks, 13 against 12 in the last four, 18 against 7 people preferred the app with buttons |
| Pages, help pictures and reviews of Things, Fantastical and Flighty | What a look of one's own changes and keeps. Looked at, not tried on a phone |

The study compares two whole apps on iPhone and Android, so it speaks for visible controls and not for Apple's style. The groups must, should and free are ours.

## Account creation

GOV.UK Design System, *Create accounts*, in the Service Manual collection under OGL 3.0. Use clear labels for creating an account and signing in. The native autofill hints and keyboard choices here are our craft.

The iPhone SDK headers `SecSharedCredential.h` and `UITextInputTraits.h` describe the domain entitlement for shared website credentials and the username and new password field types. They do not promise a save prompt. Checking the website configuration and grouping fields in Flutter are practical suggestions. We could not verify Flutter behaviour in a local SDK.

## Standards and local checks

W3C, *Understanding WCAG 2.2*, under the W3C document licence. The explanations cover web criteria 1.4.4 Resize Text, 2.5.1 Pointer Gestures, 2.5.2 Pointer Cancellation, 2.5.4 Motion Actuation, 2.5.7 Dragging Movements and 3.3.8 Accessible Authentication (Minimum). The last covers signing in to an existing account. We also test paste and autofill when creating one. Using these tests on a native app is our craft. Passing them cannot establish compliance.

The project's press checks and tests look for clues in Swift, Kotlin, Dart and React Native code. A wrapper can supply feedback that a source scan misses. Our earlier checks of sample app code did not test touch on phones.

## Offline work

The offline workflow is our craft. Check what the service actually supports before promising downloads, retries or conflict resolution. A phone cannot guarantee that the service will recognise a repeated request.

## Gaps

The iPhone starting size, sheet exits, state recovery and framework repairs, including the React Native guard, are practical suggestions. Verify them against the project's installed libraries and on the intended device. We have no comparison study of these designs. The examples, layout calculations and drawings are ours. The numbers describe those examples unless a platform recommendation is named.
