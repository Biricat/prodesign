# Match controls to spoken commands

**Use it when** a voice command misses a visible button, a screen reader says “button” alone, or dictation sets off actions.

**Not when** the only issue is a device failing to recognise speech. First check what name the page provides.

## Method

1. Write the short words someone sees on the control. For a field, keep a visible label beside it while someone types. A hint inside an empty box can disappear.
2. Inspect the name the browser computes. Start it with the visible words together and in order. Native button text or a linked form label often does the work. A separate `aria-label` can override those words.
3. For repeated actions, add context after the label. Reuse the visible text in the page so both parts follow a translation. For an icon alone, name its action. Check the role and state too. Listen to the name in the language of the page. For a date, spelling out the month can prevent a voice swapping day and month.
4. Inspect shortcuts heard anywhere on the page. Include punctuation, capital letters and sequences. Let people turn printable shortcuts off, remap them to include a key like Ctrl, or limit each to its own focused control. Ignoring text fields alone leaves the rest of the page exposed.

## Worked example

Two rehearsal rooms have buttons marked “Save room”. The first has the name “Bookmark Studio 6”. Someone saying “Click Save room” may never reach it.

```html
<h2 id="studio6">Studio 6</h2>
<button id="save6" aria-labelledby="save6 studio6"
        aria-pressed="false">Save room</button>
```

Check for “Save room Studio 6”. Give Studio 7 its own pair of identifiers. When pressed, keep the label and set the pressed state to true. Show the state visually too. Give the page's S shortcut an off switch.

## Check

Turn shortcuts off. Speak a sentence containing S while focus is outside a field. Check neither room changed. Invoke the second button by name and check which room was saved.

**Source:** WCAG 2.2, 2.5.3 A, 4.1.2 A and 2.1.4 A. Naming pattern from ARIA Authoring Practices. Visible labels also follow W3C cognitive guidance. See [sources](sources.md).
