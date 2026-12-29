# Weigh a finding

**Use it when** an audit has more than a handful of findings, or two people disagree which one comes first.

**Not when** there is one fault and it is plain. Repair it.

## Method

1. **Ask what happens to people,** not how bad it looks.
   - **Blocks:** someone can't finish, loses work or money, is shut out, or does something they did not mean to.
   - **Hurts:** they get there, but slower, unsure, or against a habit they have from every other app.
   - **Polish:** nobody is stopped. It looks or reads less cared for than the rest.
2. **Ask how many meet it, and how often.** On the way of a main task every day, or once in a corner?
3. **Ask how sure you are.** Tried and measured count more than read in code. A guess never blocks: go and try it, or say what would settle it.
4. **Order by 1, then 2, then 3.** Use the size of the repair only to choose between equals. A cheap repair of something harmless does not go first.
5. **Join what has one cause.** Twelve small buttons from one component are one finding with twelve places.
6. **Write the reason for the weight in one sentence.** If you can't, the weight is wrong.
7. **Read the list from the top as the owner.** If only three things were repaired, would these be the right three?

## Worked example

An app of a lending library for tools.

| Finding | First weight | After asking | Why |
|---|---|---|---|
| The swipe back does nothing on every page | polish, "a detail" | hurts, first in its group | Every visit, on every page. The Back button still works, so nobody is stuck |
| "Return" books the return at once, next to "Extend" | hurts | blocks | One slip ends a loan. There is no undo |
| The empty list says only "No data" | blocks | hurts | New members see it once and find the plus sign |
| Three shades of green | hurts | polish | Nobody confuses anything |

The repair for the greens takes five minutes. It still comes last.

## Check

Cover the weights and let a second person set them. Where you differ, one of you knows something the other does not. Find out what.

**Source:** ordering by effect, frequency and lasting trouble is common practice in usability reviews. The three groups and the rule about guesses are ours. See [sources](sources.md).
