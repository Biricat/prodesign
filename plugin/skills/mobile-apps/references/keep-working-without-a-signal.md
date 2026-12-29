# Keep working without a signal

**Use it when** someone needs to read or edit records offline, sends keep failing or two devices show different versions.

**Not when** the answer must be live, as with a seat reservation. Save the person's choices if allowed. Explain which step needs a connection before they rely on a booking.

## Method

1. List what must be available before the person leaves coverage. Keep the permitted records and attachments on the device for that account. Show what finished downloading, what is missing and when the data was last checked. Decide what happens on sign-out.
2. Distinguish a draft from a change the person chose to send. Save the change and its place in the outgoing queue together so both survive a restart. Include the record ID, original version, edit and a unique ID for this change. Show “Saved on this phone” only after storage succeeds.
3. Show which items are waiting, sending, confirmed or need attention. When the service responds again, check the account and permissions. If a reply was lost, look up the change or retry with the same ID if the service recognises repeats. Keep uncertain changes for review when neither option exists.
4. Ask the service to accept an edit only against its original version. If that fails, compare the original, local and current values. Keep both edits until resolved. Combine independent changes only where the task permits it. For competing edits to one value, show the difference and let the person decide.

## Worked example

A caretaker downloads shed 7, version 12, with 20 chairs. Offline they recount 18 and choose Save. The app shows one change waiting. Meanwhile another caretaker records 19 in version 13.

On reconnect show “Your count 18” and “Latest count 19”. These are counts of the same chairs. Adding them would invent 37 chairs. After checking, the caretaker confirms 18 against version 13 as a new change with a fresh ID. Only when the service accepts version 14 does the pending count fall to zero.

## Check

Restart with no signal. Try an empty device, full storage, a changed account and a reply lost after acceptance. Check the service applied each confirmed change once.

**Source:** Our craft. Storage, conflict checks and repeat handling depend on the project. See [sources](sources.md).
