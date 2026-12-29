# Draw one icon

**Use it when** the meaning is clear and there is no suitable drawing in the project.  
**Not when** a symbol is prescribed or the real problem is which action people expect.

## Method

1. Collect two views of the object. Sketch its outer edge in solid ink from each view. For a tool, try looking straight at the working end and then across its side.
2. Name the nearest object it might be mistaken for. Find the part that separates them. Give that part enough space to survive the smallest use.
3. Use the same drawing box as the nearest family member. Block out the main masses using simple shapes. Let parts that belong together overlap firmly. Open a clear gap where they should separate.
4. Join the masses. Cut out the most important hole first. Add one detail at a time while looking at a small copy. Remove details that change nothing about recognition.
5. Try the drawing in its row with real words. Check a second reading with someone who has yet to hear the brief. Keep the editable shapes as well as the joined copy.

## Worked example

A tool library needs a key beside “Locker keys”. End on, a key looks like a short bar. In side view, the hole in the handle and the teeth separate it from a lollipop.

In a 24 unit square, centre the ring at (7, 12). Its outer radius is 5 and the hole has radius 2. Join the bar to the ring. Leave 3 units between the teeth. The key spans x = 2 to 22 and y = 7 to 17.

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" aria-hidden="true">
  <title>Locker key</title>
  <desc>A round handle and two teeth pointing down.</desc>
  <circle cx="7" cy="12" r="3.5" stroke="currentColor" stroke-width="3" fill="none"/>
  <path fill="currentColor" d="M10 11H22V17H20V14H17V17H15V14H10Z"/>
</svg>
```

Inline, `currentColor` follows the text colour. The visible label already names the key, so `aria-hidden` keeps the drawing silent.

## Check

- Does the hole stay open against the actual background?
- Do the teeth meet the bar cleanly in the export?
- If people expect account security, does the wording settle it?

**Source:** GOV.UK Icons, creating icons, supports starting with the outer shape. The two views, geometry and checks are our craft. See [sources](sources.md).
