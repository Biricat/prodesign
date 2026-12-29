# Keep the field above the keyboard

**Use it when** typing hides a field, error or action, or a bottom bar floats too far above the keys.

**Not when** a browser page breaks at narrow widths even with the keys hidden. See `layout`.

## Method

1. Mark the keyboard, system bars and fixed controls in window coordinates. Recheck when suggestions appear.
2. Find which container shrinks. Try one repair.

| Framework | Repair |
|---|---|
| SwiftUI | Let the form respect the keyboard safe area. Limit ignoresSafeArea to the background. Use a ScrollView for long forms. |
| Compose | Apply Scaffold padding once. Mark it consumed with consumeWindowInsets and use imePadding for the remaining keyboard space on the scrolling form. |
| Flutter | Let Scaffold resize with resizeToAvoidBottomInset enabled. Remove duplicate bottom padding from viewInsets in the resized body. |
| React Native | If the window already shrinks, remove any second lift from KeyboardAvoidingView. Otherwise try that wrapper around a scrolling form and check the header offset. |

3. Count overlapping space once. If the window already ends above the keys, measure from that edge.
4. Scroll the focused field and message into view. Reserve space for fixed actions. If necessary, let actions scroll or expand the sheet.
5. A late reply can add or lengthen an error without moving focus. After layout, measure again. Scroll just enough to reveal the active field and its message. Leave focus where it is.
6. Provide a visible button for keypads without Return. Preserve text and cursor position when closing the keyboard.

![An error hidden by a footer above the keyboard](../assets/figures/keyboard.svg)

## Worked example

A 760 dp window loses 284 dp to the keyboard including navigation space. That leaves 476 dp. A 60 dp footer leaves 416.

The error under “Delivery note” ends at 450. To leave an 8 dp gap, scroll up by 450 + 8 − 416 = 42 dp. The message now ends at 408. Recalculate when a translated message wraps.

## Check

Reach the last field with large text in landscape. Keep the cursor there. Delay the error, then extend it by a line. Check the last line and cursor after each change. Try hardware and floating keyboards. Check mid-screen fields too.

**Source:** Android Developers on layout and system bars. Framework repairs and arithmetic are ours. See [sources](sources.md).
