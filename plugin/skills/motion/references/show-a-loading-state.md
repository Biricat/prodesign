# Show a loading state or skeleton

**Use it when** a page needs a loader, a placeholder for missing results or a way to show progress.
**Not when** the user is sending an order. [Guard against a second submission](answer-a-press.md).

## Method

1. Identify what is waiting. Keep working controls and previous results available if they still make sense. Mark old values clearly when showing them during a refresh.
2. If the total is known, use a native progress indicator such as `<progress aria-label="Uploaded files" value="3" max="8"></progress>`. Also show “3 of 8 files uploaded”. For an unknown total, name the work in progress.
3. A skeleton reserves space using empty shapes. Match the final layout. Keep placeholders still, free of controls and hidden from assistive technology with `aria-hidden="true"`. Remove them on success or failure. For a single line, often a reserved height and a status message suffice.
4. Plan a real empty result, a failure and a retry. Keep the message outside the region marked busy so it can be announced while work continues.

## Worked example

An indoor market shows how many stalls remain. Place this script after the markup. The project's `readStock()` returns a count or rejects on failure.

```html
<button id="check" type="button">Check availability</button>
<p id="notice" role="status" style="min-height: 2em"></p>
<script>
const check = document.querySelector('#check');
const notice = document.querySelector('#notice');
check.onclick = async () => {
  if (check.getAttribute('aria-busy') === 'true') return;
  check.setAttribute('aria-busy', 'true');
  notice.textContent = 'Checking availability…';
  try {
    const count = await readStock();
    notice.textContent = count ? 'Stalls left: ' + count : 'Sold out';
  } catch {
    notice.textContent = 'Could not check. Try again.';
  } finally {
    check.setAttribute('aria-busy', 'false');
  }
};
</script>
```

## Check

In a test copy, hold the reply for 2 seconds. Press twice and count one lookup. Try 4 stalls, zero stalls and a rejected lookup separately. Check the busy flag clears every time. Retry after failure with a result of 1. No previous error or count should remain.

**Source:** our implementation exercise. Check the announcements in the project's browser and screen reader. See [sources](sources.md).
