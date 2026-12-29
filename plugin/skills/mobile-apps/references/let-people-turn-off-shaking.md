# Let people turn off shaking

**Use it when** shaking, tilting or moving in front of a sensor tells the app to do something.

**Not when** motion is the thing being measured, as in a step counter, or a person uses a system access feature to operate the phone. Keep that feature available.

## Method

1. Name the command that the movement triggers. Put a labelled button for that command on the same screen. Make it work when the phone lies flat.
2. Give people a way to stop the app reacting to that movement. If an existing system setting controls the exact input, verify its effect. Otherwise add a switch with a name that spells out what moves and what happens.
3. Send both routes to the same command. Apply the switch to the sensor route alone. Keep the choice across visits. A setting to reduce animation answers a different question.
4. Listen only while the relevant view is active and the switch is on. Check again before acting on a delayed signal. Ignore extra signals from the same movement. Test what happens as another view opens.

## Worked example

In a SwiftUI rehearsal app a tilt turns to the next cue. Put “Next cue” near the script and “Tilt to advance” in reading settings. Keep the current cue in the script view's state.

From cue 6 of 12, one tilt advances to 7. Turn the switch off. Tilt twice. Cue 7 stays put. A tap advances to 8. Reopen the script and check that tilt is still off. Show “End of script” at cue 12 and guard both routes there.

## Check

Try the task with the phone fixed upright. Then carry it while the switch is off. Return from the settings view several times and enable tilt again. One movement should still advance exactly one cue. If you cannot try the sensor, report this as a test plan.

**Source:** WCAG 2.5.4 for the web. Applying it to a native app and handling repeated events are our craft. See [sources](sources.md).
