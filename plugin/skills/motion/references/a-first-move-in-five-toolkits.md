# A first move in five toolkits

Read only the example for your toolkit.

**Use it when** a menu or FAQ answer should slide into view.
**Not when** changing pages. [Use the navigation pattern](move-between-pages.md).

## Method

1. Start with the platform control and keep its built-in motion. Check opening, closing and focus without animation.
2. For a custom reveal, slide the contents a short way into their open space. Close immediately. Keep the trigger still.
3. Native examples assume standard imports, a button setting `open` and content named `panel`. Where indicated, pass the live motion preference as `reduce`.

## Worked example

The shop menu slides up 8 units in 180 ms. Use CSS pixels on the web, points in SwiftUI and density-independent units on mobile elsewhere. These are our starting values.

### Web

For an FAQ put the question in `<summary>`. Replace the navigation with the answer and keep the `panel` class.

```html
<details class="shop">
  <summary>Shop</summary>
  <nav class="panel"><a href="/prints">Prints</a></nav>
</details>
<style>
.shop:not([open]) > .panel { display: none; }
@media (prefers-reduced-motion: no-preference) {
  .shop[open] > .panel {
    transition: transform 180ms ease-out, display 180ms allow-discrete;
  }
  @starting-style {
    .shop[open] > .panel { transform: translateY(8px); }
  }
}
</style>
```

The starting style supplies the first position after `display: none`. Without support the menu still opens. For an animation with several stages see [keyframes](animate-a-logo.md).

### Flutter

Read the system preference in the build method.

```dart
if (!open) return const SizedBox.shrink();
if (MediaQuery.disableAnimationsOf(context)) return panel;
return TweenAnimationBuilder<double>(
  tween: Tween(begin: 8.0, end: 0.0),
  duration: const Duration(milliseconds: 180),
  curve: Curves.easeOut,
  builder: (_, y, child) =>
      Transform.translate(offset: Offset(0, y), child: child),
  child: panel,
);
```

### React Native

Render `<Reveal reduce={reduce}>{panel}</Reveal>` only when open. Read `AccessibilityInfo.isReduceMotionEnabled()` and follow `reduceMotionChanged` in the parent. Default to still while waiting.

```jsx
function Reveal({reduce, children}) {
  const y = useRef(new Animated.Value(8)).current;
  useLayoutEffect(() => {
    if (reduce) { y.setValue(0); return; }
    const move = Animated.timing(y, {
      toValue: 0, duration: 180, easing: Easing.out(Easing.quad),
      useNativeDriver: true
    });
    move.start();
    return () => move.stop();
  }, [reduce, y]);
  return <Animated.View style={{transform: [{translateY: reduce ? 0 : y}]}}>
    {children}
  </Animated.View>;
}
```

### SwiftUI

Use the environment setting inside the view that owns `open` and `panel`.

```swift
@Environment(\.accessibilityReduceMotion) var reduce
var body: some View {
    VStack {
        if open {
            panel.transition(.asymmetric(
                insertion: reduce ? .identity : .offset(y: 8),
                removal: .identity))
        }
    }
    .animation(reduce ? nil : .easeOut(duration: 0.18), value: open)
}
```

### Jetpack Compose

Pass the app's motion setting as `reduce` and supply `panel` as a composable function. Also test Android's animator scale at zero.

```kotlin
val distance = with(LocalDensity.current) { 8.dp.roundToPx() }
if (reduce) {
    if (open) panel()
} else {
    AnimatedVisibility(
        visible = open,
        enter = slideInVertically(tween(180, easing = LinearOutSlowInEasing)) {
            distance
        },
        exit = ExitTransition.None
    ) { panel() }
}
```

## Check

Open, close at 90 ms and reopen. Try the first link. Close and tab past the panel. Repeat with reduced motion. Switch the preference while the panel is open. Changing its wrapper can reset fields or focus. Keep the draft outside that wrapper and verify the same field stays active. Verify the trigger stays fixed and closed links stay out of reach.

**Source:** MDN on entry transitions. Our examples require testing in the target app. See [sources](sources.md).
