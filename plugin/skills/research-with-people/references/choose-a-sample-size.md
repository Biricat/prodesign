# How many people do I need?

**Use it when** planning a study, judging the precision of survey results or budgeting for an A/B test.

**Not when** reporting a complete count for a fixed group. Report that count directly.

## Method

1. **Find problems.** Start with 4 to 8 people for a focused round of interviews or usability tests. Include people who need support. Fix what breaks and test again with fresh participants. Plan another round for a different audience or task. Five people cannot guarantee any particular share of problems found.
2. **Estimate a share.** Check who could answer. For a simple random sample from a large population, count one independent yes or no per person. Show a range around the estimate. More replies cannot repair missing groups or self-selection.
3. **Compare two rates.** Set the current rate, smallest change worth detecting, acceptable false alarm rate and desired chance of detecting that change. Plan one main outcome and a fixed end before assigning people.

## Worked example

Half the people sampled say they received a reminder. These approximate 95% Wilson confidence intervals show sampling uncertainty.

| Yes | Estimated share | Interval |
|---|---|---|
| 4 of 8 | 50% | 21.5% to 78.5% |
| 15 of 30 | 50% | 33.2% to 66.8% |
| 100 of 200 | 50% | 43.1% to 56.9% |

**Wilson interval.** For n independent random replies, divide the yes count by n to get p. Use z = 1.96 for 95%. Subtract for the lower end and add for the upper end. Avoid these ranges for a volunteer poll.

`(p + z²/(2n) ± z × √(p(1−p)/n + z²/(4n²))) / (1 + z²/n)`

To plan for roughly 5 percentage points either side at 95%, allow `1.96² × 0.5 × 0.5 / 0.05²` = 384.16, rounded up to **385 random replies**.

**Live A/B test.** Plan for **about 1,100 people per version** to detect a rise in sign-ups from 20% to 25%.

**At 200 visitors a month**, that could take about 11 months even if every visitor is new and eligible. A small shop can [watch 4 to 8 shoppers try the form](run-a-usability-session.md), fix the step where they get stuck and try again with fresh shoppers. This can uncover obstacles. It cannot establish a five-point increase.

**How we calculated it.** Split independent visitors equally at random. Count one outcome each. Allow a 5% false alarm rate in a two-sided test and aim for 80% power. Use a normal approximation with rates a = 0.20, b = 0.25 and midpoint m = 0.225.

`People per version ≈ ((1.96 × √(2m(1−m)) + 0.8416 × √(a(1−a) + b(1−b))) / (b−a))²`

This gives 1,093.75. Round up to **1,094 per version**, 2,188 total with complete outcomes. Smaller changes require more people.

## Check

Are outcomes paired, grouped by household or checked repeatedly for a winner? Those designs need a different calculation.

**Source:** GOV.UK planning guidance for rounds. Our calculations use standard statistical approximations. See [glossary](glossary.md) and [sources](sources.md).
