# Match iPhone scrolling and typing

**Use it when** a list fights the finger, a keyboard jumps, letters land in the wrong place or selecting a word feels awkward.

**Not when** the keyboard simply covers a field or button. [Measure the space above the keys](keep-the-field-above-the-keyboard.md). For keyboard types and autofill, [set up the fields](set-up-phone-fields-for-sign-up.md).

## Method

1. **Find the list that should move.** Flick it, stop it with a finger and reverse. Tap the status bar at the top. If two lists move or neither responds, check which one receives that tap. Try the normal scrolling control without any extra drag or animation.
2. **Keep a place in the list.** In a conversation, note the first readable message and its distance from the top. Read older messages while a new one arrives. Keep the same line in view. Follow new messages if the person was already at the end.
3. **Watch the keys and the reply field together.** Pull the keyboard partway down, then push it back. If they move separately, check for a second animation or a handler that ends editing as soon as the drag starts.
4. **Let the field edit.** Try the standard selection handles, Copy and Paste. Some keyboards hold unfinished words, called marked text, while someone chooses a character. Replacing the whole value after every key can lose that choice or move the cursor. If possible, tidy the text when editing ends.

| Framework | Where to look |
|---|---|
| SwiftUI | Start with List or ScrollView and TextField or TextEditor. Try `.scrollDismissesKeyboard(.interactively)` on the scrolling view. Keep the reply field inside the keyboard safe area. |
| UIKit | Enable `scrollsToTop` on just one visible UIScrollView. Set keyboardDismissMode to `.interactive` for a reversible pull. Leave text alone while the field's markedTextRange has a value. |
| React Native | Enable scrollsToTop on the main ScrollView alone. Try `keyboardDismissMode="interactive"` on iOS. Check whether the app keeps setting TextInput's selection back to the end. |
| Flutter | Connect the primary list to CupertinoPageScaffold for the status bar tap. Keep the default edit menu for supported writable fields on iOS 16 or later. The `onDrag` option dismisses the keyboard when dragging starts. Leave that difference alone if editing still works. |

## Worked example

In a delivery chat, read message 12 of 30. In the reply “Meet at gate 4”, select just the last digit. Message 31 arrives. Paste “12”.

**Wrong.** The list jumps to message 31 and the field resets the cursor to the end. The reply says “Meet at gate 412”.

**Right.** Keep message 12 in view and the digit selected as the new message arrives. Pasting replaces the digit. The reply reads “Meet at gate 12”.

## Check

Repeat at the end of the conversation. Try fast typing with predictions on, then a keyboard that offers a choice of characters. Check that cancelling a pull preserves the draft. A picture cannot verify this.

**Source:** Apple, React Native and Flutter documentation and Flutter 3.50.4 source. The chat example and reading position check are our craft. See [sources](sources.md).
