# Sincerely

Check whether your cover letter sounds like AI. Sincerely scores it out of 100 and shows every line that gave it away. It reads LinkedIn posts, emails and READMEs too.

**[Try it in your browser](https://sincerely.muratbekgi.com)**. Your text never leaves the page.

[![CI](https://github.com/garag0l/sincerely/actions/workflows/ci.yml/badge.svg)](https://github.com/garag0l/sincerely/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme-dark.svg">
  <img src="docs/readme-light.svg" width="760" alt="A sentence from a template cover letter with the stock phrases highlighted. It scores 0 out of 100.">
</picture>

```bash
npx skills add garag0l/sincerely
```

That adds it to Claude Code and other coding agents as a skill. [Other ways to install](#install)

## Why this exists

Recruiters now read the fortieth "I am writing to express my strong interest" of the morning and stop at the comma. The same thing happens on LinkedIn ("I'm thrilled to announce"), in the inbox ("I hope this email finds you well") and on GitHub ("a blazing fast, robust and comprehensive solution"). The words are not wrong. They are just the words a model picks when nobody gave it a fact to use instead.

Sincerely finds those words and the habits that travel with them: the em dashes, the rule-of-three lists, the sentences that all run the same length, the paragraphs that start with I, the hashtag wall, the letter that never names the company. You get a score, the list, and one instruction: for each flagged line, say the specific thing that happened.

**Humanize** does the mechanical half for you. It deletes the filler (intensifiers, connectives, dashes), swaps the stock opener, closer and salutation for a bracketed prompt, and turns every remaining tell into `[be specific: …]`. It never invents a fact; the brackets are where yours go. The weak example letter goes from 0 to 78 once they are filled.

It is three things that share one rule file:

- **A Claude skill.** Ask Claude "does this sound like AI?" or have it score its own draft before it hands one over.
- **A command-line scorer.** Python 3.11+, no packages, exit code gates a pipeline.
- **A web page**, live at [sincerely.muratbekgi.com](https://sincerely.muratbekgi.com) and in `web/`. Same `tells.json`, same checks ported to the browser, nothing sent anywhere. Host your own copy on any static host.

## What it checks

165 phrases in seven weighted categories (tells, hype, stock phrases, clichés, rhetorical patterns, connectives, intensifiers), then the habits for the kind of text:

| Mode | Habits |
|---|---|
| all | em/en dashes as punctuation, stock opener, stock closer, rule of three, uniform sentence rhythm, length |
| `cover-letter` | "Dear Hiring Manager", never names the company (`--company`), no numbers, sentences that all start with I |
| `linkedin` | hashtag wall, emoji wall, one-line-paragraph "broetry", engagement-bait closers, no numbers |
| `email` | "finds you well" openers past the Subject and greeting, no question and no request |
| `readme` | no Install, no Usage or code block, badge wall, emoji headings, bold-bullet feature wall |

Score bands: 90+ sounds like a person; 70 to 89 passes with a few tells; 40 to 69 reads as generated; under 40 is a template.

## Install

### Claude Code

```bash
git clone https://github.com/garag0l/sincerely.git ~/.claude/skills/sincerely
```

### Claude.app and Claude Desktop

Download this repository as a ZIP (**Code → Download ZIP**) and upload it under **Settings → Capabilities → Skills**.

### The web page

Copy `web/` to any static host (Cloudflare Pages, GitHub Pages, Netlify) or open it through any local file server. It is one HTML file and one JSON file.

## Usage

```
Does this cover letter sound like AI? <paste>
Score this LinkedIn post before I publish it.
Make this email sound like me.
```

Or directly:

```bash
python3 scripts/sincerely.py letter.txt                      # cover letter (default)
python3 scripts/sincerely.py letter.txt --company "Northwind"
python3 scripts/sincerely.py post.txt --mode linkedin
python3 scripts/sincerely.py draft.txt --mode email
python3 scripts/sincerely.py README.md --mode readme
cat draft.txt | python3 scripts/sincerely.py - --json
python3 scripts/humanize.py letter.txt                       # the rewrite with [be specific: …] markers
```

The two example letters in `examples/` score 0 and 100. The difference between them is not vocabulary; the second one names the company, gives four numbers, and spends its first sentence on the reader's problem.

## What's inside

| File | Purpose |
|---|---|
| [`SKILL.md`](SKILL.md) | The workflow: score, replace each phrase with the fact, rescore |
| [`scripts/sincerely.py`](scripts/sincerely.py) | The scorer |
| [`scripts/humanize.py`](scripts/humanize.py) | The rewrite pass: removes filler, marks where facts go |
| [`scripts/tells.json`](scripts/tells.json) | The phrase list and per-mode rules; the single source of truth |
| [`references/why-each-tell.md`](references/why-each-tell.md) | What each habit signals and what to put in its place |
| [`web/`](web) | The browser version, same rules |
| [`examples/`](examples) | Weak and strong cover letter, post and email |
| [`tests/`](tests) | 30 unit tests |

## How it's tested

CI runs on Ubuntu and Windows, Python 3.11 and 3.13. Tests cover the six examples' scores and the specific habits each should trigger, phrase matching (longest match wins, word boundaries, curly apostrophes, line numbers, position order), each structural check in isolation, dash detection that ignores Markdown bullets, length scaling, the JSON data (no duplicate phrases, web copy identical to the script's), the CLI exit codes and stdin. The web page was run against the same six examples in a headless browser and produces the same scores and the same humanize results.

## Adding a tell

Put the phrase in the right category in `scripts/tells.json`, copy it to `web/tells.json`, run the tests. Pull requests welcome; the bar is "a reader who has seen a lot of generated text would notice this phrase."

## More from Murat Bekgi

- [resume-tailor](https://github.com/garag0l/resume-tailor): resume against a job post
- [palette-kit](https://github.com/garag0l/palette-kit): color palettes with contrast checks
- [readme-hero](https://github.com/garag0l/readme-hero): animated terminal for a README

I'm a penetration tester and write about security at [muratbekgi.com](https://muratbekgi.com).

## License

MIT. Built by [Murat Bekgi](https://muratbekgi.com).
