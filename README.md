# prodesign

**AI agents make designs that look finished. prodesign makes your agent use them the way people will, find where they fail, and repair that.**

A plugin for Claude Code and Codex. It covers apps, websites, words, posters, print, logos, charts and signs, and it can work out the UX of an app that doesn't exist yet.

[Install it](#install) · [Try an example](https://biricat.github.io/prodesign/laundry.html)

## How it helps

These pairs come from the same AI model. An agent got a request and made the first draft. Then an agent with prodesign got that draft and the same request, used it as people would, and repaired what failed them.

### A sign for drivers, read at night

A town switches off its street lights so that people can see the stars. This sign stands at the car park.

| Without prodesign | With prodesign |
|---|---|
| ![A black sign. The largest words are: Lights off. Much smaller below: Drive at walking pace. Park, then headlights off.](docs/images/sign-without.png) | ![A black sign with three equally large lines: Drive slowly. Park first. Then lights off.](docs/images/sign-with.png) |

From far away a driver can only read "Lights off", and people may be lying on blankets ahead. Now the largest words stand in the order a driver needs them.

### An app for 3 am

Two parents track a newborn's feeds, one hand free. One of them taps **Left**. This is the next screen.

| Without prodesign | With prodesign |
|---|---|
| ![The screen says: Feeding on Right.](docs/images/app-without.png) | ![The screen says: Feeding on Left.](docs/images/app-with.png) |

The first draft looked just as finished. But both halves led to the same screen, so the wrong side was on record.

### A shop that rents out ladders

Someone wants to clean a gutter that is 3 m up, and asks the website which ladder to take.

| Without prodesign | With prodesign |
|---|---|
| ![The website recommends the 4 m leaning ladder.](docs/images/ladder-without.png) | ![The website recommends the 3 m step ladder.](docs/images/ladder-with.png) |

At a gutter this low, the leaning ladder can only lean on the gutter. The safety tag on that same ladder says never to do that. No single screen shows this fault. You find it when you use the website and the tag together, like a customer.

## Install

**Claude Code**, in a terminal:

```bash
claude plugin marketplace add Biricat/prodesign
```

```bash
claude plugin install prodesign@prodesign
```

Or inside a session: `/plugin marketplace add Biricat/prodesign`, then `/plugin install prodesign@prodesign`.

**Codex**, in a terminal:

```bash
codex plugin marketplace add Biricat/prodesign
```

```bash
codex plugin add prodesign@prodesign
```

Start a new session afterwards. Codex runs a plugin's automatic checks only after you have approved them: open `/hooks` in the CLI, or Settings > Hooks in the desktop app. The skills and the audit work without that.

**You need** a Mac or Linux, Python 3.9 or newer, and Chrome, Edge, Brave or Chromium for the checks that look at pages. It was built and tested on a Mac. Linux is untested, and Windows does not work yet.

## Start with an audit

You already have an app, a site or a flyer? Open your project and ask in your own words:

> Audit my iOS app.

> Why do people give up at our checkout?

> Check this flyer before it goes to the printer.

The audit goes through the areas that fit, one at a time, such as the main tasks, dead ends, wording, touch, large text and colour. Every finding says what happens, to whom, and how that is known. It also says what works and should stay, and what could not be checked. There is no score, and nothing is changed until you have read the report and chosen what to repair.

There are audits for whole apps on iPhone and Android, websites, single screens, single tasks, looks, accessibility, brands, printed pieces, reports and signs in buildings. A whole app takes a while and uses a good part of your plan's limits. Begin with one screen or one task if you only want to try it.

## Only an idea so far?

Describe the app in a few sentences:

> Explore an app for our building. 14 flats share two washing machines, and people get angry with each other.

![Two phone screens side by side. Mira reads: Machine 1 should be done since 19:20. The neighbour was told and has not answered. Jon reads: Your wash was done at 19:20. A neighbour is waiting. From 19:35 they may put it in your basket.](docs/images/explore.png)

**[Press through this example](https://biricat.github.io/prodesign/laundry.html).** An agent made it with prodesign from a short request like this one. Choose "The wash is done and nobody comes", and press the buttons for both neighbours.

You get its UX as a page you can press through: every screen, what is on it, what happens after each press, and what the other people in the app see. It covers a usual day, the first day and the days it goes wrong. Behind each screen stands the need it serves, with a link to the study or page it comes from. Guesses are marked as guesses. Arrangement and look come later, and you choose them.

It rests on what others have published and doesn't replace talking to real people. It takes a while, like a whole audit.

## What else it does

- **21 skills** for exploring, user flows, interfaces, mobile apps, motion, accessibility, wording, colour, type, layout, logos, icons, posters, books, packaging, signs, charts, ideas and research with people. The right ones are picked from what you ask for.
- **It asks before it builds.** A new screen or product is held back until someone has said what it is for and chosen how it is arranged.
- **It remembers.** What you decide is saved in the project, so nobody asks twice.
- **It looks at the result.** Pages are opened, measured and used by keyboard before the agent says it is done.

If a check gets in your way, `prodesign settings` lists them all and how strict each one is. Ask your agent to change one.

## What we know, and what we don't

- **It finds faults that matter.** In 20 drafts like the ones above it named 69 faults and solved 65. The agent that found them also judged them. We checked the ones shown here again ourselves, not all 69.
- **It doesn't make a single design prettier.** In a blind comparison of 19 pairs, made with an earlier version, the one with prodesign was chosen 11 times. Chance would give about 10.
- **No study with real people shows a better UX yet.** If you try it on something real, tell us what it found and what it missed.

## What it saves, and where

Everything stays on your computer. The plugin sends nothing anywhere. Your agent itself still works as usual, with the service you use it with.

In each project it makes a folder `.prodesign`:

- `decisions.jsonl` holds what was decided, with your words, and who decided. **It is meant to be shared with the project,** so look at it before you push to a public repository.
- `audits/` and `explorations/` hold audit reports and explorations. They are kept out of git.
- `log.jsonl` holds your messages to the agent. It is kept out of git unless you choose to share it.

Rules that count for you in every project are in `~/.prodesign`.

## Update or remove

**Claude Code:**

```bash
claude plugin marketplace update prodesign && claude plugin update prodesign@prodesign
```

```bash
claude plugin uninstall prodesign@prodesign
```

**Codex:**

```bash
codex plugin marketplace upgrade prodesign && codex plugin add prodesign@prodesign
```

```bash
codex plugin remove prodesign@prodesign
```

## Something wrong?

Open an [issue](https://github.com/Biricat/prodesign/issues) and say what you asked for, what happened, and what you expected.

## Licence and sources

[MIT](LICENSE). The guides are written in our own words from open books, standards and studies. Each skill lists what it used, and how sure it is, in `references/sources.md`. One example sentence in the translation guide comes from the Mailchimp Content Style Guide (CC BY-NC 4.0) and keeps that licence.
