# Show what a button did

**Use it when** a button looks dead, submits twice or stays pressed after the person lets go.

**Not when** the only job is to visit a destination. Give it a link.

## Method

1. Name the action and its object. Use an ordinary button. On a form, make the type explicit so a secondary action cannot accidentally submit it.
2. Check the resting, hover and keyboard focus states. Make focus easy to spot even when the pointer is elsewhere. While someone presses the button, show a temporary change. For an ordinary command use normal click behaviour so dragging away before release cancels the press.
3. Separate that momentary press from a lasting choice. A toggle button can stay on after release. Keep its name steady and expose the choice with `aria-pressed` on the web. A command that runs once needs no lasting pressed state.
4. **Busy.** For a slow action, show what is happening close to the button. Prevent repeat submissions by click or keyboard while it runs. Preserve a useful place for focus. On completion show the actual result. For a lost reply, [check the outcome](handle-waiting-and-failure.md).
5. **Disabled.** Explain the missing condition beside an unavailable control, where people can read it without hovering. If an answer needs correcting, consider letting people try the action and pointing to the error. Colour alone cannot explain what to fix.

## Worked example

A photo library lets an editor choose 3 pictures. Each has a "Favourite" toggle. Turning it on for the first picture leaves the selection at 3.

"Export 3 pictures" starts a job. Show "Preparing 3 pictures" nearby while it runs. Two quick presses should start one export. When ready, offer the resulting download. If nothing is selected, explain "Select pictures to export" near the unavailable control.

## Check

Press down on Export and release outside. Expect zero jobs. Try again with a slow test response, then press Enter while waiting. Expect one job and one download.

**Source:** W3C on pointer cancellation and toggle buttons. GOV.UK reports duplicate sends. The busy state and export checks are ours. See [sources](sources.md).
