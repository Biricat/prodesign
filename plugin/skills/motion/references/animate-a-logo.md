# Animate a logo for a short intro

**Use it when** a club or shop wants a moving mark, a video intro or a short product clip for social media.
**Not when** the artwork still needs approval. Settle the mark and its small version with `logos-and-identity` first.

## Method

1. Obtain the approved artwork, its clear space and the destination size, duration and background. Check whether the owner permits cropping, separating parts or changing their order. Keep a complete still available.
2. Work backwards from the finished mark. Identify one useful movement in its construction. A folding screen might open along an existing hinge. A long wordmark could appear through a moving window. For a mark that must remain whole, move the surrounding material.
3. Sketch the opening, the instant the name becomes clear and the final hold. Keep enough time to [read the actual name](time-a-title.md). Check the composition at its smallest use.
4. Prepare an editable source, the requested export and the still. Confirm the frame rate and background with the person using the file. Inspect the decoded export at delivery size.

## Plan a product clip for social media

Start with the product in use. Choose one thing to prove. For a folding basket, open on a full basket beside a narrow cupboard. Empty it, fold it flat and slide it into the gap in one continuous shot. End on the stored basket with its name and folded width. Use the verified measurement. Watch the final crop on a phone with sound off. Can a viewer say what fits where and [read the last line](time-a-title.md)?

## Worked example

A rowing club approves a left-to-right reveal of its wordmark for a 5 second intro. At 25 frames per second there are 125 frames. Open the window over 30 frames, then hold the full mark for 95 frames, or 3.8 seconds.

For the web version, place `class="club-intro"` on the existing logo image. Leave the rest of the page usable throughout.

```css
@media (prefers-reduced-motion: no-preference) {
  @keyframes uncover {
    from { clip-path: inset(0 100% 0 0); }
    24%, to { clip-path: inset(0); }
  }
  .club-intro { animation: uncover 5s ease-out; }
}
```

At 24% of 5 seconds the reveal ends. The image keeps its proportions. Without animation the whole name appears immediately.

## Check

Compare the last frame with the approved still at the same size. Check any thin strokes, cropping and spacing. Watch once on mute. If it will repeat, [check the join](check-a-loop.md) before playback. Deliver a still for places where motion is disabled.

**Source:** our workflow and timing. MDN on CSS keyframes. See [sources](sources.md).
