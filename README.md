# prodesign

A plugin for Claude Code and Codex that finds what is wrong with a design, says why, and helps repair it. For an app that doesn't exist yet, it works out the UX. It covers apps, websites, words, posters, print, logos, charts and signs.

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

Open your project and ask in your own words:

> Audit my iOS app.

> Why do people give up at our checkout?

> Check this flyer before it goes to the printer.

The audit goes through the areas that fit, one at a time, such as the main tasks, dead ends, wording, touch, large text and colour. Every finding says what happens, to whom, and how that is known. It also says what works and should stay, and what could not be checked. There is no score, and nothing is changed until you have read the report and chosen what to repair.

There are audits for whole apps on iPhone and Android, websites, single screens, single tasks, looks, accessibility, brands, printed pieces, reports and signs in buildings. A whole app takes a while and uses a good part of your plan's limits. Begin with one screen or one task if you only want to try it.

## Only an idea so far?

Describe the app in a few sentences:

> Explore an app for our building. 14 flats share two washing machines, and people get angry with each other.

You get its UX as a page you can press through: every screen, what is on it, what happens after each press, and what the other people in the app see. It covers a usual day, the first day and the days it goes wrong. Behind each screen stands the need it serves, with a link to the study or page it comes from. Guesses are marked as guesses. Arrangement and look come later, and you choose them.

It rests on what others have published and doesn't replace talking to real people. It takes a while, like a whole audit.

## What else it does

- **21 skills** for exploring, user flows, interfaces, mobile apps, motion, accessibility, wording, colour, type, layout, logos, icons, posters, books, packaging, signs, charts, ideas and research with people. The right ones are picked from what you ask for.
- **It asks before it builds.** A new screen or product is held back until someone has said what it is for and chosen how it is arranged.
- **It remembers.** What you decide is saved in the project, so nobody asks twice.
- **It looks at the result.** Pages are opened, measured and used by keyboard before the agent says it is done.

If a check gets in your way, `prodesign settings` lists them all and how strict each one is. Ask your agent to change one.

## What it saves, and where

Everything stays on your computer. The plugin sends nothing anywhere. Your agent itself still works as usual, with the service you use it with.

In each project it makes a folder `.prodesign`:

- `decisions.jsonl` holds what was decided, with your words, and who decided. **It is meant to be shared with the project,** so look at it before you push to a public repository.
- `audits/` and `explorations/` hold audit reports and explorations. They are kept out of git.
- `log.jsonl` holds your messages to the agent. It is kept out of git unless you choose to share it.

Rules that count for you in every project are in `~/.prodesign`.

## Update or remove

```bash
claude plugin marketplace update prodesign && claude plugin update prodesign@prodesign
```

```bash
codex plugin marketplace upgrade prodesign
```

```bash
claude plugin uninstall prodesign@prodesign
```

```bash
codex plugin remove prodesign@prodesign
```

## Something wrong?

Open an [issue](https://github.com/Biricat/prodesign/issues) and say what you asked for, what happened, and what you expected.

## Licence and sources

[MIT](LICENSE). The guides are written in our own words from open books, standards and studies. Each skill lists what it used, and how sure it is, in `references/sources.md`. One example sentence in the translation guide comes from the Mailchimp Content Style Guide (CC BY-NC 4.0) and keeps that licence.
