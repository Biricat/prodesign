# Carry a table over a page

**Use it when** a table in an annual report, directory or price list runs to a second page.

**Not when** the problem is choosing how to show a trend or compare values visually. See `charts-and-maps`.

## Method

1. Identify what a reader needs to interpret a single row. Include the period, units, group and column labels. Keep the distinction between zero, missing and withheld values wherever it occurs.
2. Use a real table with marked header cells. Set its heading rows to repeat on every page. For an HTML source, put column headers in a `thead` and inspect the exported result. Some workflows need separate tables with the same headers.
3. Keep a normal row together. Keep each group name with its first row. If one record is taller than the page, divide it at a meaningful field and repeat the identifier with a continuation label.
4. Preserve column widths across the break. If a wide table needs splitting into two sets of columns, repeat the row names and keys. Keep like units aligned.
5. Compare row identifiers and totals with the source. Check the first row after every break, including any that moved when the header began repeating.

## Worked example

A hall hire report has 35 bookings. Each page allows 24 lines including its table heading. The heading takes two lines, including *Room*, *Booked hours* and *Fee (£)*. All rows need one line except booking 22, which has a two-line room name.

Page one fits bookings 1 to 21 with one line spare. Move booking 22 intact. Bookings 22 to 35 take 15 lines plus two for the repeated header. There is space for a final total labelled *All 35 bookings*. Without that label it could read as the total for page two.

## Check

Isolate page two. Can someone name the currency and interpret the first row? Check the PDF's table structure with `accessibility` as well as its visible headings.

**Source:** *Understanding Document Accessibility*, Word technique 6.1. Practical guidance. The line budget and reconciliation checks are ours. See [sources](sources.md).
