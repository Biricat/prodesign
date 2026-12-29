# Calm a busy poster

**Use it when** you hear "too much", "restless", "I do not know where to look".
**Not when** the crowd is the subject, such as confetti or a hidden-picture game. And not when the trouble is too much text. Then [rank the facts](rank-what-when-where-and-how.md) first.

## The choice

Strong light and dark, and many small shapes: you can have one of the two.

- **Few and strong.** Three to five large, simple shapes with a clear difference in lightness.
- **Many and quiet.** As many small shapes as you like, but close to the ground in lightness.

![Sixteen bright lanterns, one large one, and sixteen that nearly match the ground](../assets/figures/many-shapes-or-few.svg)

## Method

1. **Squint,** or use `prodesign proof <file> --as poster`. Count the separate blobs. That is what people see from far.
2. **Decide which way** fits the message. Does one thing lead? Few and strong. Is it about mood or plenty, and the words lead? Many and quiet.
3. **Few and strong:** pick one shape and make it so large that the edge cuts it. Join others until they are one mass: a row of people becomes one dark band with heads. Take the rest away.
4. **Many and quiet:** move all of them towards the ground in lightness. Keep the hue if you like. Leave one stronger, if it has a reason.
5. **Look at the narrow gaps.** Two shapes that nearly touch, or a shape close to the edge, pull the eye. Open the gap clearly, or let them overlap.
6. **Then the extras.** Frames, lines, badges, second typefaces. Take each one off. If nobody would miss it, it stays off.
7. Do not make the headline louder to win against the noise. Remove the noise.

## Worked example

A lantern walk, white text on night blue `#1B2A41`.

| | Lanterns | Contrast to the ground |
|---|---|---|
| Draft | 16 small ones in orange, yellow and white | 5.9, 10 and 14.4 to 1 |
| Few and strong | one yellow one, cut by the edge | 10 to 1 |
| Many and quiet | the same 16 in three blues | 1.3 to 1.7 to 1 |

The words are the same size in the same place in all three. In the draft the white lanterns are as strong as the headline, which is also 14.4 to 1. In the second, the lantern leads and the words follow. In the third, the words lead and the lanterns are the evening around them.

The pale lanterns must not carry a message. If there were a price on one, it would be lost.

## Check

- Squinted, can you count the shapes on one hand, or is there one even texture?
- What do you see first, second, third? Write it down before you compare it with what you wanted.
- Put the draft and the new one beside each other at the same size: `prodesign proof <file> --as poster --beside <draft>`. The draft must be an SVG or a picture, not a page in HTML.

**Source:** Speed, 1913, for few masses, and an older book on ornament for size against contrast. Gaps: a teaching text. All craft. The contrasts are calculated. See [sources](sources.md).
