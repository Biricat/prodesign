# Ask before you design

A one-line request usually names a solution. The reason behind it stays in the user's head. You can build the wrong thing well in minutes, and one question takes the user seconds, so asking is the faster path.

## Do you need to ask?

Imagine two sensible people building this request separately. Would their results differ in a way the user cares about?

| The request | Do this |
|---|---|
| Small and clear: "change this label to Save" | Do it. Ask nothing. |
| Clear, with one open decision | Ask that one question. |
| Short or vague | Run the flow below. |
| Nobody can answer, or the user said to go ahead | Take the likeliest reading, build the version that is easiest to change, and list your guesses. |

## The flow

1. **Look first.** Read the project, its UX record (`docs/ux.md`) if there is one, and the running product if you can. Anything you can look up is not a question.
2. **Say what you understood**, in one line, including what you found. A wrong reading then shows at once.
3. **Ask one question and wait.** Leave work that depends on the answer until it arrives.
4. **Let the answer choose the next question.** There is no list to get through.
5. **Stop** when the answers left would not change what you make.
6. **Play it back** and get a yes. Then build.

## Which question comes next

Ask the one whose answer would change the design most. Test it: picture the two likeliest answers. If you would make the same thing either way, skip the question.

| If you don't know | It decides |
|---|---|
| What should be different for someone afterwards | Whether this is even the right thing to make |
| Who it is for, and the moment they reach for it | What comes first, how much fits, how fast it must be |
| What happened that led to this request | The real problem behind the one that was named |
| What people do today, or what was already tried | What to keep, and what you have to beat |
| What must not get worse | Which gains are not worth taking |
| How big this should be right now | One screen, or a first working version |
| What the user already pictures or can't stand | The look and character |

The first two matter most often. When something already exists and isn't working, start with what happened.

## Asking well

- **One decision per question.** If it needs an "and", it is two questions.
- **Everyday words.** Say "the moment someone opens it", not "use case" or "user journey".
- **Offer two to four answers that lead to different designs**, and say in a few words what each one leads to. Put your recommendation first, with the reason.
- **Ask openly when you want a story.** Options would put words in their mouth. "Tell me about the last time this annoyed you" beats a list of annoyances.
- **Ask for what they know, not for the design.** They know their customers and their reasons. Working out the layout is your job.
- **For looks, show instead of asking.** People who can't describe a style can still point at one. Make two rough versions that arrange the same real content differently, and ask which makes the task easier. Don't say which you prefer until they have chosen, or you will steer them. "Neither" and "you decide" are fine answers. If you can't show anything yet, ask for an example: "Which app or place feels right for this, and what about it?"
- **If an answer is too broad to design from**, such as "everyone" or "modern", ask once for one real case. Then move on.
- **If two answers conflict**, show both and ask which wins.

Use `AskUserQuestion` in Claude Code or the question tool available in your Codex mode. If neither is available, end your message with the question. Give short lettered options when they help. Reply in the user's language. A default, a dismissal or silence is no answer.

## When to stop

Three to five questions are usually enough. After five, play it back even if there are gaps.

"You decide", "just build it" or a short, tired answer means stop now. Take your recommended answers and list them as guesses.

## Playing it back

Two or three sentences they can correct at a glance:

> This is for **[person]** when **[moment]**, so that **[what is different afterwards]**. It must not **[what can't get worse]**. I'll start with **[first thing]**. I'm guessing that **[anything they did not tell you]**. Is that right?

Use only what they said or what you found. Mark everything else as a guess. After a yes, save it in the UX record in the user's own words. If they correct one thing, change it and go. Don't restart the questions.

Use `--said` only for words the user actually supplied. If the command cannot verify them, say the decision was not saved by Prodesign. Never supply an option you wrote as the user's quote.

## Later, during the work

Ask again, one question, when the decision is theirs:

- One goal can only gain if another loses, such as sales against trust.
- People already rely on what you want to change.
- The page needs a fact, price, quote or promise that only they can confirm.
- It would be hard to undo.

Decide everything else yourself and say what you chose.

## Example

> **User:** make me a habit tracker
>
> **Agent:** A habit tracker, starting from an empty project. What usually goes wrong with habits for the person this is for?
>
> A. They miss a day and give up. I'd build it around coming back, with no streak to lose. My pick, because a plain checklist does nothing for this.
> B. They forget. I'd build it around the right reminder at the right moment.
> C. They track too much and get tired of it. I'd build it around one habit and one tap.
>
> **User:** A, that's me
>
> **Agent:** So it's for you, and the hard part is the day after a miss. Tell me about the last habit you dropped. What happened that week?
