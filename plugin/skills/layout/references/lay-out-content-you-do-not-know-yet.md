# Lay out content you do not know yet

**Use it when** other people or a database will fill it: cards, news, names, products, labels.
**Not when** all content is fixed and in front of you.

## Why it goes wrong

The example has three cards, each with a beautiful picture and a title of four words. After a month a third of the entries has no picture, one title runs over five lines, and the empty grey boxes look like a fault.

## Method

1. Ask for ten real entries. If there are none, make some up, and tell the person.
2. Find the **extremes**: widest, narrowest, longest, empty, none, one, very many. The widest is not the one with the most letters. "Willi Illi" is narrower than "Wanda Mumm", with the same number of letters. Measure it in the real type.
3. **Which parts may be missing?** Design the entry without them first. A picture is an extra, not a hole to fill.
4. In the code, make a part only if there is content for it. No empty frame, no stand-in picture.
5. Let titles wrap. If they must be limited, then to lines, not letters, and the whole title is one press away.
6. Decide what happens with one entry, and with 200.
7. Look at a **mixed** list, not at three equal ones.

## Worked example

The news of a sports club: picture, date, title. Volunteers fill in a list.

- **Without a picture:** the date small, the title large, a line above. That is a complete entry.
- **With one:** the same entry, and the picture above it, always 3 to 2, cut to fill.
- **In the code:** `if (item.picture) card.prepend(image(item))`. The frame belongs to the picture and comes with it, not before.
- **If the file is missing:** `img.onerror = () => frame.remove()`.
- **A row** may have entries of different height. They begin at the same line. They are not pulled to the same height, because that would only put the hole at the end.
- **No news yet:** "The first news comes here", not an empty page.

In our own test an agent always made the frame first. Entries without a picture showed an empty green box, twice in a row.

## Check

- `prodesign stress <page>` makes entries longer and changes their number.
- Take away all pictures. Does it still look finished?
- Set one title to 100 letters without a space.

**Source:** 18F UX Guide and a textbook on print, craft. The example comes from our own trials. See [sources](sources.md).
