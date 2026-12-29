# Compose the same piece for another format

**Use it when** a post, poster or advert exists and is also needed as a story, a banner, a square or on other paper.
**Not when** the new frame has the same proportions, such as A3 and A4, or 1080 and 540 square. Then scale it and check only the smallest text. Also not for a logo, a product photo or a photo that proves something: those keep their proportions.

## If the piece did not arrive

Say so in the first line and ask for it. Then show one empty sketch for each new format, with the names of the parts. Do not invent the offer.

## Method

1. **Reduce it to its main shapes,** five at most. The two or three that people recognise it by stay.
2. **Ask how each format is met.** A story fills a phone for seconds, and its top and bottom are covered by buttons. A banner is a strip beside other things.
3. **Choose the facts again.** The smaller the moment, the fewer. What and when stay everywhere.
4. **Work out the text size:** size in the file = size you want to see × width of the file ÷ width it is shown at. A phone is about 390 wide.

   | To see 16 px on a phone | In a file 1080 wide | In a file 1200 wide |
   |---|---|---|
   | needs | 44 px | 49 px |

5. **Place the main shapes anew.** Move closer, turn them, let another edge cut them, make them longer. Never stretch lettering or a photo.
6. **Break the headline anew.** Three short lines in a tall frame, one long line in a strip.
7. **Look at the empty shapes.** They should look intended, not left over.
8. **Then the detail.** One file for each format, at its exact size.

![One umbrella sale as a poster, a story and a banner](../assets/figures/one-sale-three-formats.svg)

## Worked example

A ferry company sells umbrellas that nobody collected. **What stays:** the red umbrella, the rain beside it, the words in the dry.

| | A3 poster | Story, 1080 by 1920 | Banner, 1200 by 300 |
|---|---|---|---|
| Umbrella | cut by the right edge | closer, cut by the left edge | lies on its side |
| Its stick | right of the words | left of them, the hook ends below | runs between headline and facts |
| Facts | all, with small print | what, when, where | what, when, the hall |
| Headline on a phone | | 250 px, seen as 90 | 118 px, seen as 38 |
| Smallest text on a phone | | 62 px, seen as 22 | 42 px, seen as 14 |

In the story no word stands in the top 250 or the bottom 340 px. That is our starting value. Look up what the platform covers.

## Check

- `prodesign proof <new> --as poster --beside <first>`. The one after `--beside` must be an SVG or a picture. If it is a page in HTML, save it as a picture first, at its own size. Is it one family, and is each one made for its frame?
- If you can lay the old one over the new one and only size or crop differs, start again at step 5.
- Look at the banner on a real phone.

**Source:** the exercise of one subject in several frames is Dow's, 1914, made for landscapes. Craft. For adverts it is our step. See [sources](sources.md).
