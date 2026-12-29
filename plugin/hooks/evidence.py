"""When someone wants a different result, not just a different page.

Agents read numbers well once they have them. What they miss is looking for
evidence that is not in front of them, and checking later whether a change
worked. So this does not judge numbers. It asks for them, and it remembers.
"""
import datetime
import re

import store

RESULT = (r"(?:orders?|sales|revenue|purchases?|conversions?|conversion rate|sign[- ]?ups?|registrations|subscribers|subscriptions|retention|churn|bounce rate|"
          r"installs|downloads|engagement|ratings?|complaints|bookings|donations|refunds|cancellations|drop[- ]?off)")
NOT_A_PAGE = r"(?![- ]?\s*(?:page|screen|table|list|button|form|card|chart|graph|view|column|tab|section|component|field|modal|dialog|label|icon|row|link|flow|icons?|stars?)s?\b)"
PEOPLE = r"(?:people|users|customers|visitors|buyers|members|readers|players|guests|clients|patients|students|they)"
STUCK = (r"(?:leav(?:e|ing)|giv(?:e|ing) up|abandon(?:ing)?|drop(?:ping)? off|quit(?:ting)?|stop(?:ping)? (?:at|using|before|halfway|there)|complain(?:ing)?|"
         r"get(?:ting)? (?:lost|stuck|confused)|are (?:lost|stuck|confused|leaving)|never (?:come|finish|buy|use|find|return)|"
         r"(?:don'?t|do not|aren'?t|are not|can'?t|cannot) (?:finish|buy|buying|sign|use|using|come|return|understand|notice|find|order|pay|complete))")
DOES = r"(?:signs?|buys?|uses?|finish(?:es)?|completes?|clicks?|comes? back|returns?|notices?|finds?|orders?|books?|pays?|subscribes?|read?s?)"
WANTS = re.compile("|".join((
    rf"\b{RESULT}\b(?:\s+\w+){{0,4}}?\s+(?:dropped|dropping|fell|fallen|falling|halved|declined|declining|(?:is|are|went|go|going|gone|been) (?:\w+ )?(?:down|low|lower|worse|bad)|tanked|plummeted|collapsed|stalled|(?:is|are) (?:\w+ )?(?:low|high))\b",
    rf"\b(?:increase|boost|grow|raise|improve|lift|reduce|lower|cut|decrease)\s+(?:(?:our|the|my|your|overall|daily|monthly|mobile)\s+){{0,2}}{RESULT}\b{NOT_A_PAGE}",
    rf"\b(?:get|want|need|bring|sell|drive|win)\w*\s+(?:\w+\s+){{0,2}}?(?:more|better|higher|fewer)\s+(?:{RESULT}|{PEOPLE} to)\b{NOT_A_PAGE}",
    rf"\b(?:nobody|no one|(?:hardly|barely) any(?:one|body)|(?:very |too )?few {PEOPLE}|not enough {PEOPLE}|only \d+ {PEOPLE})\s+(?:\w+\s+){{0,2}}?{DOES}\b",
    rf"\b(?:{PEOPLE}|everyone|most)\s+(?:\w+\s+){{0,2}}?{STUCK}\b",
    rf"\bso (?:that )?(?:more|fewer) {PEOPLE}\b",
    rf"\b(?:losing|lost) (?:\w+ )?(?:customers|users|orders|sales|money|subscribers|visitors|buyers)\b")), re.I)
WAYS_ON = {"keep": "it worked, so it stays", "undo": "it did not work, so it goes back", "again": "it did not work, so the next cause is tried", "wait": "too early to tell"}


def wants_a_result(words):
    """The words that say so, or an empty string."""
    found = WANTS.search(re.sub(r"\s+", " ", words[:4000]))
    return found.group().strip() if found else ""


def tries(folder):
    """Changes that are still waiting for their answer."""
    return [e for e in store.decisions(folder) if e.get("trying")] if folder else []


def places(folder):
    """Where evidence was found before."""
    found = []
    for entry in store.decisions(folder, everything=True) if folder else []:
        if entry.get("where") and entry["where"] not in found:
            found.append(entry["where"])
    return found[-4:]


def how_to_save():
    day = (datetime.date.today() + datetime.timedelta(days=14)).isoformat()
    return (f'{store.command()} try "<what you changed>" --was "<the number or fact today>" --expect "<what it should become>" '
            f'--where "<where to look, or whom to ask>" --check-on {day}')


def first(folder, words):
    """Said once, as soon as someone asks for a result."""
    known, waiting = places(folder), tries(folder)
    return "\n".join(l for l in (
        f"The user wants a different result (\"{words}\"), not just a different page. Before changing it, look for evidence you can reach: files here, "
        "connected tools for numbers, errors, reviews or messages, and what changed around that time." + (
            f" Used here before: {'; '.join(known)}." if known else ""),
        "If the cause shows, fix that alone and leave the rest, so that anyone can tell what helped. Leaving the page as it is can be right too.",
        "If there is nothing to go on, ask for it: what they can see, or what someone said.",
        f"Still being tried: {'; '.join(e['id'] + ' ' + e['text'][:80] for e in waiting[:3])}. A second change to the same thing now hides whether the first worked." if waiting else "",
        f"If you change something, save how anyone will know: {how_to_save()}") if l)


HELD = """prodesign is holding this change. It creates or largely rewrites UI, but the user asked for a result ("{words}"), and nothing shows yet that this is the cause.

Do this now:
1. Look for evidence you can reach yourself: files here, connected tools for numbers, errors, reviews or messages, and what changed around that time.
2. If the cause shows, make that fix alone. Small fixes are not held. Tell the user why nothing else was touched.
3. If there is nothing to go on, say in one line what you noticed, and ask ONE question about what they can see or have heard: where people stop, what someone wrote, or where the numbers are. Everyday words, two to four options that lead to different work. Then end your turn and wait.

The hold lifts when the user replies.
Only if the evidence really asks for a change this big, or the user told you to go ahead without questions, write what the evidence is in {reason} and try again.{known}"""

FORGOTTEN = """The user asked for a result ("{words}"), and nothing says how anyone will know whether this change brought it. Save that now:
{how}
No numbers? Then who can be asked, and what they say today, such as --was "Rosa called me twice last week" --where "ask Rosa".
Pick a date by which enough people will have come past. If nobody can ever tell, say so plainly to the user instead."""


def new_try(folder, text, was, expect, where, day):
    """(problem, entry, note)"""
    for name, value in (("--was", was), ("--expect", expect), ("--where", where)):
        if not (value or "").strip() or "<" in value:
            return f"Not saved. {name} is missing: " + {"--was": "without how it is today, nobody can see a difference later.", "--expect": "what should it become?",
                                                       "--where": "where will someone look, or whom will they ask?"}[name], {}, ""
    try:
        if datetime.date.fromisoformat(day or "") <= datetime.date.today():
            return "Not saved. --check-on has to be later than today.", {}, ""
    except ValueError:
        return "Not saved. --check-on needs a date such as 2027-01-31.", {}, ""
    others = tries(folder)
    note = ("Also still being tried: " + "; ".join(f"{e['id']} {e['text'][:80]} (until {e.get('check_on')})" for e in others[:3])
            + ". If they touch the same thing, nobody will know which one did it. Tell the user.") if others else ""
    return "", {"trying": True, "text": text, "was": was, "expect": expect, "where": where, "check_on": day, "by": "agent"}, note


def outcome(folder, name, found, then, day):
    """(problem, entry)"""
    entry = next((e for e in tries(folder) if e["id"] == name), None)
    if not entry:
        return f"Nothing called {name} is being tried. Waiting for an answer: " + ("; ".join(f"{e['id']} {e['text'][:80]}" for e in tries(folder)) or "nothing"), {}
    if then == "wait":
        try:
            if datetime.date.fromisoformat(day or "") <= datetime.date.today():
                raise ValueError
        except ValueError:
            return "Not saved. To wait longer, give a later date with --check-on.", {}
        kept = {k: entry[k] for k in ("trying", "text", "was", "expect", "where", "by") if k in entry}
        return "", {**kept, "check_on": day, "found": found, "replaces": name}
    short = " ".join(found.split())
    return "", {"text": f"{entry['text'].rstrip('.')[:110]}: {WAYS_ON[then]}. Found: {short[:120]}{'...' if len(short) > 120 else ''}", "tried": then, "found": found,
                "was": entry["was"], "expect": entry["expect"], "where": entry["where"], "by": "agent", "replaces": name}


def due_line(entry):
    return (f"- TIME TO LOOK: {entry['id']} {entry['text'][:160]}. It was: {entry.get('was', '')[:100]}. Expected: {entry.get('expect', '')[:100]}. Look here: {entry.get('where', '')[:120]}. "
            "After doing what the user asks now, make sure the change really went live, look, tell them in one line how it went and what else changed at that time, then: "
            f"{store.command()} result {entry['id']} --found \"<what you found>\" --then keep|undo|again|wait")

