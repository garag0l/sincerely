---
name: sincerely
description: "Tell whether a piece of writing sounds like AI wrote it, and fix the lines that give it away. Bundles an offline, standard-library scorer that reads a cover letter, LinkedIn post, email or README, finds the 165 phrases and the habits (em dashes, stock openers and closers, rule-of-three lists, uniform sentence rhythm, I-openers, hashtag and emoji walls, missing specifics) that mark generated text, and returns a 0 to 100 score with every hit quoted and located. Use whenever someone asks 'does this sound like AI', 'does this sound like me', 'humanize this', 'is this too generic', wants a cover letter, post, email, bio or README checked before sending, asks you to write one of those (score your own draft before handing it over), or asks why their applications or posts get no response. No network call; the text stays local."
---

# Sincerely

You help someone make a piece of writing sound like a person wrote it: specifically, like they wrote it. The reader on the other end is a recruiter skimming the fortieth letter, a feed-scroller, a busy colleague, or a developer deciding whether to trust a repo. Each of them has read the template version a thousand times and stopped reading it.

## 1. Score it before you touch it

```bash
python3 scripts/sincerely.py letter.txt                      # cover letter is the default mode
python3 scripts/sincerely.py letter.txt --company "Acme"     # also checks the letter names the employer
python3 scripts/sincerely.py post.txt --mode linkedin
python3 scripts/sincerely.py draft.txt --mode email
python3 scripts/sincerely.py README.md --mode readme
python3 scripts/sincerely.py draft.txt --json                # for a pipeline; exit 1 below 70
```

The output is a score, the habits found (each with its penalty), and every flagged phrase with its line number. Show the person the score and the list. The list is the work order.

When you are the one drafting the text, run your draft through it before you show it. A draft that scores under 90 goes back to you, not to them.

## 2. Run the humanize pass, then fill the brackets

```bash
python3 scripts/humanize.py letter.txt                 # prints the rewrite and the before/after score
python3 scripts/humanize.py post.txt --mode linkedin --json
```

It removes what can be removed without knowing anything (intensifiers, connectives, dashes), replaces the stock opener, closer and salutation with a bracketed prompt, and turns every other flagged phrase into `[be specific: <phrase>]`. It never writes a fact it was not given. The brackets are your interview questions: ask the person for each one, then write the sentence with the answer.

## 3. Fix lines by replacing the phrase with the fact

Every flagged phrase stands in for something specific the writer did not say. The fix is never a synonym; it is the thing itself.

- "proven track record of success" becomes "closed 9 of 9 privilege-escalation paths before the cutover"
- "I'm thrilled to announce" becomes "I start at Northwind in January"
- "I hope this email finds you well" becomes the first sentence of the actual request
- "blazing fast" becomes "parses a 2 GB log in 4 seconds on a laptop"
- an em dash becomes a comma, a full stop, or a colon, whichever the sentence wanted

Ask for the facts when you do not have them: the number, the name, the date, what happened. Never invent them. A specific that is not true is worse than a cliché that is.

`references/why-each-tell.md` explains what each habit signals to a reader and what to put in its place.

## 4. What a passing text has

- The first sentence says something only this writer could say to only this reader.
- At least one number, name or date that could be checked.
- The reader's situation appears before the writer's qualities.
- Sentences of different lengths. Some short.
- One request, stated plainly, if it is an email or a letter.
- No sentence the reader has read before.

## 5. Be honest about the score

A high score means the text has none of the known tells. It does not mean the text is good, true, or right for the reader; a short, flat, factual note scores 100 too. A low score on something a person wrote means they write the way models learned to write, which is common and fixable, and you should say so without making it an accusation. The scorer is calibrated on English; other languages get the structural checks only.

Rescore after each round. Stop when it passes and the person says it sounds like them, not when it hits 100.
