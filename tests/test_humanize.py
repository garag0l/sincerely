import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import humanize as H  # noqa: E402
import sincerely as S  # noqa: E402

EX = ROOT / "examples"


def read(n):
    return (EX / n).read_text(encoding="utf-8")


class HumanizeCase(unittest.TestCase):
    def test_weak_letter_structure(self):
        r = H.humanize(read("weak-letter.txt"))
        kinds = {e["kind"] for e in r["edits"]}
        self.assertTrue({"salutation", "opener", "closer", "dash", "drop", "specific"} <= kinds, kinds)
        self.assertIn(H.PROMPTS["salutation"], r["text"])
        self.assertIn(H.PROMPTS["opener"], r["text"])
        self.assertIn(H.PROMPTS["closer"], r["text"])
        self.assertNotIn("\u2014", r["text"])
        self.assertNotIn("Furthermore", r["text"])
        self.assertIn("[be specific: proven track record]", r["text"].replace("[be specific: track record of success]", "[be specific: proven track record]"))
        self.assertGreater(r["after"], r["before"] + 50)

    def test_blank_lines_survive(self):
        r = H.humanize(read("weak-letter.txt"))
        self.assertIn("\n\n", r["text"])
        self.assertTrue(r["text"].startswith(H.PROMPTS["salutation"] + "\n\n"))

    def test_never_adds_facts(self):
        """Nothing in the output that was not in the input except the bracketed prompts."""
        src = read("weak-email.txt")
        r = H.humanize(src, "email")
        import re
        stripped = re.sub(r"\[[^\]]*\]", "", r["text"])
        for w in set(re.findall(r"[A-Za-z]{4,}", stripped)):
            self.assertIn(w.lower(), src.lower(), w)

    def test_clean_text_untouched(self):
        src = read("strong-letter.txt")
        r = H.humanize(src)
        self.assertEqual(r["text"], src)
        self.assertEqual(r["edits"], [])

    def test_email_opener_past_greeting(self):
        r = H.humanize(read("weak-email.txt"), "email")
        self.assertIn("Hi Dana,", r["text"])
        self.assertIn(H.PROMPTS["opener"], r["text"])
        self.assertNotIn("finds you well", r["text"])

    def test_drop_recapitalises(self):
        r = H.humanize("We shipped it. Furthermore, it worked. Truly great.", "email")
        self.assertIn("We shipped it. It worked. Great.", r["text"])

    def test_after_score_counts_brackets_as_filled(self):
        r = H.humanize("I am a results-driven team player with a proven track record.", "linkedin")
        self.assertGreaterEqual(r["after"], S.score("I am a [fact] [fact] with a [fact].", "linkedin")["score"] - 1)


if __name__ == "__main__":
    unittest.main()
