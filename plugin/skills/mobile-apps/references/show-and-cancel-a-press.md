# Show and cancel a press

**Use it when** a custom button feels dead, a scroll starts an action or a quick second tap sends a request twice.

**Not when** the action must start at contact, as on a playable drum pad. Check release and interruption for that instrument separately.

## Method

1. Hold a finger on the control. Look for a change around the finger where it can be seen. Inspect the shared button before adding a second effect.
2. Keep the pressed appearance temporary. Clear it when scrolling takes over or the system interrupts the touch. Use the control's normal activation event for the action.
3. Follow the input through the project's framework. These are places to inspect.

| Framework | Check |
|---|---|
| SwiftUI in Swift | Keep a Button. In a custom ButtonStyle use configuration.isPressed to show contact. |
| Compose in Kotlin | Check whether a custom clickable removes the usual indication. Restore it or draw the pressed state. |
| Flutter | Prefer the app's button. Check InkWell on a visible Material surface if a bare GestureDetector gives no feedback. |
| React Native | Inspect the pressed value in the Pressable style function. Keep the action in onPress. |

4. Separate pressing from waiting. Guard a pending request against a second activation. Show progress until the outcome arrives. For timing and movement see `motion`.

## Worked example

A React Native repair log has “Send report”. Press and scroll away. The temporary highlight clears, with zero requests. Now tap twice before the next render.

Keep the guard in a ref with `const pending = useRef(false)`. At the start of the shared send action return if `pending.current` is true. Otherwise set it to true immediately, before starting the request. Use state only for the busy appearance. Both calls can see the same old state. Expect one request.

On definite rejection, clear the guard and offer Retry. One retry brings the count to two. On success retire the action. If the result is unknown, check the saved status before allowing another send.

## Check

Use test data. Try release inside, slide well outside and release, scroll, interrupt, retry and activate with a screen reader. Count requests separately from visible highlights.

**Source:** Project code checks and our craft. WCAG 2.5.2 describes web cancellation options. These framework hints need runtime checks. See [sources](sources.md).
