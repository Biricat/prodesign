# Move from one page to the next

**Use it when** someone opens a product, advances a form or returns to a list.
**Not when** the content stays on the same page and only a disclosure opens. [Reveal the panel](a-first-move-in-five-toolkits.md).

## Method

1. Begin with the platform's navigation. Use real links for web destinations. In an app, keep the built-in transition and Back gesture unless the brief calls for a different relationship.
2. Name what connects the views. Keep an item name or image recognisable when opening its details. For unrelated sections, try an immediate change. A sideways slide can suggest an order the sections do not have.
3. Keep the old view useful while fetching data. If a route opens before its contents arrive, [show what is loading](show-a-loading-state.md). Never delay navigation to finish an exit.
4. Plan the return trip. Preserve the filter, selected item and scroll position. If the app replaces content in place, update its history and page title. Give focus a useful destination, such as the new heading on arrival and the original link on return.
5. Test a direct link, Back, Forward and an interrupted gesture. Cancelling Back should leave the original screen intact.

## Worked example

A gallery visitor scrolls past 18 prints, opens print 19, then returns to compare print 20. Start with `<a href="/prints/19">River bend</a>`. On the detail page keep “River bend” as the heading.

Try a brief crossfade between pages on the same origin. Include this CSS in both documents. Browsers that skip the effect still follow the link.

```css
@media (prefers-reduced-motion: no-preference) {
  @view-transition { navigation: auto; }
  ::view-transition-old(root),
  ::view-transition-new(root) {
    animation-duration: 180ms;
    animation-timing-function: ease-in-out;
  }
}
```

This opts both pages into transitions. Use it only where the other participating destinations also fit. Compare against ordinary navigation with the same images cached.

## Check

Return from print 19. Can the visitor reach print 20 without scrolling from the top? Repeat with reduced motion and again while the image loads slowly. Remove the effect if it hides the heading or makes the return harder.

**Source:** our navigation and CSS example. Check support and history behaviour in the target browsers. See [sources](sources.md).
