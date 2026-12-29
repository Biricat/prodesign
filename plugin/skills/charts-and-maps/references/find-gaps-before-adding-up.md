# Find gaps before adding up

**Use it when** a total covers several places or periods, or a blank becomes a dip in a graph.

**Not when** the data owner has defined an empty cell as a measured zero. Apply that rule to those cells only. A whole missing file still needs investigation.

## Method

1. Find the expected list of reporting units and dates. Take opening dates, closures and the reporting deadline into account. Establish what makes a record unique.
2. Match the actual rows against that list before summing. Flag both missing and repeated entries. A duplicate can make the row count look right.
3. Read the source codes for zero, unknown, withheld and outside scope. In code, check for blank strings and missing values before converting to numbers. Reject invalid entries separately. A test such as `if (value)` loses numeric zero.
4. Keep amounts with an unknown category under a named unknown group. Respect any restrictions on withheld figures, including totals that could reveal them by subtraction.
5. State coverage beside a partial sum. For change over time, compare the same reporting units or hold the comparison until the returns arrive.

## Worked example

A repair service counts callouts by van. All four vans worked both weeks.

| Van | Week 1 | Week 2 |
|---|---|---|
| Oak | 7 | 9 |
| Reed | 1 | 0 |
| Hill | 10 | No return |
| Gate | 4 | 6 |

The first week totals 22. The second has 15 recorded callouts from three of four vans. Drawing a fall of seven across the fleet would assume Hill had none. Across the three reporting both weeks, callouts rose from 12 to 15.

## Check

Change Reed's zero to a blank in a test copy. The recorded sum stays 15. Coverage must change to two of four. Restore the zero and confirm the count returns to three.

**Source:** Mitchell and Deckard, PDF pages 306 and 354, teaching examples. Kraak and colleagues, page 33, on missing values. The van test is ours. See [sources](sources.md).
