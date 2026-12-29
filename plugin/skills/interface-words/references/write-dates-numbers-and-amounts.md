# Write dates, numbers and amounts

**Use it when** a date, a time, a price, a count or a phone number stands in the text or beside a field.
**Not when** it is data for machines. There `2027-04-03` is right.

## Method

1. **Dates people read:** month as a word, "3 April 2027". `03/04/2027` is April in London and March in Chicago, and screen readers follow the same split.
2. **With a weekday** if people have to be somewhere: "Saturday 3 April". Calculate the weekday, do not guess it.
3. **The example beside a field:** a day above 12 and a month below 10, such as `27 3 1990`. It shows the order, and that no zero is needed.
4. **Let the code write it** for the language of the page: `Intl.DateTimeFormat`, `Intl.NumberFormat`. Set the language on the page too.
5. **Times:** with the time zone if people are in different ones. "Until 5 June" is unclear: write "until the end of 5 June".
6. **"In 3 days", "yesterday":** good for something fresh. Beside it, or on touch, the full date.
7. **Prices:** the whole amount people pay, before they decide, with what is in it.
8. **Phone numbers and long codes:** in groups, as people say them. Show them back the way they were typed.
9. **One and many:** "1 photo", "2 photos". Other languages have more forms. Use the message format of your framework, not an added "s".
10. **None is not zero.** "No data" and "0" are different.

## Worked example

A cancellation line in a German shop with customers in Austria, Turkey and the USA.

- **Before:** "Free cancellation until 05/06. After that 50% fee applies."
- **After:** "You can cancel for free until Saturday 5 June 2027, 11:59 pm Berlin time. After that you pay half, €19."

Weekday and amount come from the code. 5 June 2027 really is a Saturday.

## Check

- Look for two numbers with a slash or a dot, both 12 or less.
- Set the page to another language. Do date, price and plural follow?
- Try 0, 1, 2, 5, 21 and 1,234,567.

**Source:** W3C notes on understanding, GOV.UK Design System, craft whose logic can be checked. See [sources](sources.md).
