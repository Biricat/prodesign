# Choose and close a sheet

**Use it when** a short task belongs to the screen underneath, or swiping a panel away loses work.

**Not when** the new task needs its own navigation history or a link people can revisit. Try a separate destination.

## Method

1. Decide whether the person needs the background. A map and place details may work together. A decision that must finish first suits a modal sheet, which blocks the screen underneath.
2. Try real content at the smallest opening height. Include the title, dismissal control and any fixed action. If the decision depends on material below the fold, open taller or use the full screen.
3. Write one rule for every exit. Cover Cancel, Apply, system Back, swipe down and tapping outside where supported. Keep changes in a draft until Apply if the interface promises that choice. Protect costly edits before allowing dismissal.
4. For a modal, start focus inside and keep it there until close. Return to the opener, or a useful neighbour if it vanished. Make dismissal available by tap.
5. Follow the installed sheet component's scroll and drag behaviour. Check how the list scrolls, expands and closes. If resizing reveals required actions, provide a tap route too.

## Worked example

In an iPhone app a parcel search offers “Choose locker”. Four choices each need 56 points. A header needs 60 and a footer 64. That is 348 points before allowing space for system bars. At a usable height of 300 the last 48 points cannot fit. Open at a taller stop or let the list scroll between the bars.

“Market” is selected. Tap “Bridge”, then swipe down. The results still show Market. Reopen, choose Bridge and tap Apply. The results and opener now say Bridge.

## Check

Repeat each exit with an unchanged and a changed choice. Enlarge text and reach the last choice. While the modal is open, check that taps and screen reader focus cannot operate the background.

**Source:** Android Developers on adapting panels and translating iOS designs. The sizing exercise and dismissal rules are our craft. See [sources](sources.md).
