# Let rows grow with large text

**Use it when** increasing text size on a phone cuts off a label, hides a button, overlaps the next row or leaves some words tiny.

**Not when** the issue is page zoom in a browser. See `accessibility`. For choosing and setting type see `typography`.

## Method

1. Keep the same wording, data and window. Increase system text size in steps. Find the first label that stops growing, wraps badly or vanishes. Trace its container up to the first height, width or line limit that traps it.
2. Let essential labels wrap. Replace a fixed row height with a minimum that keeps the tap area. Include the full message and padding when measuring the row.
3. If the label and action need more width than the row offers, put the action below the label. Keep each action beside its own content in reading order. Try the project's layout tools.

| Framework | Repair |
|---|---|
| SwiftUI | Use Dynamic Type text styles. Give text room to grow vertically. Switch from HStack to VStack when the row runs out of space. |
| Compose | Size type in sp. Use heightIn with a minimum, remove restrictive maxLines and try a Column for crowded rows. |
| Flutter | Keep system text scaling. Replace a fixed height with a minimum constraint. Let Flexible text wrap in a Row or use a Column. |
| React Native | Keep allowFontScaling enabled. Remove restrictive numberOfLines, use minHeight and let text shrink in width to wrap. Stack with a column when needed. |

## Worked example

A collection reminder has 288 dp inside its margins. At large text “Return library books” needs 224 dp on one line. “Renew” needs 96 dp. With a 12 dp gap they need 332 dp, 44 too many.

Try stacking. With a 36 dp text line, an 8 dp gap, a 48 dp button and 12 dp padding above and below, the row needs 116 dp. Let it grow further in translation.

## Check

Try intermediate sizes and the largest setting. Read every label. Scroll to the last action and tap it. Check the next row also moved down.

**Source:** Android Developers for scalable text. WCAG 1.4.4 for web resizing. Framework repairs and sample dimensions are ours. See [sources](sources.md).
