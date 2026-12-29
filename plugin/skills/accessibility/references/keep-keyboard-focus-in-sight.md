# Keep keyboard focus in sight

**Use it when** Tab seems to do nothing, a heading covers a control, or someone needs a long run of keys to get to work.

**Not when** the trouble begins as an item disappears. [Choose a return point](return-to-the-right-item.md) first.

## Method

1. Put the pointer aside. Press Tab through the page and Shift+Tab back. Count stops before the first useful action. Where they repeat, put a link before the group that takes focus past it. Make the link visible on focus.
2. Try Enter on links, Space on checkboxes and both on buttons. Try the arrows within groups. Check each exit. Keep closed panels hidden or inert so their controls cannot take focus.
3. Keep the browser's focus outline or draw a clear replacement. Check in the system's high contrast mode with the screen reader off, so its own frame cannot fool you.
4. On each scrolling area, measure bars that stay in place. Use `scroll-padding` there to leave room for them or `scroll-margin` on the targets. Allow space for the outline and measure again when the bar wraps.
5. Check both edges. Aim to show the whole control. Complete cover by page content is the concern under WCAG 2.4.11, with exceptions for movable and user-opened content.

## Worked example

A seed catalogue has 32 filters. Put “Skip filters” just before them and focus the results heading on activation. Tab once more to reach the first packet.

A fixed bar covers the first 64px. Going backwards, a link spans 24px to 56px from the top. All 32px are hidden. Try 72px of scroll padding at the top for the bar and 8px of clearance. Check again from below.

![The same link behind a bar and below it after allowing room](../assets/figures/clear-the-bar.svg)

## Check

Stop halfway, look away and find focus again. Repeat at [high zoom](keep-text-visible-at-zoom.md). Check that the link for skipping a group lands beyond its last control.

**Source:** WCAG 2.2, 2.1.1 A, 2.1.2 A, 2.4.3 A, 2.4.7 AA and 2.4.11 AA. NHS guidance on long groups. Clearance is our example. See [sources](sources.md).
