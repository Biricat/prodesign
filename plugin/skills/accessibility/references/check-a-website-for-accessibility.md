# Check a website for accessibility

**Use it when** someone wants a site review, a list of barriers or a repair plan.

**Not when** one fault is already known. Reproduce it first and use its repair guide. A formal conformance assessment needs a defined scope and a full review against the applicable criteria.

## Method

1. Record the site version, date, intended audience, target standard and access available. List the tasks people depend on. Mark restricted areas you cannot inspect.
2. Pick an entry page and each step of an important task through confirmation and return. Add a page for each distinct layout or feature still missing, such as a video, table or account screen. Write down why each is in the sample.
3. Start with shared navigation and [page structure](make-a-page-easy-to-navigate-by-ear.md). Then follow the task in order. Open menus and dialogs. Include loading, no matches, invalid input, recovery and success where relevant. A single address can hold many states.
4. Repeat using keyboard alone, a screen reader, a pointer without dragging and zoom. Check contrast with the skill `colour`. Record the steps, settings, expected result and actual result. Note any route you could only inspect in code.
5. Rank by effect on the task. Start with blocked completion and loss of work, then costly detours, then smaller delays. For similar effects, address the shared cause first. Group repeated instances and retest after repair.

## Worked example

A studio's class booking route covers five pages. Start at Home, then Timetable, Class details, Booking and Confirmation. Add the video tour for six pages. Test Booking with a missing name, then correct it. That gives two states on one page.

Tab skips a clickable Confirm span. The tour has two unclear links with nearby explanations. Fix Confirm first. Report both link locations together. Leave unvisited pages unrated.

## Check

Can someone reproduce the first barrier and identify the last step you reached? List skipped pages, states and access tools. Keep unresolved questions separate from observed faults.

Use one row per barrier.

| Page | Step | What happened | Who is stopped | Repair |
|---|---|---|---|---|
| Booking | Tab to Confirm | Tab skips Confirm | Keyboard users | Use a native button |
| | | | | |

**Source:** Professional Web Accessibility Auditing Made Easy on sampling and transitions. The order, priority method and example are our craft. See [sources](sources.md).
