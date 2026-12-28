# Why each tell costs points, and what goes in its place

The scorer's phrase list lives in `scripts/tells.json` in seven categories. The web page reads the same file. Weights: tells, hype and stock phrases cost 3 each; clichés and patterns 2; connectives and intensifiers 1. Short texts are scaled up (3 tells in 80 words is a pattern), long ones down.

## Phrase categories

| Category | Examples | What the reader hears | Put instead |
|---|---|---|---|
| tell | delve, tapestry, landscape, robust, seamless, meticulous, comprehensive, journey, pivotal | "a model wrote this"; these words spiked in 2023 text and never came back down | the plain word, or nothing |
| hype | game-changer, cutting-edge, blazing fast, enterprise-grade, unlock, empower, supercharge | a claim with no evidence attached | the measurement or the thing it replaced |
| stock phrase | I hope this email finds you well, I am writing to express, thank you for your time and consideration, thrilled to announce | a template; the reader skips to the next paragraph | the first real sentence |
| cliché | proven track record, team player, hit the ground running, think outside the box, best practices | job-ad language reflected back | what you did, with a number |
| pattern | not only X but Y, whether you're X or Y, more than just, stands as, the power of | the rhetorical shapes models reach for | one clause, one claim |
| connective | furthermore, moreover, additionally, in conclusion, ultimately | padding between ideas that did not need a bridge | a full stop |
| intensifier | truly, genuinely, incredibly, absolutely, extremely | the writer does not trust the noun | drop it |

## Habits

**Dashes.** Em and en dashes used as punctuation, and ` -- ` or ` - ` between clauses. The strongest single tell since 2024; models use them several times per paragraph, most people almost never. Up to 15 points. Replace each with a comma, a colon or a full stop.

**Opener.** The first sentence (after a Subject line, a greeting and any leading emoji) matches a stock opener for the mode: "I am writing to", "I'm thrilled to announce", "I hope this email finds you well", "Welcome to". 10 points. The first sentence is the only one guaranteed to be read; spend it on the one thing only you can say to this reader.

**Salutation** (cover letter). "Dear Hiring Manager", "To whom it may concern". 6 points. Find the name; it is usually on the posting, the team page or LinkedIn.

**Closer.** Last two paragraphs contain a stock sign-off line. 6 points. End on the request or the next step.

**Company** (cover letter). With `--company`, the name never appears; without it, "your company" appears and no "at Name" does. 10 to 12 points. A letter that could go to anyone goes to no one.

**Specifics** (cover letter, LinkedIn). Over 100 words and not a single number. 6 points. Dates, counts, percentages, durations.

**I-openers.** More than 60 percent (cover letter) or 70 percent (email, post) of sentences start with I or my. 8 points. Put the reader's problem in the subject position.

**Rule of three.** Three or more sentences list exactly three things and they are over 40 percent of all sentences. 6 points. Models love triads; cut the weakest item or add a fourth.

**Rhythm.** Six or more sentences, mean length over 12 words, standard deviation under 4. 6 points. Write one five-word sentence.

**Length.** Under or over the range for the mode (cover letter 150 to 400, post 40 to 300, email 20 to 250, README 60 to 1500). 6 points.

**LinkedIn:** more than 3 hashtags (5), more than 3 emoji (5), 70 percent or more of paragraphs one line long, "broetry" (8), engagement-bait closers (6).

**Email:** no question and no request verb; the reader cannot tell what you want (8).

**README:** no Install or Getting started heading (8); no Usage heading and no code block (8); more than 6 shields badges (4); emoji in headings (4); a Features section built from six or more bold-lead bullets (5).

## Score bands

90 to 100: sounds like a person. 70 to 89: mostly human, a few tells; passes. 40 to 69: reads as generated; rewrite the flagged lines. Under 40: a template; start again from what actually happened.

## Adding a phrase

Add it to the right category in `scripts/tells.json`, copy the file to `web/tells.json`, and run the tests. The test suite rejects duplicates across categories and a web copy that drifts from the script's.
