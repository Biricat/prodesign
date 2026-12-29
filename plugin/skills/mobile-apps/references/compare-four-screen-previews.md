# Take screenshots and compare screen previews

**Use it when** building or changing an app screen. Capture it and open every picture yourself.

**Not when** checking taps or screen reader announcements. Test those separately.

## Method

Use trusted code and cached dependencies. Check `prodesign settings`. Skip methods disabled by the user or the `iphone` and `android` settings without asking again. Downloads require permission.

1. **Prefer the running app.** Capture its desktop, simulator or emulator window. For web builds use `prodesign see <local-address>`. Inspect a supplied screenshot with `prodesign look <image>`. Check the version and state.
2. **Try a simulator or emulator.** Run `prodesign see <screen-file>`. If `NOT SEEN` includes a plan, check the project, tools, target and permissions, then execute it. Prefer a running device. Otherwise time the boot of an existing one. Build and install as needed, open the screen and capture it. Restore settings and shut down only what you started. If slow, report startup time and offer previews next time.
3. **Try a framework preview.** Open any returned `PREVIEW`. Use `prodesign see <screen-file> --preview` to skip device discovery. React Native needs a default export without required props, local `esbuild` and `react-native-web`. Try Xcode previews for SwiftUI or existing Paparazzi or Roborazzi tests for Compose.
4. **Use a real phone only with its owner's permission for that picture.** Have them open the screen first. Quote their exact permission with `--said` when capturing.
5. **If nothing works**, report what remains unseen and what to install or enable.

## Flutter

Try a public widget callable without arguments. In `lib/main.dart` the preview can pick a local widget named in a simple runApp call. It skips startup. Check that the right screen appeared.

For required inputs, adapt the printed example in a new test file. Replace each sample with local data or a test double, a substitute for a service. For a shop package, `test/screen_preview.dart` could look like this.

```dart
import 'package:flutter/material.dart';
import 'package:shop/order.dart' as app;
Widget prodesignPreview() => app.Order(name: 'Lena', onSend: () {});
```

Run `prodesign see test/screen_preview.dart --preview`. A `Future<Widget>` can prepare data first. Fix any named compiler error before retrying.

## Compare

Open all four pictures with fixed data. Keep warnings about substitutes visible. Text scaling and themes may differ on a phone. Blank pictures, unreadable blocks and loading screens leave the intended state unchecked.

| View | Inspect |
|---|---|
| Usual, 390 × 844 | Main action and label |
| Small, 320 × 640 | Missing words and controls |
| Large, 320 × 640 at 2× text | Row growth against small |
| Dark, 390 × 844 | Legibility against usual |

Inspect reported clipping. Can scrolling reveal the words? Checks may miss overlapping controls or text painted on a canvas.

## Worked example

At 320 wide with margins of 16, 288 units remain. “Saturday collection” at 208, a gap of 12 and “Change” at 96 need 316. Try [stacking the action](let-rows-grow-with-large-text.md).

## Check

Where possible, capture the same states, keyboard and a safe press in the running app. Use fresh filenames. Report what you saw and what remains unchecked.

**Source:** Sizes from `prodesign see`. Our method and examples use assumed widths and calculated space.
