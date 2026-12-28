#!/usr/bin/env python3
"""Regenerate docs/demo.svg from a real run on examples/weak-letter.txt."""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from anim_terminal import build_svg  # noqa: E402

RED, YEL, CYAN, MUTED, GREEN = "#ff7b72", "#e3b341", "#79c0ff", "#8b949e", "#56d364"


def colour(ln):
    if ln.startswith("score"):
        return [(ln[:12], RED), (ln[12:], None)]
    if ln in ("Habits",) or ln.startswith("Phrases ("):
        return [(ln, CYAN)]
    if ln.startswith("  -"):
        p, rest = ln[:7], ln[7:]
        if '"' in rest:
            a, b = rest.split('"', 1)
            return [(p, RED), (a, MUTED), ('"' + b, YEL)]
        return [(p, RED), (rest, None)]
    if ln.startswith("Fix:"):
        return [(ln, GREEN)]
    return [(ln, None)]


def main():
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "sincerely.py"), str(ROOT / "examples" / "weak-letter.txt")],
                       capture_output=True, text=True)
    lines = r.stdout.rstrip("\n").split("\n")
    # keep habits and the first 12 phrases
    out, n = [], 0
    for ln in lines:
        if ln.startswith("  -") and ln.split()[2] == "line":
            n += 1
            if n > 12:
                if n == 13:
                    out.append("  ... 19 more")
                continue
        out.append(ln)
    rows = [([("$ python3 scripts/sincerely.py examples/weak-letter.txt", None)], True)] + [(colour(l), False) for l in out]
    (HERE / "demo.svg").write_text(build_svg(rows, "sincerely.py scoring a template cover letter 0 out of 100 and listing every tell", cycle=11.0), encoding="utf-8")
    print("wrote docs/demo.svg", len(rows), "rows")


if __name__ == "__main__":
    main()
