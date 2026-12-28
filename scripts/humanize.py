#!/usr/bin/env python3
"""Rule-based humanize pass for Sincerely. Removes what can be removed and marks what needs a fact.

It never invents content. Intensifiers and connectives go; em dashes become commas or full
stops; stock openers, closers and salutations are replaced with a bracketed prompt; every
other flagged phrase becomes [be specific: <phrase>] so the writer puts the real thing there.

    python3 humanize.py letter.txt                 # prints the rewritten text, then the before/after scores
    python3 humanize.py post.txt --mode linkedin
    python3 humanize.py letter.txt --json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sincerely as S  # noqa: E402

DROP = {"intensifier", "connective"}
PROMPTS = {
    "opener": "[Open with the one thing only you can say to this reader.]",
    "closer": "[End on the next step: a date, a question, or what you will send.]",
    "salutation": "[Dear <the name of the person who reads this>,]",
}


def _cap(s: str) -> str:
    return s[:1].upper() + s[1:] if s else s


def humanize(text: str, mode: str = "cover-letter") -> dict:
    edits = []
    out = text

    # 1. dashes used as punctuation
    def dash(m):
        edits.append({"kind": "dash", "from": m.group(0).strip(), "to": ","})
        return ", "
    out = re.sub(r"\s*[\u2014\u2013]\s*", dash, out)
    out = re.sub(r"(?<=\S) --? (?=\S)", dash, out)

    cfg = S.MODES[mode]

    # 3. salutation
    for sal in cfg.get("salutations", []):
        m = re.search(r"(?im)^[ \t]*" + re.escape(sal) + r"[,:]?[ \t]*$", out)
        if m:
            edits.append({"kind": "salutation", "from": m.group(0).strip(), "to": PROMPTS["salutation"]})
            out = out[: m.start()] + PROMPTS["salutation"] + out[m.end():]
            break

    # 4. opener and closer sentences
    def replace_sentence(block: str, phrases: list[str], key: str, first: bool) -> str:
        sents = re.split(r"(?<=[.!?])\s+", block.strip())
        idx = range(len(sents)) if first else range(len(sents) - 1, -1, -1)
        for i in idx:
            low = sents[i].lower()
            if any(p in low for p in phrases):
                edits.append({"kind": key, "from": sents[i], "to": PROMPTS[key]})
                sents[i] = PROMPTS[key]
                return " ".join(sents)
        return block  # untouched, newlines and all

    paras = re.split(r"(\n\s*\n)", out)
    body_idx = [i for i in range(0, len(paras), 2) if paras[i].strip() and not S.GREETING.match(paras[i].strip()) and not paras[i].strip().startswith("[Dear")]
    if body_idx and cfg.get("openers"):
        i = body_idx[0]
        paras[i] = replace_sentence(paras[i], cfg["openers"], "opener", True)
    if cfg.get("closers") and len(body_idx) >= 1:
        for i in body_idx[::-1][:2]:
            n = len(edits)
            paras[i] = replace_sentence(paras[i], cfg["closers"], "closer", False)
            if len(edits) > n:
                break
    out = "".join(paras)

    # 2. phrases, longest first, positions re-scanned each time so offsets stay right
    for h in sorted(S.find_phrases(out), key=lambda x: -len(x["phrase"])):
        rx = S._phrase_rx(h["phrase"])
        if h["category"] in DROP:
            # drop the word and one adjacent space; fix capitalisation if it opened a sentence
            def drop(m, _p=h["phrase"]):
                edits.append({"kind": "drop", "from": m.group(0), "to": ""})
                return ""
            out = re.sub(rx.pattern + r"[,]?\s*", drop, out, flags=re.IGNORECASE)
            out = re.sub(r"(^|[.!?]\s+)([a-z])", lambda m: m.group(1) + m.group(2).upper(), out)
        else:
            def mark(m, _p=h["phrase"]):
                edits.append({"kind": "specific", "from": m.group(0), "to": f"[be specific: {m.group(0)}]"})
                return f"[be specific: {m.group(0)}]"
            out = rx.sub(mark, out)

    # 5. tidy
    out = re.sub(r"[ \t]{2,}", " ", out)
    out = re.sub(r" ,", ",", out)
    out = re.sub(r",\s*,", ",", out)
    out = re.sub(r"\(\s*\)", "", out)
    before = S.score(text, mode)
    # score the result as the writer will have it once the brackets are filled: without the quoted phrase
    after = S.score(re.sub(r"\[be specific: [^\]]*\]", "[fact]", out), mode)
    return {"mode": mode, "text": out, "edits": edits, "before": before["score"], "after": after["score"],
            "remaining": [h["text"] for h in after["phrases"]], "remaining_issues": [i["check"] for i in after["issues"]]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Humanize: remove the filler, mark where a fact goes.")
    ap.add_argument("file", help="text file, or - for stdin")
    ap.add_argument("--mode", default="cover-letter", choices=sorted(S.MODES))
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    text = sys.stdin.read() if a.file == "-" else Path(a.file).read_text(encoding="utf-8", errors="replace")
    r = humanize(text, a.mode)
    if a.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
    else:
        print(r["text"].rstrip("\n"))
        print("\n" + "-" * 60)
        print(f"score {r['before']} -> {r['after']}  ({len(r['edits'])} edits; {sum(1 for e in r['edits'] if e['kind']=='specific')} places need a fact)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
