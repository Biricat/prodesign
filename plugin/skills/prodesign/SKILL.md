---
name: prodesign
description: Front door for all design work, from interfaces and apps to logos, posters, print, charts and signs. Picks the right design skill and the order of work, and looks up what a project already has and what its people decided. Use when making, redesigning or judging anything people will see, when a request spans several kinds of design, or when the user states a lasting preference or asks who decides.
---

# Prodesign

A corrected date or one changed word needs none of this page.

Stay in the project. In Claude Code run `prodesign`. In Codex replace `prodesign` in every example with `python3 "/absolute/path/to/plugin/bin/prodesign"`. Use the actual plugin root, two levels up from this file's folder (`skills/prodesign/`).

If Codex reports hooks off or awaiting review, say once per session, “For automatic checks, review Prodesign hooks in `/hooks` in the CLI or Settings > Hooks on desktop.” You can still use skills and run checks manually.

For everything else this page only shows the way. **Three steps before you make anything:**
1. Pick the skill below that leads and open it.
2. On its page, find the line that sounds like the request, and read **the one file** it points to. That is where the method is.
3. Nothing fits, or it lies between two skills? `prodesign find "<the request in plain words>"`, then `prodesign show <skill/file>`.

Most mistakes we have seen came from stopping one step early.

**And one after: look at it.** Run `see` on the page or the app screen. If it prints a plan, follow it until you have the pictures. Open them, and say what you could not see. Code that reads well can still cut off a name.

The user's words come first, then the decisions in the project, then the skills.

**A new product, or a big change nobody explained?** If the brief leaves the audience unclear, ask who it is for and wait for the answer before building. If the user already said to go ahead, state your assumptions.

## Choose a skill

Each name points inside the plugin. If `prodesign:colour` is missing from the skill list, open `skills/colour/SKILL.md` under the plugin root.

| The work is about | Open |
|---|---|
| **An app or a new part that does not exist yet:** what its UX has to be, worked out from research and given as screens to walk through | `prodesign:explore` |
| **Finding out what is wrong** with an app, a site, a screen, a task, a brand or a printed piece: audits, reviews, checks before release | `prodesign:audit`. It goes through all the skills that fit |
| What happens before, between and after screens: onboarding, sign-in, paywalls, buying, cancelling, coming back, dead ends, the structure of an app | `prodesign:user-flows` |
| Screens, forms, lists, tables, navigation, search, settings, and buttons that do nothing or the wrong thing | `prodesign:interface-design` |
| Apps for iPhone, iPad and Android: touch, sheets, platform habits, Flutter, React Native, Swift, Kotlin | `prodesign:mobile-apps` |
| Whether and how something moves, small answers to a press, sound | `prodesign:motion` |
| Keyboard, screen readers, zoom, time to react, being understood | `prodesign:accessibility` |
| The wording of buttons, labels, errors, help, dates, and translation | `prodesign:interface-words` |
| Palettes, brand colours, contrast, dark mode | `prodesign:colour` |
| Choosing and setting type, lettering, other scripts | `prodesign:typography` |
| Order, space, grids, balance, one design in several sizes | `prodesign:layout` |
| A logo, a favicon, a brand and its rules | `prodesign:logos-and-identity` |
| One icon, a set, pictures on signs | `prodesign:icons-and-symbols` |
| Posters, flyers, adverts, social pictures | `prodesign:posters-and-advertising` |
| Series of pages, booklets, newsletters, reports | `prodesign:magazines-and-books` |
| Boxes, labels, folds, ink, files for the printer | `prodesign:packaging-and-print` |
| Finding the way, signs, labels in rooms | `prodesign:signs-and-exhibitions` |
| Charts, dashboards, maps | `prodesign:charts-and-maps` |
| Ideas, briefs, templates, criticism, "who is right" | `prodesign:ideas-and-critique` |
| Asking, watching and testing with people | `prodesign:research-with-people` |

**Requests that sound like one skill and belong to another:**
- "Show me three layouts", or a list that others fill and where pictures may be missing: `prodesign:layout`
- "Which of our two logos or club badges is better?": `prodesign:logos-and-identity`, not a vote. A badge with a number on an icon: `prodesign:icons-and-symbols`
- "Three ideas" that should say different things: `prodesign:ideas-and-critique`
- "What do you think of this draft?": `prodesign:ideas-and-critique`. "Check the whole app": `prodesign:audit`, not one skill alone
- "Our sign or notice is ignored": first `prodesign:ideas-and-critique`, the question behind the order

**Work that needs more than one:** let one lead and borrow single files from the others.
- **New app or site:** explore, if the user has an idea and no UX yet. With a UX at hand user-flows first, for the main flow and its detours. Then interface-design leads, for a phone app together with mobile-apps. Then interface-words, layout, colour, and accessibility before it is done.
- **Event:** ideas-and-critique, then posters-and-advertising, then packaging-and-print for the files.
- **New shop or club:** logos-and-identity, then colour and typography for its rules, then the things it needs.
- **Report:** charts-and-maps for the figures, magazines-and-books for the pages.

## Order of work

1. **Purpose.** Who, in which moment, should know, feel or do what?
2. **Look what is there:** decisions, parts, names.
3. **Idea and words.** Real content, no filler.
4. **Arrangement** in grey. Two that differ, if nobody has chosen yet.
5. **Look:** type, colour, pictures, from the subject.
6. **Moments:** empty, wrong, late, long, small, dark.
7. **See it** as people will. Repair in one go.

Weak work usually fails at an earlier step than the one being polished. Find the first one that fails and begin there. Skip what the task does not need: a corrected date needs none of this.

## Commands

Append one command at a time.

| To | Add |
|---|---|
| Find a check or a file for a task, and read it | `find "table with bulk actions"`, then `show <id>` |
| Find a component, colour or timing the project already has | `parts "button"` |
| See a changed page: how it looks, its other moments, how it answers a press. Enough for most work | `see` and an address on this computer or an HTML file |
| Work out the UX of a new app, area by area | `explore start`, `explore next`, `explore show` |
| See the flows of the project, their dead ends and what belongs to no superflow | `flows check`, `flows map` |
| See an app screen | `see <screen file>`, such as `see lib/orders.dart`. With a simulator or emulator it prints the commands to take the pictures there. `see --preview <screen file>` draws four versions at once where Flutter or React Native can: small phone, usual, text twice as large, dark |
| See what is on a phone right now, or any picture | `look` and `iphone`, `android` or a picture. A real phone only after the user said yes to exactly that picture, with `--said "<their words>"` |
| See a mark, poster or pattern far away, in grey, tiny, repeated | `proof <file>` |
| Only one part of `see`, or movements frame by frame | `check`, `stress`, or `feel --seen often` |
| Measure colour, type, a printed page, or use by keyboard | `colour <file>`, `type <HTML file>`, `print <HTML file>` with `--size`, `--paper` and `--printer` when you know them, `handle <HTML file>` |
| See or settle who uses it, how they get in, and what things are called | `shape` |
| Let the user choose between two arrangements, before building | `options <first> <second> --usual <usual> --because "<why the first>" --because "<why the second>" --for "<screen>"`, then `chose`. With `--look` for two looks |
| See what is decided | `decisions`, or `why <id>` for the story behind one |
| Save something the user decided | `decide "<one sentence>" --said "<their exact words>"` |
| Save a change that should bring a result, to check it later | `try "<what changed>" --was "<today>" --expect "<then>" --where "<where to look>" --check-on <date>`, and later `result <id>` |
| Answer a suggestion waiting for the user | `accept <id>` or `decline <id>`, with `--said "<their words>"` |
| See who has the last word, or how strict the checks are | `owners`, `settings` |
| Keep the log of the user's messages private, or share it in git | `log private` or `log share` |

Run `prodesign show asking` for help asking the user or `prodesign show cards` for all cards. Without the command, open `reference/asking.md` or `reference/cards.md` under the plugin root. Say which checks you could not run.
