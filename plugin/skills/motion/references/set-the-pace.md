# Set the pace

**Use it when** an entrance drags, repeated actions feel slow or motion seems to skip.
**Not when** the object should follow a finger. Track that input directly until release.

## Method

1. Mark input, first visible response, first usable result and final rest on one timeline. A long delay before the first change points to waiting or blocked work. Shortening the final flourish cannot fix that.
2. Count how often one person sees this. Use the nearest existing duration. In a new project try these starting points of ours.

   | Move | First duration |
   |---|---|
   | Small selection mark | 120 ms |
   | Menu or card | 180 ms |
   | Large panel | 280 ms |

   For frequent work, shorten the travel or skip it. [Try a menu in code](a-first-move-in-five-toolkits.md).

3. Draw positions at equal time intervals. Use `ease-out` for arriving, so the last gaps shrink. Try `ease-in` for leaving, so they grow. For movement between two visible positions try `ease-in-out`. Use `linear` for constant speed. Compare the same distance first.
4. Count the whole sequence. For equally staggered starts, total time is the duration of one item plus the gap between starts multiplied by the number of remaining items. Group items that can arrive together.
5. If a recording shows uneven gaps between frames, inspect the work during those frames. On the web try moving a layer with a transform when moving an edge repeatedly lays out the page. Measure again. Verify that surrounding items still end in the right places.

## Worked example

A booking view reveals 8 time slots. Each takes 160 ms and starts 60 ms after the previous one. The last finishes at 160 + 7 × 60 = 580 ms. A visitor aiming for the final slot has to wait if it starts hidden.

Show all slots together. Try moving only the selection mark 32 px over 160 ms. Sample every 40 ms. Both rows show positions from the start.

| Travel | Start | 40 | 80 | 120 | 160 ms |
|---|---|---|---|---|---|
| Even, px | 0 | 8 | 16 | 24 | 32 |
| Slowing, px | 0 | 14 | 24 | 30 | 32 |

The second version covers 24 px by halfway. Both land together.

![Equal time steps with two ways of covering 32 pixels](../assets/figures/spaced-arrivals.svg)

## Check

Try choosing the last slot immediately, then another before the mark arrives. The selection should follow the latest action. Compare at normal speed on the slowest available target device.

**Source:** web.dev on tracing and rendering. The timing choices and arithmetic are ours. See [sources](sources.md).
