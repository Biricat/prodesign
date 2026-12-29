# Search beyond the suggestions

**Use it when** a search box offers likely destinations while typing and a wider search on submission.

**Not when** typing directly filters the only list. Show how many matches remain and keep the list in place.

## Why it goes wrong

An empty list of suggested titles can make someone leave before the search looks inside the articles. A failure to load suggestions can have the same effect.

## Method

1. Name what each search covers. Write a test phrase from the body of an article that appears in no title.
2. Give the field a label and keep a visible way to search all relevant content. Let Enter submit the typed query when no suggestion is active. Selecting a suggested article is a separate choice.
3. If there are no suggestions, leave the full search available. If the title service fails, keep the query and allow the full search where possible.
4. Put useful hits first. Show the title, enough nearby text to recognise the answer and a link to it. When results change in place, announce the query and result count, including success. See `accessibility` for status messages.
5. Try a slow reply. Accept results only for the latest request. Keep the query editable when a completed search really finds nothing.

## Worked example

A sewing club has three help pages.

| Title | Body |
|---|---|
| Repair a seam | Use a short stitch. |
| Pack a machine | Remove the spool before transport. |
| Wind a bobbin | Place the spool on the pin. |

Type "spool". There are zero matching titles. Keep "Search all help for spool" available. Submitting should return two pages, with each matching sentence visible. The message "2 results for spool" belongs with the results. Try "bobbin" to see a title match and "zipper" to see a genuine empty result.

## Check

Submit "spool", then "zipper". Deliver the first reply last. The visible field and results should both still describe zipper.

**Source:** Sneha Patel reports confusion during Wikipedia search interviews. W3C describes status messages. Our sample and request checks are craft. See [sources](sources.md).
