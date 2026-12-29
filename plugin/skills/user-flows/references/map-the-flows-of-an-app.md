# Map the flows of an app

**Use it when** you plan a new app, take over an old one, or nobody can say what happens after a screen.

**Not when** the question is about one screen. Use `interface-design`.

## Method

1. **Start with reasons, not screens.** List what brings people here: a thought to write down, an alert, a bill, a friend's link. Each reason with its own result is a flow.
2. **Name each flow by its result:** "a thought becomes a task", not "Add screen". One screen can serve several flows, and one flow can cross many screens.
3. **Write every way in.** The button, but also the widget, the alert, the shared link, the search, and the app opened again after a week.
4. **Follow the steps.** At each one write what people can do and what can happen without them: the timer ends, the signal drops, the session expires, someone else takes the last place.
5. **Mark the ends.** A **result**, in words that people would use. A **safe stop**, where they leave without loss. Everything else must lead on.
6. **Write what has to be kept** if they stop halfway, and where they come back to.
7. Save it in `.prodesign/flows.json` and run `prodesign flows check`. See [write the flow file](write-the-flow-file.md). Use a question mark for what you do not know. An honest gap is worth more than a guess.

Describe a screen twice if what people can do there differs: signed in or not, first time or later, free or paid.

## Worked example

A swap shelf for houseplants. The team listed eleven screens. Asked for reasons, it found six flows: offer a plant, find one, arrange the handover, say it went wrong, join, leave.

"Arrange the handover" had no screen at all. People agreed on a time in the chat, and neither side could mark the plant as gone. The shelf was full of plants that no longer existed. The missing flow explained a complaint that eleven good screens did not.

## Check

Tell each flow as one sentence: "Someone who ... gets ... and then ...". If you need "or" twice, split it. If the sentence has no result, it is a menu.

**Source:** GOV.UK on mapping a whole problem, Nielsen Norman Group on journeys and flows. The form of the map is ours. See [sources](sources.md).
