# Read the largest words alone

**Use it when** some words are much larger than others: a poster, a banner, a sign, the top of a page.
**Not when** all the text has one size. And not when the second meaning is wanted, as in a joke. Then make sure that the joke arrives.

## Why it goes wrong

The person who made it always reads the whole sentence. From across the street, only the large words exist. "Free" stands there, and "parking for members" is a grey line.

## Method

1. **Write down only the largest words,** in the order the eye meets them. Leave out everything else.
2. **Ask three things.** Is it true? Is it what you want to say? Could it hurt or make someone laugh?
3. **Do the same with the second size** added.
4. **Read each line by itself,** as it is broken. Look for words that appear by accident, for "not" at the end of a line, and for names torn apart.
5. **Read down the first letters and the first words** of the lines.
6. **Look at the neighbours:** what does the large word say together with the picture beside it?
7. **Repair in this order:**
   - break the line elsewhere
   - give the whole sentence one size
   - make the condition as large as the promise
   - write another sentence
8. **Do it again for each format.** The banner breaks in another place.

![No free entry after 10 pm, once with two sizes and once with one](../assets/figures/largest-words-alone.svg)

## Worked example

"Make a poster: No free entry after 10 pm. Make it bold."

- **Draft:** a small "No", then "free entry" as wide as the sheet, and a small "after 10 pm".
- **Read alone:** "free entry". That is the opposite of the message, and the staff at the door will have the argument.
- **Repair:** the sentence stays word for word. All of it gets one size, in four lines: "No free / entry / after / 10 pm". The largest words are now the whole rule. Each letter is smaller, and that is the price.
- **Still open:** "No free" is a line of its own. It is harmless here. "No free entry" on one line would be better, on a wider sheet.
- **A question, not a change:** "Free until 10 pm" would be friendlier. But nobody said that entry is free before ten. Ask.

## Check

- Try `No <strong>free entry</strong> after 10 pm` in the body of `poster.html`, with the bold words at 80 px. Run `prodesign look poster.html --size 1080x1920`. It ranks "free entry" first, then "after 10 pm", then "No". The loose words on each side count separately.
- `look` ranks up to four things by size and contrast, including words in SVG `<text>`. For letters drawn as shapes or baked into a picture, use the thumbnail in `prodesign proof <file> --as poster`.
- Read the large words aloud to someone who has not seen it. What do they expect?

**Source:** Johnston, 1906, on inscriptions: a word made larger can turn the meaning, and accidental words are avoided by moving the lines. Craft. The example is ours. See [sources](sources.md).
