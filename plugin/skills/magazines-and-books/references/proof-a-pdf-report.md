# Proof a PDF report

**Use it when** a report must work on screen, a PDF is the final deliverable or text jumps between columns.

**Not when** checking ink, folds or files for the press. See `packaging-and-print` for those checks.

## Method

1. Record the title, edition, language and intended use. Give a reader who needs the conclusion a route from the summary to the supporting evidence, its date and limits. Check the summary against the final tables.
2. In the source, use real headings and lists, meaningful links, table headers and descriptions for important figures. Export with structure tags. Open the delivered PDF and inspect what survived, including title and language.
3. Look through all pages at reduced size for blanks, cut edges and unexpected changes. At reading size examine small notes, columns, units, page turns and image detail. Search for a name and select a line of text.
4. Follow the tag order. Try a single column reflow view where available to find interruptions. Check with a screen reader when available. Reflow can expose faults, but it cannot establish accessibility on its own. Use `accessibility` for further checks.
5. Test contents links, bookmarks and returns from notes. Repair the source where possible. Export again and compare the changed pages and their neighbours. Record any repairs made only to the PDF so they survive the next edition.

## Worked example

A library report says *Three branches opened late*. Page 12 names Central, Hill Road and Park. It has two columns and a box headed *How we counted*.

The intended sequence is heading, first column, second column, then the box. The sentence *At two of the branches, staff met readers outside* breaks after *two of the* when the box interrupts it in reflow. Move the box after the second column in the document structure. Keep its visible position. Recheck the sentence, the summary link and the count of three in the final table.

## Check

Open the file on the narrowest intended screen. If the reader must pan along every line, try a narrower page with one column at the same type size. Check the longest table again. Consider a companion HTML edition. State which viewers and reading tools were actually tried.

**Source:** *Understanding Document Accessibility* on PDF limits, tags and reflow. Practical guidance. Report review and example are ours. See [sources](sources.md).
