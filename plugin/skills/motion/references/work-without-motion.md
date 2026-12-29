# Keep the task working without motion

**Use it when** a page moves as people scroll, product photos advance automatically or a motion preference changes during playback.
**Not when** the concern is flashing. [Check the original sequence](check-a-loop.md) even if there is a still version. For a shake or tilt shortcut see `mobile-apps`.

## Method

1. Start with the settled view. Keep the selection, position and result visible. For an instructional move, offer ordered stills with the key positions labelled.
2. Leave ordinary scrolling alone. Allow optional travel, zoom, parallax and animated image sources only when the person has no preference for reduced motion. [See implementation examples](a-first-move-in-five-toolkits.md).
3. For scripts, read the preference at startup and listen for changes. Cancel running effects and pending repeats. Show the current result immediately, even if no animation end event occurs.
4. Give people control of automatic content beside other material. For movement, scrolling or blinking lasting over five seconds, offer pause, stop or hide. For automatic updates use those controls or a frequency setting, even for brief changes. Essential activity has an exception.

## Worked example

A shop wants a slideshow of 4 bag photos with 6 seconds per photo. A complete pass takes 24 seconds. Keep the price and order button still. Show one photo and its caption at a time. Remove hidden slides from the tab order.

Give the gallery native buttons for Play or Pause, Previous and Next. Put the playback control first. Stop rotation when focus enters or the pointer hovers over the gallery. Wait for an explicit Play before restarting.

Use the gallery's own `play` and `pause` routines. Pause must cancel the timer, keep the current photo and update the button label.

```js
const motion = matchMedia('(prefers-reduced-motion: no-preference)');
if (motion.matches) play();
else pause();
motion.addEventListener('change', () => {
  if (!motion.matches) pause();
});
```

## Check

Switch to reduced motion on photo 3. Wait longer than 6 seconds. Photo 3 should remain. Press Next twice to reach photo 1. Move focus elsewhere, restore the preference and wait. The gallery should still be paused.

**Source:** WCAG 2.2 on automatic content and interaction animation. W3C carousel pattern and web.dev on live preferences. Example ours. See [sources](sources.md).
