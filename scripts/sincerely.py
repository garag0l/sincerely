#!/usr/bin/env python3
"""Sincerely: does this text sound like AI wrote it? Score it in two seconds.

Offline, standard library only. Reads tells.json (the same list the web page uses), finds
the phrases and habits that mark generated text, applies the checks for the kind of text
you say it is, and gives a 0 to 100 score with every hit quoted and located.

    python3 sincerely.py letter.txt                       # cover letter (default mode)
    python3 sincerely.py post.txt --mode linkedin
    python3 sincerely.py draft.txt --mode email
    python3 sincerely.py README.md --mode readme
    python3 sincerely.py letter.txt --company "Acme"      # check the letter names the company
    cat letter.txt | python3 sincerely.py - --json

Exit 0 when the score is 70 or more, 1 below that, so it can gate a pipeline.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / "tells.json").read_text(encoding="utf-8"))
CATS = DATA["categories"]
WEIGHTS = DATA["weights"]
MODES = DATA["modes"]
PASS = 70

EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\U0001F1E6-\U0001F1FF]")
HASHTAG = re.compile(r"(?<!\w)#[A-Za-z]\w*")
SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z\"'(\[])")
WORD = re.compile(r"[A-Za-z][A-Za-z'’-]*")


def words(text: str) -> list[str]:
    return WORD.findall(text)


def sentences(text: str) -> list[str]:
    flat = re.sub(r"\s+", " ", text.strip())
    return [s for s in SENT_SPLIT.split(flat) if s.strip()]


def paragraphs(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"\n\s*\n", text.strip()) if p.strip()]


def _phrase_rx(phrase: str) -> re.Pattern:
    esc = re.escape(phrase).replace(r"\ ", r"\s+").replace("'", "['’]")
    return re.compile(r"(?<![\w-])" + esc + r"(?![\w-])", re.IGNORECASE)


RX = {cat: [(p, _phrase_rx(p)) for p in plist] for cat, plist in CATS.items()}


def _line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def find_phrases(text: str) -> list[dict]:
    hits = []
    taken: list[tuple[int, int]] = []
    # longest phrases first so "thank you for your time and consideration" wins over "thank you"
    order = sorted(((cat, p, rx) for cat, lst in RX.items() for p, rx in lst), key=lambda t: -len(t[1]))
    for cat, phrase, rx in order:
        for m in rx.finditer(text):
            span = (m.start(), m.end())
            if any(a <= span[0] < b or a < span[1] <= b for a, b in taken):
                continue
            taken.append(span)
            hits.append({"category": cat, "phrase": phrase, "text": m.group(0), "line": _line_of(text, m.start()), "pos": m.start(), "weight": WEIGHTS[cat]})
    hits.sort(key=lambda h: h["pos"])
    return hits


GREETING = re.compile(r"^(subject\s*:.*|(hi|hello|hey|dear|good (morning|afternoon|evening))\b[^\n]*[,:!]?\s*)$", re.IGNORECASE)


def _strip_preamble(text: str) -> str:
    """Drop a Subject: line, a greeting line, and leading emoji so the opener check sees the first real sentence."""
    lines = text.strip().splitlines()
    while lines and (not lines[0].strip() or GREETING.match(lines[0].strip())):
        lines.pop(0)
    body = "\n".join(lines)
    return EMOJI.sub("", body).lstrip(" \t\ufe0f")


def structural_checks(text: str, mode: str, company: str | None) -> list[dict]:
    """Habits of generated text that are not single phrases. Each returns a penalty."""
    cfg = MODES[mode]
    issues = []
    if mode == "readme":
        text = re.sub(r"```.*?```", "```\n```", text, flags=re.S)  # code is not prose
    w = words(text)
    n = len(w)
    sents = sentences(text)
    paras = paragraphs(text)
    low = text.lower()

    # length
    if n < cfg["min_words"]:
        issues.append({"check": "length", "detail": f"{n} words; a {cfg['label']} usually needs at least {cfg['min_words']}", "penalty": 6})
    elif n > cfg["max_words"]:
        issues.append({"check": "length", "detail": f"{n} words; a {cfg['label']} over {cfg['max_words']} rarely gets read to the end", "penalty": 6})

    # dashes
    em = text.count(DATA["structural"]["em_dash"]) + text.count(DATA["structural"]["en_dash"]) + len(re.findall(r"(?<=\S) --? (?=\S)", text))
    if em:
        issues.append({"check": "dashes", "detail": f"{em} em/en dash{'es' if em > 1 else ''} used as punctuation; the single strongest tell of 2025-era generated text", "penalty": min(15, 5 * em)})

    # opener
    body = _strip_preamble(text)
    bsents = sentences(body)
    first = (paragraphs(body) or [body])[0].lower()
    first_sent = bsents[0].lower() if bsents else body.lower()
    for op in cfg.get("openers", []):
        if first_sent.startswith(op) or first.startswith(op) or (mode == "cover-letter" and op in first_sent):
            issues.append({"check": "opener", "detail": f"opens with \"{op}\", the same first line as thousands of others", "penalty": 10})
            break

    # salutation (cover letter)
    for sal in cfg.get("salutations", []):
        if sal in low[:200]:
            issues.append({"check": "salutation", "detail": f"\"{sal}\" says you did not find out who reads this", "penalty": 6})
            break

    # closer
    last = " ".join(paras[-2:]).lower() if paras else low
    for cl in cfg.get("closers", []):
        if cl in last:
            issues.append({"check": "closer", "detail": f"ends on \"{cl}\"; stock closers read as a template", "penalty": 6})
            break

    # rule of three: "X, Y, and Z" lists in most sentences
    triads = sum(1 for s in sents if re.search(r"\w+, \w+,? and \w+", s))
    if sents and triads >= 3 and triads / len(sents) > 0.4:
        issues.append({"check": "rule of three", "detail": f"{triads} of {len(sents)} sentences list exactly three things", "penalty": 6})

    # uniform sentence length
    if len(sents) >= 6:
        lens = [len(words(s)) for s in sents]
        mean = sum(lens) / len(lens)
        var = sum((l - mean) ** 2 for l in lens) / len(lens)
        if mean > 12 and var ** 0.5 < 4:
            issues.append({"check": "rhythm", "detail": f"sentences all run {int(mean)} words, give or take {int(var ** 0.5)}; people vary more", "penalty": 6})

    # "I" density and I-openers
    if mode in ("cover-letter", "email", "linkedin") and sents:
        i_open = sum(1 for s in sents if re.match(r"^(i|i'm|i’m|i've|i’ve|my)\b", s.strip(), re.IGNORECASE))
        ratio = i_open / len(sents)
        if ratio > cfg.get("i_opener_max_ratio", 0.7) and len(sents) >= 4:
            issues.append({"check": "I-openers", "detail": f"{i_open} of {len(sents)} sentences start with I/my; the reader hears about you, not about them", "penalty": 8})

    # company mention (cover letter)
    if mode == "cover-letter" and cfg.get("require_company"):
        if company:
            if company.lower() not in low:
                issues.append({"check": "company", "detail": f"never names {company}; this letter could go to anyone", "penalty": 12})
        elif re.search(r"\byour (company|organization|organisation|team|firm)\b", low) and not re.search(r"\bat [A-Z][\w&.-]+", text):
            issues.append({"check": "company", "detail": "says \"your company\" and names no employer; this letter could go to anyone", "penalty": 10})

    # specifics: numbers and proper nouns
    if mode in ("cover-letter", "linkedin"):
        nums = len(re.findall(r"\b\d[\d,.%]*\b", text))
        if n > 100 and nums == 0:
            issues.append({"check": "specifics", "detail": "no numbers anywhere; nothing here is measurable", "penalty": 6})

    # LinkedIn habits
    if mode == "linkedin":
        tags = HASHTAG.findall(text)
        if len(tags) > cfg["max_hashtags"]:
            issues.append({"check": "hashtags", "detail": f"{len(tags)} hashtags; more than {cfg['max_hashtags']} reads as reach-farming", "penalty": 5})
        em_count = len(EMOJI.findall(text))
        if em_count > cfg["max_emoji"]:
            issues.append({"check": "emoji", "detail": f"{em_count} emoji; bullets made of rockets are a template", "penalty": 5})
        if len(paras) >= 5:
            one_liners = sum(1 for p in paras if len(sentences(p)) <= 1)
            if one_liners / len(paras) >= cfg["max_one_line_paragraph_ratio"]:
                issues.append({"check": "broetry", "detail": f"{one_liners} of {len(paras)} paragraphs are one line; the one-sentence-per-line format is the format of engagement bait", "penalty": 8})

    # Email habits
    if mode == "email" and cfg.get("require_ask"):
        if "?" not in text and not re.search(r"\b(could you|can you|would you|please|let me know|send|confirm|reply)\b", low):
            issues.append({"check": "ask", "detail": "no question and no request; the reader cannot tell what you want", "penalty": 8})

    # README habits
    if mode == "readme":
        if cfg.get("require_install") and not re.search(r"(?im)^#+\s*(install|installation|getting started|setup|quick ?start)", text):
            issues.append({"check": "install", "detail": "no Install or Getting started section", "penalty": 8})
        if cfg.get("require_usage") and not re.search(r"(?im)^#+\s*(usage|example|examples|how to use|quick ?start)", text) and "```" not in text:
            issues.append({"check": "usage", "detail": "no Usage section and no code block; show the thing being used", "penalty": 8})
        badges = len(re.findall(r"!\[[^\]]*\]\(https?://img\.shields\.io", text))
        if badges > cfg["max_badges"]:
            issues.append({"check": "badges", "detail": f"{badges} shields badges; past {cfg['max_badges']} they are wallpaper", "penalty": 4})
        emoji_heads = sum(1 for ln in text.splitlines() if ln.startswith("#") and EMOJI.search(ln))
        if emoji_heads > cfg["max_emoji_headings"]:
            issues.append({"check": "emoji headings", "detail": f"{emoji_heads} headings start with an emoji", "penalty": 4})
        if re.search(r"(?i)\b(features|key features)\b", text) and len(re.findall(r"(?m)^\s*[-*]\s+\*\*", text)) >= 6:
            issues.append({"check": "feature wall", "detail": "a bold-lead bullet wall under Features; say what it does in a sentence instead", "penalty": 5})
    return issues


def score(text: str, mode: str = "cover-letter", company: str | None = None) -> dict:
    if mode not in MODES:
        raise ValueError(f"unknown mode {mode}; one of {', '.join(MODES)}")
    hits = find_phrases(text)
    issues = structural_checks(text, mode, company)
    n = max(1, len(words(text)))
    phrase_pen = sum(h["weight"] for h in hits)
    # normalise to length: 3 tells in 80 words is a pattern, 3 in 1000 is noise
    if n > 250:
        phrase_pen = phrase_pen * (250 / n)
    elif n < 150:
        phrase_pen = phrase_pen * min(2.0, 150 / n)
    struct_pen = sum(i["penalty"] for i in issues)
    total = min(100, phrase_pen + struct_pen)
    s = int(round(100 - total))
    by_cat: dict[str, int] = {}
    for h in hits:
        by_cat[h["category"]] = by_cat.get(h["category"], 0) + 1
    if s >= 90:
        verdict = "sounds like a person"
    elif s >= PASS:
        verdict = "mostly human, a few tells"
    elif s >= 40:
        verdict = "reads as generated; rewrite the flagged lines"
    else:
        verdict = "this is a template; start over from what actually happened"
    return {
        "mode": mode, "label": MODES[mode]["label"], "words": len(words(text)), "sentences": len(sentences(text)),
        "score": s, "verdict": verdict, "pass": s >= PASS,
        "phrases": hits, "phrases_by_category": by_cat, "issues": issues,
    }


def render(rep: dict) -> str:
    out = [f"Sincerely  {rep['label']}  {rep['words']} words, {rep['sentences']} sentences", ""]
    out.append(f"score {rep['score']}/100  {rep['verdict']}")
    out.append("")
    if rep["issues"]:
        out.append("Habits")
        for i in rep["issues"]:
            out.append(f"  -{i['penalty']:<3} {i['check']:<14} {i['detail']}")
        out.append("")
    if rep["phrases"]:
        out.append(f"Phrases ({len(rep['phrases'])})")
        for h in rep["phrases"]:
            out.append(f"  -{h['weight']:<3} line {h['line']:<4} {h['category']:<13} \"{h['text']}\"")
        out.append("")
    if not rep["issues"] and not rep["phrases"]:
        out.append("Nothing flagged. If a person reads it and believes you wrote it, you are done.")
        out.append("")
    if rep["phrases"] or rep["issues"]:
        out.append("Fix: for each flagged line, say the specific thing that happened instead of the phrase that stands in for it.")
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Does this text sound like AI wrote it?")
    ap.add_argument("file", help="text file, or - for stdin")
    ap.add_argument("--mode", default="cover-letter", choices=sorted(MODES), help="what kind of text this is")
    ap.add_argument("--company", default=None, help="cover letter: the employer's name, to check it is used")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    text = sys.stdin.read() if args.file == "-" else Path(args.file).read_text(encoding="utf-8", errors="replace")
    rep = score(text, args.mode, args.company)
    sys.stdout.write(json.dumps(rep, indent=2, ensure_ascii=False) + "\n" if args.json else render(rep))
    return 0 if rep["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
