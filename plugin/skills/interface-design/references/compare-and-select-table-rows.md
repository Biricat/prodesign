# Compare and select table rows

**Use it when** people compare the same facts across many records or act on a set of rows.

**Not when** each item tells a different story and people read one at a time. Try a list with details.

## Method

1. Caption the table. Use one row per item and a header for each field. Align comparable numbers by their ends. Put units in the header.
2. Distinguish zero, missing and inapplicable. Say what a total includes. Leave enough identifying detail visible to tell similar rows apart.
3. Put a button inside each sortable column header. Indicate the current direction visually and set `aria-sort` on the sorted header. Sort by actual number or date before splitting into pages. Settle ties and missing values consistently.
4. Give each row a labelled checkbox if multiple items can be chosen. Keep selection by identifier across sorting. Spell out whether a control selects this page or every match.
5. Before a bulk action, show the count and scope, including selected records now out of view. Offer a way to inspect and clear the selection. Report partial failures by record.
6. For a narrow screen, move occasional details behind a link. Keep comparison columns together. If they still overflow, let the table scroll sideways within its own labelled area. Keep row names visible where they fit. Stack fields with repeated labels when reading one record at a time.

## Worked example

Four supply bins need checking.

| Bin | Bolts counted |
|---|---:|
| A7 | 10 |
| B4 | 2 |
| C1 | 0 |
| D9 | Awaiting count |

Three counted bins total 12. Choose A7 and D9. Sort smallest first, leaving missing counts last. The order becomes C1, B4, A7, D9. With two rows per page, both selections now sit on page 2. The first page should still show "2 selected on other pages". Check the print preview for A7 and D9. Selecting by position would silently replace A7 with C1.

## Check

At the narrowest width, check the column and bin for each amount. Try scrolling by keyboard. Sort twice and compare the actual labels with the chosen identifiers.

**Source:** NHS on stacked and scrolling tables, W3C on sortable headings. Bulk selection and missing values last are our craft. See [sources](sources.md).
