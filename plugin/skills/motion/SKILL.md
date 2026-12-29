---
name: motion
description: Plan motion and sound for screens and product clips. Use for animations, transitions, easing, slow menus, button feedback, celebrations, skeletons, loading, scrolling, slideshows, reduced motion, animated logos, loops, drawn gestures, moving titles, clicks, vibration and speech over sound.
---

# Motion

A person should know what changed and what they can do next. Start with the still result and give each movement or sound a reason to be there.

## Tools: run these first

Pick the check that fits the material. For a single unresponsive button, start with [answer a press](references/answer-a-press.md).

| Need | Check |
|---|---|
| Find a control to reuse in the project | `prodesign parts button` |
| Check pressed states, repeated sends and transition timing on a local test page | `prodesign feel order.html --seen often` |
| Review a clip or drawing | Step through its frames with the time and frame number visible. Inspect possible flashes before playback. |
| Review audio | Compare the separate tracks and the final export over the same passage. |

Replace `order.html` with a disposable local test page. The tool presses real controls. Choose `often`, `daily` or `rarely` per person. Review timing warnings. Check touch, sound and interruptions separately.

## Process

1. **Read the brief.** Keep the user's choices, existing components and platform behaviour. Identify the task, device, setting and how often the action repeats.
2. **Draw the settled states.** Include the view after a cancellation or failure. For a clip, sketch the first picture, key actions and ending.
3. **Pick the change to follow.** Keep a landmark still. Try the task with immediate changes and sound off.
4. **Set the order.** Mark the trigger, response, travel, readable hold and end. Place optional sound or vibration on the event it confirms.
5. **Compare one change at a time.** Keep distance fixed while trying two speeds. Keep duration fixed while trying two paths.
6. **Break the sequence.** Reverse early, act twice, switch motion preference during playback and try a slow response.
7. **Hand over the result.** Include the trigger, timing, curve, cancellation behaviour and still or quiet version. State which devices, exports and settings you actually checked.

## Core rules

- Pressing, sending and succeeding are separate events. Show each at the moment it becomes true.
- Let people act while effects settle. Keep the next target in reach.
- A still image, label or control should preserve the information people need when a cue is missed.
- Keep routine actions short. Give reading and understanding their own time.
- Test the whole sequence, including the return to the beginning.

## Fault to fix

| Request or problem | Start here |
|---|---|
| “Make my site feel alive” as people scroll | [Choose one useful movement](references/decide-what-to-move.md) |
| A little celebration when a lesson ends | [Mark completion once](references/decide-what-to-move.md#celebrate-a-finished-lesson) |
| A short product clip for social media | [Plan the opening, demonstration and ending](references/animate-a-logo.md#plan-a-product-clip-for-social-media) |
| Slide open a menu or FAQ | [Start in one of five toolkits](references/a-first-move-in-five-toolkits.md) |
| Add a loader, progress bar or skeleton | [Show the wait and recovery](references/show-a-loading-state.md) |
| Move between pages | [Keep the return path](references/move-between-pages.md) |
| Animate a logo or intro | [Plan the reveal and final hold](references/animate-a-logo.md) |
| The button looks untouched or sends twice | [Separate contact from activation](references/answer-a-press.md) |
| People lose an item after a change | [Keep its identity visible](references/decide-what-to-move.md) |
| An entrance drags or stutters | [Time the last item and inspect frames](references/set-the-pace.md) |
| A panel jumps or hides a focused link | [Reverse from the current picture](references/reverse-an-unfinished-move.md) |
| Reduced motion leaves a blank view | [Render the settled state](references/work-without-motion.md) |
| Shake or tilt triggers a shortcut | See `mobile-apps` for sensor input |
| A loop catches or flashes | [Check across the join](references/check-a-loop.md) |
| A slideshow advances by itself | [Give the reader a lasting pause](references/work-without-motion.md) |
| A title vanishes too soon | [Count fully readable frames](references/time-a-title.md) |
| A foot slides or an arm looks rigid | [Pin contacts and compare poses](references/draw-a-clear-gesture.md) |
| A sound or vibration gives the wrong signal | [Match the cue to the event](references/choose-a-sound-cue.md) |
| Speech gets lost | [Measure both tracks during speech](references/keep-speech-clear.md) |

## Done when

- The result is clear after one action, a rapid repeat and a cancellation.
- People can complete the task with optional effects disabled.
- Words remain readable in the final crop. Repeats and sound cues have been checked together where they coincide.
- Any limits on the checks are recorded.

## Leave alone

Preserve working native feedback. Avoid adding travel to routine actions by habit. Use `mobile-apps` for platform gestures, `accessibility` for a full keyboard or screen reader review and `charts-and-maps` for the meaning of gaps in data.

## References

### Buttons and screens
- [A first move in five toolkits](references/a-first-move-in-five-toolkits.md)
- [Show a loading state](references/show-a-loading-state.md)
- [Move between pages](references/move-between-pages.md)
- [Answer a press](references/answer-a-press.md)
- [Decide what to move](references/decide-what-to-move.md)
- [Set the pace](references/set-the-pace.md)
- [Reverse an unfinished move](references/reverse-an-unfinished-move.md)
- [Work without motion](references/work-without-motion.md)

### Drawings and playback
- [Animate a logo](references/animate-a-logo.md)
- [Check a loop](references/check-a-loop.md)
- [Time a title](references/time-a-title.md)
- [Draw a clear gesture](references/draw-a-clear-gesture.md)

### Sound
- [Choose a sound cue](references/choose-a-sound-cue.md)
- [Keep speech clear](references/keep-speech-clear.md)

### Terms and evidence
- [Glossary](references/glossary.md)
- [Sources and limits](references/sources.md)
