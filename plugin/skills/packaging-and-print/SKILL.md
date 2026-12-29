---
name: packaging-and-print
description: Design packaging and prepare artwork for a printer. Use for business cards, numbered gift vouchers, flyers, menus, jam labels, boxes, stickers, dielines, bleed, paper, folds, book spines, CMYK, ink limits, spot colours, blurry photos, a printable HTML page or a print-ready PDF.
---

# Packaging and print

Work backwards from the object in someone's hands. Check what they can see after cutting, folding, filling and opening it.

## Tools: run these first

Keep the user's wording, brand and approved decisions. Check any existing brief, job sheet and template. No printer yet? [Start a card, flyer or label](references/start-a-card-flyer-or-label.md) with provisional dimensions and five questions for the shop.

For local inputs use the matching command on a project working copy. Substitute the actual filenames.

| Need | Run | Inspect |
|---|---|---|
| Compare two label designs | `prodesign proof label.svg --beside alternate.svg` | Compare the same words in both views. The preview cannot show the actual paper, curve or finish. |
| Print a browser page | `prodesign print flyer.html` | Open the temporary PDF. Read the page size, image results and unchecked items. Web assets are blocked. |

The first command saves a proof image. The second can store job details by page in `.prodesign/print.json`. Check saved limits against the current order. It cannot check all ink in photos, small white type or every table heading. For an existing PDF, use the printer's preflight settings and inspect the separations.

## Process

1. **Name the piece.** Record its purpose, readers, sides, versions and quantity. For HTML or a PDF made from it, [check the browser export](references/print-a-page-from-html.md) first. For other finished flat artwork, go straight to [file checks](references/hand-over-a-print-file.md).
2. **Establish the limits.** Confirm finished size, print method, colours and [paper and finish](references/choose-paper-and-a-finish.md). Mark assumptions on the review copy.
3. **Make a blank.** For a pack, fit the actual contents. For a folded piece, mark the top and number each panel before unfolding. Keep that model beside the artwork.
4. **Place real copy.** For a [product label](references/design-a-product-label.md), identify the item and variant. Reserve space for approved details and codes. Test the longest version before [repeating stickers on a sheet](references/print-a-sheet-of-stickers.md).
5. **Proof at size.** Compare one change at a time. Put the label on its container or fold the sheet. Check reading, handling and the effect of the surface.
6. **Verify the export.** Open the exact delivery file. List what passed, what needs a press or physical sample and who will confirm it.

## Core rules

- Keep the approved cut path fixed. Move vulnerable words and pictures.
- Measure the printed size after every scale change, including the crop and the narrowest line.
- Browser exports commonly use RGB. Ask whether the printer accepts RGB, who converts it and which profile to use. Trace the conversion before editing colours.
- Use the shop's limits for this job. Every worked example has its own conditions.
- Keep the source editable. Separate review copies from files intended for manufacture.

## Fault to fix

| What you see | Open this first |
|---|---|
| Stickers drift off their cuts down the sheet | [Check pitch and print scale](references/print-a-sheet-of-stickers.md) |
| The reverse shows through | [Compare paper samples](references/choose-paper-and-a-finish.md) |
| A closed box bulges | [Measure the contents with inserts](references/fit-a-carton-to-its-contents.md) |
| A white strip appears after cutting | [Check bleed and trim separately](references/lay-out-a-dieline.md) |
| The variant disappears around the side | [Mount the label](references/test-a-label-on-the-pack.md) |
| The back is upside down or the spine is guessed from paper weight | [Turn and fold a sample](references/fold-a-sample-and-size-the-spine.md) |
| The photo looks soft | [Count pixels kept by the crop](references/check-a-photo-at-print-size.md) |
| Fine rules vanish or white letters fill in | [Inspect the printed strokes and gaps](references/protect-fine-lines-and-white-type.md) |
| Red prints pink | [Check for double conversion](references/trace-a-colour-cast.md) |
| The black uses too much ink or a fluorescent mark goes dull | [Inspect the ink plates](references/choose-inks-and-check-the-plates.md) |
| The title cannot be selected or page two loses headings | [Check the browser export](references/print-a-page-from-html.md) |
| The printer rejected the PDF | [Match the export to the order](references/hand-over-a-print-file.md) |

## Done when

- A draft lists assumed sizes and open questions. For production, the approved copy, versions, sizes, sides and quantities match the confirmed order.
- The relevant physical tests and exported file checks are recorded against one revision.
- Any missing proof or approval is explicit. Only the approved revision goes to production.

## Leave alone

For food, cosmetics and toys, local law may govern ingredients, allergens, net weight, maker details or warnings. Mark space for applicable fields. Get approved wording and placement from the responsible seller. Leave structural engineering, barcode certification and machine settings to specialists. For advertising see `posters-and-advertising`. For type choice see `typography`.

## References

### Making the object

- [Start a business card, flyer or label](references/start-a-card-flyer-or-label.md)
- [Design a product label](references/design-a-product-label.md)
- [Print a sheet of stickers](references/print-a-sheet-of-stickers.md)
- [Choose paper and a finish](references/choose-paper-and-a-finish.md)
- [Fit a carton](references/fit-a-carton-to-its-contents.md)
- [Lay out a dieline](references/lay-out-a-dieline.md)
- [Test a label](references/test-a-label-on-the-pack.md)
- [Fold a sample and size the spine](references/fold-a-sample-and-size-the-spine.md)

### Checking reproduction

- [Check a photograph](references/check-a-photo-at-print-size.md)
- [Protect fine lines and white type](references/protect-fine-lines-and-white-type.md)
- [Trace a colour cast](references/trace-a-colour-cast.md)
- [Choose inks and check plates](references/choose-inks-and-check-the-plates.md)

### Delivering

- [Print from HTML](references/print-a-page-from-html.md)
- [Check numbered vouchers and hand over a print file](references/hand-over-a-print-file.md)
- [Glossary](references/glossary.md)
- [Sources and limits](references/sources.md)
