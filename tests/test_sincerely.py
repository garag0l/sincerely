import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import sincerely as S  # noqa: E402

EX = ROOT / "examples"


def read(name):
    return (EX / name).read_text(encoding="utf-8")


class ExamplesCase(unittest.TestCase):
    def test_weak_letter_fails_hard(self):
        r = S.score(read("weak-letter.txt"))
        self.assertLess(r["score"], 20)
        self.assertFalse(r["pass"])
        checks = {i["check"] for i in r["issues"]}
        self.assertTrue({"opener", "salutation", "closer", "company", "dashes"} <= checks, checks)

    def test_strong_letter_passes_clean(self):
        r = S.score(read("strong-letter.txt"), company="Northwind")
        self.assertEqual(r["score"], 100)
        self.assertEqual(r["issues"], [])
        self.assertEqual(r["phrases"], [])

    def test_company_missing_is_flagged(self):
        r = S.score(read("strong-letter.txt"), company="Globex")
        self.assertTrue(any(i["check"] == "company" and "Globex" in i["detail"] for i in r["issues"]))

    def test_weak_post(self):
        r = S.score(read("weak-post.txt"), mode="linkedin")
        self.assertLess(r["score"], 30)
        checks = {i["check"] for i in r["issues"]}
        self.assertTrue({"opener", "hashtags", "emoji", "broetry", "closer"} <= checks, checks)

    def test_strong_post(self):
        r = S.score(read("strong-post.txt"), mode="linkedin")
        self.assertGreaterEqual(r["score"], 90)

    def test_weak_email_opener_seen_past_subject_and_greeting(self):
        r = S.score(read("weak-email.txt"), mode="email")
        self.assertLess(r["score"], S.PASS)
        self.assertTrue(any(i["check"] == "opener" and "finds you well" in i["detail"] for i in r["issues"]))

    def test_strong_email(self):
        r = S.score(read("strong-email.txt"), mode="email")
        self.assertEqual(r["score"], 100)


class PhraseCase(unittest.TestCase):
    def test_longest_phrase_wins_no_double_count(self):
        hits = S.find_phrases("Thank you for your time and consideration.")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["phrase"], "thank you for your time and consideration")

    def test_word_boundaries(self):
        self.assertEqual(S.find_phrases("The landscaper arrived."), [])
        self.assertEqual(S.find_phrases("We robustly tested it."), [])
        self.assertEqual(len(S.find_phrases("A robust test.")), 1)

    def test_curly_apostrophe(self):
        self.assertEqual(len(S.find_phrases("Here’s the thing.")), 1)

    def test_case_insensitive_and_line_numbers(self):
        hits = S.find_phrases("fine\nfine\nDELVE into it")
        self.assertEqual(hits[0]["line"], 3)

    def test_ordered_by_position(self):
        hits = S.find_phrases("leverage it, then delve, then a robust end")
        self.assertEqual([h["phrase"] for h in hits], ["leverage", "delve", "robust"])


class StructureCase(unittest.TestCase):
    def test_dash_counts_punctuation_not_bullets(self):
        text = "- first bullet\n- second bullet\n- third bullet\n" + "Plain words here. " * 30
        issues = S.structural_checks(text, "readme", None)
        self.assertFalse(any(i["check"] == "dashes" for i in issues))
        issues = S.structural_checks("A thing — another thing. " + "Plain words here. " * 30, "readme", None)
        self.assertTrue(any(i["check"] == "dashes" for i in issues))
        issues = S.structural_checks("A thing -- another thing. " + "Plain words here. " * 30, "readme", None)
        self.assertTrue(any(i["check"] == "dashes" for i in issues))

    def test_rule_of_three(self):
        text = " ".join(["We ship fast, safe, and cheap."] * 5)
        self.assertTrue(any(i["check"] == "rule of three" for i in S.structural_checks(text, "linkedin", None)))

    def test_i_openers(self):
        text = "Dear Ann,\n\n" + " ".join(["I did a thing that mattered to the team that year."] * 6) + "\n\nJordan"
        self.assertTrue(any(i["check"] == "I-openers" for i in S.structural_checks(text, "cover-letter", None)))

    def test_readme_missing_sections(self):
        text = "# tool\n\nIt does a thing. " * 20
        checks = {i["check"] for i in S.structural_checks(text, "readme", None)}
        self.assertTrue({"install", "usage"} <= checks)

    def test_readme_with_sections_clean(self):
        text = "# tool\n\nIt does a thing.\n\n## Install\n\n```\npip install tool\n```\n\n## Usage\n\n```\ntool run\n```\n" + "More words about it. " * 25
        checks = {i["check"] for i in S.structural_checks(text, "readme", None)}
        self.assertFalse({"install", "usage"} & checks)

    def test_email_without_ask(self):
        text = "Hi Sam,\n\nThe project went fine this month and the team did good work on the rollout and nothing broke.\n\nJordan"
        self.assertTrue(any(i["check"] == "ask" for i in S.structural_checks(text, "email", None)))

    def test_length_scaling_short_text_hits_harder(self):
        short = "We leverage robust, seamless solutions."
        long = short + " " + ("Ordinary sentence about the work we did. " * 60)
        self.assertLess(S.score(short, "email")["score"], S.score(long, "email")["score"])

    def test_unknown_mode(self):
        with self.assertRaises(ValueError):
            S.score("x", mode="haiku")


class DataCase(unittest.TestCase):
    def test_json_shared_with_web_is_valid_and_deduped(self):
        d = json.loads((ROOT / "scripts" / "tells.json").read_text(encoding="utf-8"))
        allp = [p for v in d["categories"].values() for p in v]
        self.assertEqual(len(allp), len(set(allp)), "duplicate phrase across categories")
        self.assertEqual(set(d["weights"]), set(d["categories"]))
        self.assertTrue((ROOT / "web" / "tells.json").read_bytes() == (ROOT / "scripts" / "tells.json").read_bytes(),
                        "web/tells.json must be a copy of scripts/tells.json")


class CLICase(unittest.TestCase):
    def test_exit_codes_and_json(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "sincerely.py"), str(EX / "weak-letter.txt"), "--json"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertLess(json.loads(r.stdout)["score"], 20)
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "sincerely.py"), str(EX / "strong-letter.txt")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)

    def test_stdin(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "sincerely.py"), "-", "--mode", "email"],
                           input="Dana, can you send the doc by Friday? Jordan", capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)


if __name__ == "__main__":
    unittest.main()
