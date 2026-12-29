# Show a state without relying on colour

**Use it when** colour says something: free or taken, right or wrong, chosen, new, warm or cold.
**Not when** a word beside it already says the same. Then the colour only helps, and that is fine.

## One question decides

**Must people know *which* colour it is?**

- **Yes**, "green means free": add a word, a sign or a pattern, however strong the contrast is.
- **No**, they only have to see that two things differ: 3 to 1 between the two colours is enough.

## Method

1. List the states you really have. Also "nothing chosen yet" and "unknown".
2. Give each a **word** first. If the page made only of words works, the states are clear.
3. Add a sign with a different **shape**, not the same dot in other colours.
4. Add colour last. Similar states get similar weight, the one that needs action gets more.
5. **Hover and selected:** put the part on every ground it stands on. The change must show on each. The NHS took the hover colour off its table rows because it only showed on white.
6. Say the state to screen readers too, not only as a picture.

## Worked example

A week plan for a tennis court, "free green, booked red".

- **First draft:** 70 cells in green `#3F8F2C` or red `#E0322A`. The two have 1.1 to 1, so only the hue tells them apart. In grey the two are close, and neither tells you which hour is free. Some people see them much like that on a screen too, and the plan does not know who is looking.
- **Better:** free cells are white with the word "Free" and a green edge. Booked cells are filled in a quiet grey-red with a diagonal pattern and the word "Booked".
- Free is what people look for, so free is the one you can press and the one that stands out.

Hover: a row turning `#F0F4F5` shows on white. In a section that is itself `#F0F4F5` nothing happens. Use a colour that differs from both, or a line at the edge.

## Check

- Print it in grey, or use `prodesign proof`. Can you still tell each state?
- Read the page aloud without naming a colour.
- Go over every hover and selected state on each ground.

**Source:** WCAG, use of colour. NHS Design System, seen in use, no numbers. The contrast is calculated. See [sources](sources.md).
