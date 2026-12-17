"""Tests for hook_check.py: python3 -m unittest discover -s scripts"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hook_check as hc  # noqa: E402

SCRIPT = HERE / "hook_check.py"


def run(*args, stdin=None):
    return subprocess.run([sys.executable, str(SCRIPT), *args], input=stdin,
                          capture_output=True, text=True)


class AnalyseTests(unittest.TestCase):
    def test_short_plain_hook_has_no_flags(self):
        r = hc.analyse("If you lied to yourself about the gym again, here is how to fix it:")
        self.assertEqual(r["flags"], [])
        self.assertLessEqual(r["grade"], 6)

    def test_word_and_char_counts(self):
        r = hc.analyse("Most people quit the gym.")
        self.assertEqual(r["words"], 5)
        self.assertEqual(r["chars"], 25)

    def test_sharp_vs_round_numbers(self):
        r = hc.analyse("I tested 37 hooks in 10 days and grew 50%.")
        self.assertIn("37", r["sharp_numbers"])
        self.assertIn("10 days", r["round_numbers"])
        self.assertIn("50%", r["round_numbers"])

    def test_hedged_number_is_round(self):
        r = hc.analyse("I gained about 37 followers.")
        self.assertTrue(any("37" in x for x in r["round_numbers"]))
        self.assertEqual(r["sharp_numbers"], [])

    def test_small_numbers_are_not_round(self):
        r = hc.analyse("3 ways I write hooks.")
        self.assertEqual(r["round_numbers"], [])
        self.assertEqual(r["sharp_numbers"], ["3"])

    def test_comma_numbers(self):
        r = hc.analyse("We reached 1,000 users.")
        self.assertEqual(r["round_numbers"], ["1,000"])

    def test_long_words_flagged(self):
        r = hc.analyse("Fundamentally optimize your productivity methodology.")
        self.assertIn("methodology", r["long_words"])
        self.assertTrue(any(f.startswith("long words") for f in r["flags"]))

    def test_breath_flag(self):
        r = hc.analyse(" ".join(["word"] * 28))
        self.assertTrue(any("one breath" in f for f in r["flags"]))

    def test_too_long_flag(self):
        r = hc.analyse(" ".join(["word"] * 40))
        self.assertTrue(any(f.startswith("too long") for f in r["flags"]))
        self.assertFalse(any("one breath" in f for f in r["flags"]))

    def test_high_grade_flagged(self):
        r = hc.analyse("Systematically restructure organizational infrastructure comprehensively.")
        self.assertGreater(r["grade"], 6)
        self.assertTrue(any("above" in f for f in r["flags"]))

    def test_syllables(self):
        self.assertEqual(hc.syllables("hook"), 1)
        self.assertEqual(hc.syllables("reader"), 2)
        self.assertGreaterEqual(hc.syllables("methodology"), 4)

    def test_judge_questions_present(self):
        r = hc.analyse("A hook.")
        self.assertEqual(len(r["judge"]), 3)

    def test_empty_text(self):
        r = hc.analyse("")
        self.assertEqual(r["words"], 0)


class CliTests(unittest.TestCase):
    def test_single_argument(self):
        p = run("check", "Most people quit the gym.")
        self.assertEqual(p.returncode, 0)
        self.assertIn("#1 Most people quit the gym.", p.stdout)
        self.assertIn("Judge by hand", p.stdout)

    def test_file_one_per_line(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            f.write("First hook here.\n\nSecond hook here.\n")
        p = run("check", f.name)
        self.assertEqual(p.returncode, 0)
        self.assertIn("#1 First hook here.", p.stdout)
        self.assertIn("#2 Second hook here.", p.stdout)

    def test_stdin(self):
        p = run("check", "-", stdin="Alpha hook.\nBeta hook.\n")
        self.assertIn("#2 Beta hook.", p.stdout)

    def test_json(self):
        p = run("check", "One hook.", "Two hooks.", "--json")
        data = json.loads(p.stdout)
        self.assertEqual(len(data), 2)
        self.assertEqual(data[1]["hook"], "Two hooks.")

    def test_no_args_shows_usage(self):
        p = run()
        self.assertEqual(p.returncode, 2)
        self.assertIn("Usage", p.stdout)

    def test_help(self):
        p = run("--help")
        self.assertEqual(p.returncode, 0)

    def test_percent_kept_and_times_skipped(self):
        r = hc.analyse("I grew 50% and a client messaged at 9:04.")
        self.assertIn("50%", r["round_numbers"])
        self.assertEqual(r["sharp_numbers"], [])

    def test_hyphen_unit(self):
        r = hc.analyse("Here is the 20-minute routine and the 15-minute version.")
        self.assertEqual(r["round_numbers"], ["20-minute"])
        self.assertEqual(r["sharp_numbers"], ["15-minute"])

    def test_contraction_syllables(self):
        self.assertEqual(hc.syllables("here's"), 1)


if __name__ == "__main__":
    unittest.main()
