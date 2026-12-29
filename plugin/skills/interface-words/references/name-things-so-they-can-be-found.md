# Name things so they can be found

**Use it when** you name menu items, tabs, options, pages, files or features.
**Not when** people already have a name for it. Take theirs.

## Method

1. **Collect the words people use:** in mails, in searches, when they call. Not the names of departments.
2. **One thing, one name.** Write the list down with `prodesign shape`: the name, what it means, and which words are not used.
3. **The word that differs comes first.** In a list of offices "Lyon", not "France, Lyon". Screen readers say the same beginning twenty times, and eyes slide down the left edge.
4. **Too many with the same beginning?** Make groups: a heading "France", then the cities.
5. **Do not cut a name to make tabs equally long.** In a small test, most of five students did not find their "self-explanation" score behind a tab that was cut to "Texts Scores".
6. **Numbers:** count on one level only, or let the inner number carry the outer one, 3.1 and 3.2. "Unit 3" that holds "Lesson 5" confuses.
7. **Two neighbours** must not be able to mean the same: "Settings" and "Options".
8. Check the name on the page, in the menu, in the browser tab and in the mail.

![Twelve offices: once each beginning with the country, once in two groups](../assets/figures/what-differs-first.svg)

## Worked example

"Add a dropdown for our 20 offices in France and Germany."

- **Before:** "France, Bordeaux", "France, Lille", "France, Lyon" and so on.
- **After:** two groups, France and Germany, and in each the cities in alphabetical order. In HTML that is `optgroup`.
- A person who types "Ly" now lands on Lyon. Before, typing "F" led nowhere useful.
- With 20 entries a plain list is fine. From about 50 on, a field that searches helps more.

## Check

- Read only the first two words of each entry. Can you tell them apart?
- Ask three people: "Where would you look for …?" Do not say the word that is on the screen.
- Search the project for the words you ruled out.

**Source:** ARIA guide, craft. A study with 5 students and one with 19, small. The number 50 is ours. See [sources](sources.md).
