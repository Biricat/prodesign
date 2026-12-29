# Prodesign field guide

Search this file for a task or an area when the command is unavailable. Each heading starts with a stable card ID. Use one applicable exercise at a time. Review dates record editorial review of the guidance, separate from any evidence of product outcomes.

## bulk-actions — Show what Select all covers
Area — Tables
Find — bulk, bulk actions, batch actions, multi select, select all, multiple rows, select rows, archive rows, delete selected, delete many, pick several, group actions, mass delete, bulk selection
Reviewed 2026-12-29 · Review by 2027-12-29

Label the checkbox visibly with its scope, such as “Select all 20 on this page”. Offer “Select all 63 matches” separately if supported.

Why — The checked rows look the same either way.
Skip — Every matching row fits on screen.
Check — Filter after selecting. Can you tell how many hidden rows the action affects?
Evidence — Design hypothesis. See research/cards/topics.py, bulk checks 3–4.

## autosave — Catch edits from another tab
Area — Editors
Find — autosave, auto save, save automatically, saves itself, save type, save draft, unsaved changes, draft recovery, automatically saved, save notes, conflicting edits
Reviewed 2026-12-29 · Review by 2027-06-29

Save against the revision the writer actually read. If it changed, keep both texts and show the conflict. A tab with unsaved edits must keep its original revision until the writer resolves the conflict.

Why — The next keystroke could replace another writer’s entire note.
Skip — Only one writer can hold the document open.
Check — Edit the same note in two tabs. Save in one, then the other. Recover both changes.
Evidence — Design hypothesis. See research/cards/topics.py, autosave check 5.

## offline — Keep both edits to the same field
Area — Sync
Find — offline, offline edits, offline sync, no signal, without signal, lost connection, without internet, no internet, reconnect, sync conflict, pending sync, local first
Reviewed 2026-12-29 · Review by 2027-06-29

Send queued edits to the shared service on reconnect. If two devices changed the same field from the same starting value, keep both versions for review.

Why — A timestamp alone can silently discard a correction.
Skip — The list belongs to one device.
Check — Change one quantity offline on two phones. Reconnect in reverse order and check what each phone receives.
Evidence — Design hypothesis. See research/cards/topics.py, offline checks 3 and 5.

## uploads — Name every rejected file
Area — Files
Find — upload, file upload, photo upload, send photos, send files, attach files, file progress, file stuck, resume transfer, drag drop files, multiple attachments
Reviewed 2026-12-29 · Review by 2027-06-29

Keep uploading valid files. List each rejected filename with its own reason. A short summary can expand to show the full list.

Why — “And 12 more” leaves people guessing which files to fix.
Skip — The form accepts only one file.
Check — Mix eight oversized files, two wrong types and one valid file. Find all ten reasons and one success.
Evidence — Design hypothesis. See research/cards/topics.py, upload check 3.

## roles — Protect the last owner
Area — Permissions
Find — roles, role change, change permissions, team permissions, manage members, last owner, remove member, demote admin, admin viewer, owner permissions, access level, transfer ownership
Reviewed 2026-12-29 · Review by 2027-06-29

If a team needs an owner, explain how to transfer ownership before leaving. Enforce the rule when the server commits the change.

Why — Two owners can each see another owner and leave at once.
Skip — An external directory controls membership.
Check — Try both departures together. Verify one owner remains and both sessions show the outcome.
Evidence — Design hypothesis extending research/cards/topics.py, roles check 1.

## notifications — Handle a dismissed permission prompt
Area — Permissions
Find — notification, push notification, browser permission, notification permission, daily reminders, send alerts, enable alerts, reminder permission, push alerts, subscribe alerts
Reviewed 2026-12-29 · Review by 2027-06-29

If the browser reports no decision, say reminders are still off and leave the option to try again. Show instructions for unblocking only after a denial.

Why — Someone who closed the prompt may have nothing to unblock.
Skip — The platform cannot distinguish these outcomes. Report only the current permission.
Check — Dismiss the prompt, then compare with an explicit block.
Evidence — Design hypothesis. See research/cards/topics.py, notify check 5.

## streaming-chat — Hold the reading position
Area — Chat
Find — streaming, streaming chat, stream answer, stream response, AI chat, AI answer, chat reply, word by word, token by token, bit by bit, typing response, chat scroll, chatbot
Reviewed 2026-12-29 · Review by 2027-06-29

Pause automatic scrolling when a reader moves up. Offer a way back to the latest text.

Why — Each arriving line can pull an earlier sentence out of view.
Skip — The reply arrives all at once.
Check — Scroll up, start a draft and interrupt the reply. Check the sentence, draft and partial reply are still there.
Evidence — Design hypothesis. See research/cards/topics.py, stream checks 1–3 and 5.

## search-results — Clear an old empty result immediately
Area — Search
Find — search, live search, search results, search suggestions, typeahead, autocomplete, search box, search typing, stale results, instant search
Reviewed 2026-12-29 · Review by 2027-06-29

Hide “No results” as soon as the query changes. Show it again only after the current search returns zero matches. Offer a way to clear the query.

Why — A previous empty result can appear to answer a new search.
Skip — Filtering finishes synchronously.
Check — Search for nonsense, then a slow match. Open the match and press Back. Confirm the query returns.
Evidence — Design hypothesis. See research/cards/topics.py, search checks 2–4.

## multi-step — Make browser Back return one step
Area — Forms
Find — multi step, step form, application form, form steps, form wizard, check answers, review answers, back button form, change answer
Reviewed 2026-12-29 · Review by 2027-12-29

Give each form step a history entry. Restore the step and permitted answers on browser Back and Forward.

Why — A browser with only one history entry for the form can take someone straight out of it.
Skip — The whole form is visible on one page.
Check — From step three use browser Back, edit step two, then go forward. Verify the edit survives.
Evidence — Design hypothesis. See research/cards/topics.py, steps check 2.

## booking — Lead from a full day to the next opening
Area — Scheduling
Find — booking form, booking page, booking flow, book call, book appointment, time slots, appointment scheduling, calendar booking, time zone, timezone, availability calendar
Reviewed 2026-12-29 · Review by 2027-06-29

Label days and weeks with no free times. Link to the next available date in the chosen zone. If none is known, say how far ahead you checked.

Why — A blank date leaves availability unclear.
Skip — The appointment time is fixed.
Check — Start on a full week, reach the next opening and book it. Find how to change or cancel in the confirmation.
Evidence — Design hypothesis. See research/cards/topics.py, booking checks 4–5.

## cancellation — State whether a refund is due
Area — Subscriptions
Find — cancel subscription, subscription cancellation, unsubscribe, cancel plan, end membership, stop renewal, cancel membership
Reviewed 2026-12-29 · Review by 2027-06-29

Show the access end date and the refund outcome separately. Use the plan’s actual terms. If a review is pending, say so.

Why — Stopping the next charge says nothing about the last payment.
Skip — No payment was taken.
Check — Compare prepaid and refundable plans. Can someone tell what they will get back before cancelling?
Evidence — Design hypothesis. See research/cards/topics.py, cancel check 1.

## payment-status — Tell recipients with the same name apart
Area — Payments
Find — transfer money, send money, payment status, pending payment, double charge, duplicate payment, payment retry, bank transfer
Reviewed 2026-12-29 · Review by 2027-06-29

Show a recognisable unique handle beside each name in the picker, review, payment status and history. Flag an excessive amount at its field before sending.

Why — Initials and colour can match for two different recipients.
Skip — The recipient is fixed and already identified.
Check — Give two friends the same name and avatar. Follow one through a pending transfer and back to history.
Evidence — Design hypothesis. See research/cards/topics.py, money checks 2 and 5.

## date-month — Accept February as well as 02
Area — Forms
Find — date of birth, birth date, day month year, month field, month name, date input, month abbreviation, typed date, validate date
Reviewed 2026-12-29 · Review by 2027-06-29

For separate date fields, let the month take text. Accept 2, 02, Feb and February, with equivalent names in each supported language. Allow mixed case and a trailing dot.

Why — A numeric keypad or two-character limit can block a valid month before validation runs.
Skip — People choose from a month list.
Check — Enter 12 Feb. 1990 and 12 February 1990. Both should resolve to the same date.
Evidence — Live service observation. Hundreds entered month names in a teacher training service. Error rates were not reported. GOV-UK-Design-System-source.txt, src/components/date-input/index.md.

## conditional-questions — Give several follow-up questions their own step
Area — Forms
Find — conditional questions, conditional reveal, follow up questions, radio buttons, guest details, if yes, checkbox reveal, dependent fields, branching questions
Reviewed 2026-12-29 · Review by 2027-06-29

If a choice leads to several questions or one complex question, ask them on the next step. Reserve an inline reveal for one simple related field.

Why — Some screen reader users noticed a change but lost track of where the questions belonged.
Skip — A simple “Other” choice opens one text field.
Check — Choose “Bring a guest”. Ask for name, diet and accommodation on a separate step. Change to “No” and verify the step disappears.
Evidence — Tested with screen reader users, sample size unreported. An-update-on-the-accessibility-of-conditionally-revealed-questions.txt, “How conditional reveals are used”. GOV-UK-Design-System-source.txt, src/components/radios/index.md.

## confirmation — Say when nothing else is needed
Area — Confirmation
Find — confirmation page, booking confirmation, appointment confirmation, after booking, booked appointment, after submission, order confirmation, success page, thank you page
Reviewed 2026-12-29 · Review by 2027-06-29

After success, say what happened and what comes next, including when. If the person is finished, say “You don’t need to do anything else.” Keep at most two actions prominent.

Why — A row of links can look like more required steps.
Skip — If one action remains, such as confirming an email, lead with it.
Check — Read only the heading and first paragraph. Is there anything left to do?
Evidence — NHS user testing, sample size unreported. The two-action limit is a proposed check. NHS-Design-System-source.txt, patterns/confirmation-page/index.njk.

## phone-review — Show the phone number as entered
Area — Forms
Find — phone number review, phone confirmation, phone check answers, mobile number review, phone format, phone stored, phone sign up, confirm mobile, code sent number
Reviewed 2026-12-29 · Review by 2027-06-29

Keep the entered number for review, including spaces and the leading zero. Derive a separate value for sending. If only the stored number remains, the original spacing cannot be recovered reliably.

Why — Adding a country code can make someone question the number they supplied.
Skip — The country is ambiguous. Ask for confirmation before converting.
Check — Type 07700 900 123. Review should show that exact text even if the service stores +447700900123.
Evidence — Live GOV.UK Notify observation, frequency unreported. GOV-UK-Design-System-source.txt, src/patterns/phone-numbers/index.md.

## text-limit — Keep the entire paste over the limit
Area — Forms
Find — character count, character counter, character limit, textarea limit, word count, word limit, pasted text, long paste, maxlength, text box counter
Reviewed 2026-12-29 · Review by 2027-06-29

Keep the full answer editable. Avoid maxlength and input handlers that truncate it. Show how far over the limit it is, announce the excess after typing pauses and block submission until it fits.

Why — A person pasting a long answer may never see the missing ending.
Skip — A fixed-length verification code needs its own paste handling.
Check — Paste 2,050 characters into a 2,000-character answer. Find the final sentence and “50 characters too many”.
Evidence — Counter prototype tested with 17 people. The study did not compare truncation methods. GOV-UK-Design-System-source.txt, src/components/character-count/index.md.

## drag-alternative — Offer the same move with taps
Area — Accessibility
Find — drag and drop, drag cards, draggable cards, dragged cards, task board, drag reorder, reorder list, sortable list, drag alternative, move menu, kanban
Reviewed 2026-12-29 · Review by 2027-06-29

Give each draggable item a “Move to” menu or move buttons. Let someone reach every destination using single clicks or taps, without holding down a pointer or using a keyboard.

Why — Someone who can tap may be unable to hold and drag. Arrow keys alone leave that person dependent on a keyboard.
Skip — The path itself is essential, as in freehand drawing, or the browser handles ordinary scrolling.
Check — Use only taps to move a card between columns and back.
Evidence — Standard. WCAG 2.2, 2.5.7 AA. Understanding-WCAG-2-2-HTML-source.txt, dragging-movements.html.

## result-count — Announce successful searches too
Area — Search
Find — search spinner, search server, loading results, result count, announce results, asynchronous search, screen reader results, search status, live region search
Reviewed 2026-12-29 · Review by 2027-06-29

When results arrive without moving focus, update an existing role="status" region with a full phrase such as “12 results for tent”. Render the empty region before starting the search.

Why — A disappearing spinner gives no spoken signal that waiting is over.
Skip — Navigation or a focused heading already announces the outcome.
Check — With a screen reader, try a slow successful query and one with zero matches. Hear both counts without leaving the search field.
Evidence — Standard for exposing status messages. A count is one implementation. WCAG 2.2, 4.1.3 AA. Understanding-WCAG-2-2-HTML-source.txt, status-messages.html.

## search-suggestions — Keep full search available after an empty suggestion list
Area — Search
Find — search suggestions, article titles, title suggestions, full text search, autocomplete suggestions, no suggestions, empty suggestions, search box suggestions, search titles text
Reviewed 2026-12-29 · Review by 2027-06-29

Label title suggestions by scope. Keep “Search all text for …” available even when no title matches. Lead with actual hits on the results page.

Why — An empty dropdown can look like a failed search even when the article body contains the words.
Skip — Suggestions and results filter the same complete local list.
Check — Search for a phrase found only in an article body. Reach it from the empty dropdown without retyping.
Evidence — Wikipedia interviews, sample size unreported. Improving-search-on-Wikipedia.txt, Problem 1.

## section-status — Let people mark a section complete
Area — Forms
Find — section status, section progress, application overview, task list form, optional questions, optional sections, application sections, mark complete, section finished
Reviewed 2026-12-29 · Review by 2027-06-29

Where optional answers or research may still be pending, ask “Have you finished this section?” Offer “Yes” and “I’ll come back later”. Save either choice and let people reopen the section.

Why — Completing required fields says nothing about an optional answer someone is still drafting.
Skip — A single observable event, such as a successful upload, finishes the task.
Check — Fill every required field and choose to return later. The overview should still show work in progress.
Evidence — Expert guidance. No separate test of this question reported. GOV-UK-Design-System-source.txt, src/patterns/complete-multiple-tasks/index.md.

## card-code — Match security code help to the card
Area — Payments
Find — card payment, payment card, credit card, debit card, card details, card security code, security code help, American Express, Amex, CVV, CVC
Reviewed 2026-12-29 · Review by 2027-06-29

For your own payment fields, update the security code hint and accepted length when the card type changes. Explain where to look. American Express uses four digits on the front. Many other cards use three on the back.

Why — Changing the error alone still sends people to the wrong side of the card.
Skip — A payment provider controls the fields.
Check — Switch from a three-digit test card to American Express and back. Verify the hint and validation each time.
Evidence — GOV.UK Pay tests the pattern quarterly. No separate result for this hint reported. GOV-UK-Design-System-source.txt, src/patterns/payment-card-details/index.md.

## character-shortcuts — Let people switch off letter shortcuts
Area — Accessibility
Find — keyboard shortcuts, single letter shortcuts, character keys, printable keys, key bindings, shortcut settings, hotkeys, remap shortcuts
Reviewed 2026-12-29 · Review by 2027-06-29

For global shortcuts made of printable characters, offer an off switch or allow remapping to include Ctrl or Alt. Another option is to enable them only while their component has focus.

Why — Dictating a word can trigger several commands. Ignoring keystrokes in text fields alone leaves other contexts exposed.
Skip — All shortcuts already require Ctrl, Alt or Command.
Check — Disable shortcuts and press the archive letter with focus outside a text box. The message should stay put.
Evidence — Standard. WCAG 2.2, 2.1.4 A. Understanding-WCAG-2-2-HTML-source.txt, character-key-shortcuts.html.

## identifier-help — Say where to find the right number
Area — Forms
Find — order number, customer number, invoice number, policy number, reference number, wrong identifier, wrong number, tracking number, account number help
Reviewed 2026-12-29 · Review by 2027-06-29

If formats distinguish two identifiers, name the one entered and point to the exact place to find the right one. Verify that location against the real document.

Why — Identifying the mistake still leaves the person looking for the number.
Skip — When formats overlap, explain where to look without guessing which number they entered.
Check — Try an invoice number. A useful message might say “That’s your invoice number. Find the order number above the items in your confirmation email.”
Evidence — NHS user testing, sample size unreported. The order example is an adaptation. NHS-Design-System-source.txt, patterns/ask-for-nhs-numbers/index.njk.

## chart-time — Preserve gaps between observations
Area — Charts
Find — time series, irregular intervals, missing years, missing dates, animated chart, year animation, frame year, time axis, line chart dates, uneven dates
Reviewed 2026-12-29 · Review by 2027-06-29

Space observations by elapsed time. In an animation, advance one year per equal interval and show “No data” for missing years. On a line chart, mark measured points and leave gaps for missing observations in a regular series.

Why — Equal frames for uneven dates can make five years of change look as fast as one.
Skip — The sequence represents stages without calendar dates.
Check — Measure playback. The stretch from 2000 to 2005 should last five times as long as 2010 to 2011.
Evidence — Expert guidance. Mapping-for-a-Sustainable-World.txt, p. 59, fig. 4.8-1. ONS-Service-Manual-Data-visualisation-HTML-source.txt, line-chart.html, “Irregular and missing data”.

## visual-hierarchy — Choose what should stand out first
Area — Composition
Find — hierarchy, visual hierarchy, focal point, visual priority, stand out, competing elements, crowded layout, reading order, emphasis, subordination, attention, poster layout, composition
Reviewed 2026-12-29 · Review by 2027-12-29

When several elements compete, name what the viewer should notice first and second. Make three small arrangements with the same content. Change grouping around an axis, grouping around a centre, then relative size. Keep the words and colours fixed.

Why — A difference in size is only one way to show how the parts relate.
Skip — When people scan comparable items, making one dominate may be misleading.
Check — Show each arrangement briefly at its intended size. Ask what stood out and what seemed related before explaining the intention.
Evidence — Craft exercise adapted from Arthur Wesley Dow, Composition, pp. 23–24. The viewing test is a proposal.

## line-spacing — Test the closest marks on adjacent lines
Area — Typography
Find — leading, line height, line spacing, spacing lines, between lines, multiline text, clipped accents, ascenders descenders, text clipping, tight headings, paragraph spacing, lineheight
Reviewed 2026-12-29 · Review by 2027-12-29

When setting several lines of text, place a descending letter over a tall letter, then over a capital with an accent. Try the actual words at the narrowest width. Adjust the distance between baselines and compare the same copy again.

Why — Letterforms with the same nominal size can reach very different heights and depths.
Skip — A single line clipped by its container needs a check of the container too.
Check — Enlarge the text, load a fallback face and try each supported script. Inspect collisions and whether the eye can find the next line.
Evidence — Lettering practice from Edward Johnston, Writing & Illuminating, & Lettering, pp. 79 and 108. Screen checks are an extension.

## colour-dimensions — Separate changes in hue, lightness and chroma
Area — Colour
Find — colour theory, colour dimensions, colour scale, colour ramp, colour intensity, hue, chroma, saturation, lightness, vividness, less intense, more intense, muted colours, colour matching, colour values
Reviewed 2026-12-29 · Review by 2027-12-29

When a colour feels too strong or too dark, make two sequences from the same swatch. In one, vary lightness while holding hue and chroma steady. In the other, vary chroma at a fixed hue and lightness. Stay within the destination's reproducible range.

Why — A lighter version can still look just as vivid. Available chroma also varies with hue and lightness.
Skip — For a legibility decision, measure contrast against the actual background separately.
Check — Compare at final size, on the same background, after export. Inspect whether any supposedly distinct steps became identical.
Evidence — Colour measurement exercises in A. H. Munsell, A Color Notation, §§41–42 and 127. The export test extends the exercise.

## letter-spacing — Compare optical gaps in lettering
Area — Typography
Find — kerning, tracking letters, letter spacing, optical spacing, wordmark, logo lettering, capital spacing, uneven letters, headline spacing
Reviewed 2026-12-29 · Review by 2027-12-29

When a wordmark or headline has an awkward gap, place the suspect letter between straight neighbours and then between round ones. Stack the two samples. Look at the negative space on either side before moving a single pair.

Why — Equal distances between bounding boxes can produce visibly different spaces between outlines.
Skip — Avoid hand-tuning every pair in running text. Check the actual font loading and shaping first.
Check — Revisit the whole word at reproduction size. Compare with the unadjusted version and inspect the pairs on both sides of the change.
Evidence — Type design practice described in Design With FontForge, p. 171.

## image-balance — Check how a crop shifts attention
Area — Composition
Find — visual balance, image balance, photo composition, image crop, cropping photo, asymmetric layout, visual weight, photograph balance, balance composition, image composition
Reviewed 2026-12-29 · Review by 2027-12-29

When an image pulls a layout to one side, mask a recognisable subject temporarily. Compare the whole composition before changing column widths. Restore the subject and try a different crop.

Why — A small person or another meaningful detail may attract more attention than a large area of texture.
Skip — If the photograph documents an event, preserve details needed to understand it.
Check — Compare the full image and smallest crop with the surrounding copy in place. Ask viewers what they noticed first and whether the meaning changed.
Evidence — Artist's observation in Harold Speed, The Practice and Science of Drawing, diagram XXVII. Attention will depend on the viewer.

## creative-direction — Compare different ideas with the same brief
Area — Creative direction
Find — art direction, creative direction, creative ideas, visual concepts, concept exploration, design alternatives, poster concepts, thumbnails, brainstorm, ideation, design directions
Reviewed 2026-12-29 · Review by 2027-12-29

When the first sketches all tell the same story, write down the audience, the one idea they should take away and what must remain recognisable. Sketch one version that shows the subject directly and another that shows its effect. Keep the message, format and constraints constant.

Why — Changing decorative details can disguise the same underlying idea.
Skip — A settled direction with a production fault needs a targeted correction.
Check — Remove the captions. Ask someone to describe what each sketch communicates. Restore the words, compare with the brief and keep the original if it works better.
Evidence — Proposed creative exercise. Its value depends on the brief and viewer feedback.

## print-detail — Catch vanishing rules before printing
Area — Print
Find — hairlines, print production, print preflight, thin lines print, thin rules, print details, disappearing lines, printed dividers
Reviewed 2026-12-29 · Review by 2027-12-29

When artwork contains fine rules, inspect the exported file for strokes defined by the output device's smallest mark. Set an explicit physical width suitable for the production method and final scale. Confirm limits with the printer.

Why — A rule visible on an office printer may be much thinner on a higher resolution output device.
Skip — Screen-only graphics need testing at their displayed size.
Check — Compare the thinnest lines in an actual-size production proof. Include reversed lines and any artwork reduced during placement.
Evidence — Production guidance from Graphic Design and Print Production Fundamentals, p. 135.

## colour-profiles — Check colour shifts through export
Area — Colour
Find — colour profile, colour conversion, print colours, colour shift, cmyk, icc profile, rgb conversion, print export, colour management
Reviewed 2026-12-29 · Review by 2027-12-29

When an image changes colour between applications or on export, establish how the original numbers were meant to be interpreted. Correct a missing or wrong profile only with known source information. Convert a copy to the destination profile.

Why — Assigning a profile changes the meaning of existing numbers. Conversion can change those numbers to preserve appearance.
Skip — If the source is unknown, request the original export settings before changing the master.
Check — Compare the tagged source and converted copy in a colour-managed viewer. Proof important details on the intended output.
Evidence — Production workflow in Graphic Design and Print Production Fundamentals, p. 116.
