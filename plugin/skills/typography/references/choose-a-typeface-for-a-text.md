# Choose a typeface for a text

**Use it when** a text, a product or a series needs its typeface.
**Not when** the project or brand already has one. Look at `prodesign decisions` and `prodesign parts "<name>"` first.

## Why it goes wrong

People choose by the look of the name in a list, or take what they took last time. Then the letters turn out to miss an accent, a weight or the licence.

## Method

1. **Write the job in one line:** who reads, where, how far away, how long, which languages.
2. **Make a test line from the real text.** Add every sign you need: accents, currency, digits, quotes, fractions, arrows.
3. **Throw out by facts first:**
   - **Signs.** Is one missing? Out. A browser fills the hole with another font and says nothing.
   - **Letters that get mixed up:** `I l 1`, `O 0`, `rn m`, `5 S`, `8 B`. It matters most in codes, names, medicine and addresses.
   - **Size.** Some faces are drawn for headlines, with thin lines and tight gaps. Set the smallest size you need and look.
   - **Weights.** Are the ones you need really drawn? Otherwise the browser makes a false bold or slant.
   - **Licence.** For web, app, print or logo, and for changing it. Read it. If you cannot find it, say so.
   - **Weight of the file,** if people load it on a phone.
4. **Take three that are left.** Set the same real paragraph in each, with small letters of **equal height**, not equal size.
5. **Look with the job in mind.** Print it, or hold the phone at arm's length. Write one reason per candidate.
6. Let the user decide between two. Save it with `prodesign decide`.

## Worked example

A swimming club prints lane plans and shows them on phones. Read wet, from two metres. Names such as Łukasz and Nguyễn, times such as 1:01.10.

- Test line: `Łukasz Nguyễn  Lane 1  Il1 O0  1:01.10  11:11.11`.
- Candidate A has no ễ. Out.
- Candidate B: `I` and `l` are nearly one shape. In one common sans we laid them over each other, and only 8% of the ink differed. For names and lane codes that is a risk.
- Candidate C keeps them apart and has digits of equal width. Its bold is drawn.
- At equal letter height, C needs 17px where B needs 16px. Fine.

C stays, for reasons the club can repeat: it has all names, and the times can be read.

## Check

- `prodesign type <page>` prints the font really used. Two families in one name means that signs are missing.
- Read the test line aloud from the distance of the job.
- Could you defend the choice without the words "modern", "clean" or "friendly"?

**Source:** our own way of working. The advice to test joined, similar and dense forms is craft (Johnston, *Design With FontForge*). The 8% is our own measurement. What older people read best is not settled: one study of 36 people pointed several ways. See [sources](sources.md).
