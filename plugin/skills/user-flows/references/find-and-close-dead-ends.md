# Find and close dead ends

**Use it when** people quit in the middle, reload, or ask "what do I do now?".

**Not when** a finished thing simply ends. A receipt, a sent letter, a deleted account may stop.

## Two questions, not one

A dead end is a place where someone can **neither finish nor leave safely**. Ask both: Can I still get what I came for? If not, can I leave without losing anything? A flow that offers nothing but Cancel passes the second and fails the first.

## Method

1. Run `prodesign flows check`. It walks from every way in and names each trap with the shortest path to it.
2. Then look where maps are usually silent:
   - **OK as the only button.** "No access to the microphone. OK." and then?
   - **Empty.** Nothing found, nothing yet, all done.
   - **Waiting** that never ends. What after ten seconds, what after an hour?
   - **No.** Permission refused, payment declined, code expired, place taken.
   - **Gone.** The alert leads to something deleted.
   - **Loops.** Try again, the same error, try again.
   - **The wrong door.** Back leads to the start and not to where they came from.
3. **Close it with the smallest honest thing.** Best: the way on ("Open Settings", "Pick another time"). Else keep what they have and say when to return. Else a person to ask.
4. **Check the way out for loss.** Whatever was typed, chosen or paid has to survive it.
5. Walk it again from the way in, not from the repaired screen.

## Worked example

A clinic's booking page. "This time was just taken. Try again." The button reloads the page and empties the form. Six out of ten who saw it did not book (made-up numbers).

Closed: "Someone just took 10:40. Still free that morning: 10:00 and 11:20." One tap books, and the form stays filled. If the whole day is full, "Tell me when a place opens" ends the flow safely.

## Check

For each message in the product: what can people press, and does it bring them closer or out? "OK" is an answer only if everything is.

**Source:** the split into finishing and leaving follows work on workflow soundness, see the research notes. The list is our craft. See [sources](sources.md).
