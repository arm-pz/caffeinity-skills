#!/usr/bin/env python3
"""Tests for board_check.py. Run: python3 -m unittest discover -s scripts -p 'test_*.py'"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "board_check.py"
sys.path.insert(0, str(HERE))
import board_check  # noqa: E402

SEAT_HEADS = [
    "Risk (Munger, simulated)",
    "Math & Offers (Hormozi, simulated)",
    "Attention (MrBeast, simulated)",
    "Speed (Musk, simulated)",
    "Taste & Simplicity (Jobs, simulated)",
]
CHALLENGE = {
    0: "Attention",
    1: "Speed",
    2: "Risk",
    3: "Taste",
    4: "Math",
}


def good_report():
    lines = [
        "# Board Resolution",
        "**Mode:** Executive Session",
        "**Independence:** single-thread simulation",
        "**Neutral brief:** Option A is a $29 monthly plan. Option B is a $199 lifetime deal. 40 trial users so far.",
        "",
        "## Round 1",
    ]
    for h in SEAT_HEADS:
        lines += ["### " + h, "The lifetime deal trades future cash for cash today. Monthly keeps revenue recurring. I lean to Option A.", ""]
    lines += ["## Round 2"]
    for i, h in enumerate(SEAT_HEADS):
        lines += ["### " + h, "I challenge " + CHALLENGE[i] + " on its assumption about retention. The given 40 trials do not show renewal. I hold my vote for Option A.", ""]
    lines += [
        "## Chair's Board Resolution",
        "### Final Vote Tally",
        "- Risk: Option A",
        "- Math & Offers: Option A",
        "- Attention: Option B",
        "- Speed: Option A",
        "- Taste & Simplicity: Option A",
        "Totals: Option A 4, Option B 1.",
        "",
        "### Winning Plan",
        "Launch Option A at $29 monthly and revisit a lifetime tier after three renewal cycles.",
        "",
        "### Three Biggest Failure Modes",
        "1. Trial users do not convert at $29.",
        "2. Monthly churn hides weak retention.",
        "3. Competitors undercut the price.",
        "",
        "### Dissenting Opinions",
        "Attention voted Option B: a lifetime deal is easier to package and share.",
        "",
        "### Assumptions Requiring Grounding",
        "- Unverified: expected monthly churn. Check after the first renewal cycle.",
        "- Given: 40 trial users.",
        "",
        "### Single Next Action",
        "Offer the $29 plan to the 40 trial users this week and record conversions.",
        "",
    ]
    return "\n".join(lines)


class ResolutionTests(unittest.TestCase):
    def test_good_report_passes(self):
        fails, warns = board_check.check_resolution(good_report())
        self.assertEqual(fails, [])
        self.assertEqual(warns, [])

    def test_parallel_label_ok(self):
        text = good_report().replace("single-thread simulation", "parallel subagents")
        self.assertEqual(board_check.check_resolution(text)[0], [])

    def test_missing_independence(self):
        text = good_report().replace("**Independence:** single-thread simulation\n", "")
        fails, _ = board_check.check_resolution(text)
        self.assertTrue(any("Independence" in f for f in fails))

    def test_vague_independence(self):
        text = good_report().replace("single-thread simulation", "done")
        fails, _ = board_check.check_resolution(text)
        self.assertTrue(any("Independence" in f for f in fails))

    def test_missing_seat_round1(self):
        text = good_report().replace("### Speed (Musk, simulated)\nThe lifetime", "### Other\nThe lifetime", 1)
        fails, _ = board_check.check_resolution(text)
        self.assertIn("Round 1: Speed seat is missing", fails)

    def test_missing_round2(self):
        text = good_report().replace("## Round 2", "## Debate")
        fails, _ = board_check.check_resolution(text)
        self.assertIn("missing '## Round 2' section", fails)

    def test_round2_without_challenge(self):
        text = good_report().replace("I challenge Attention on its assumption", "I stand by my view on its assumption")
        fails, _ = board_check.check_resolution(text)
        self.assertIn("Round 2: Risk does not challenge another seat by name", fails)

    def test_seat_challenging_only_itself_fails(self):
        text = good_report().replace("I challenge Attention on", "I challenge Risk on")
        fails, _ = board_check.check_resolution(text)
        self.assertIn("Round 2: Risk does not challenge another seat by name", fails)

    def test_missing_chair_section(self):
        text = good_report().replace("### Dissenting Opinions", "### Notes")
        fails, _ = board_check.check_resolution(text)
        self.assertTrue(any("Dissenting Opinions" in f for f in fails))

    def test_empty_chair_section(self):
        text = good_report().replace("Launch Option A at $29 monthly and revisit a lifetime tier after three renewal cycles.\n", "")
        fails, _ = board_check.check_resolution(text)
        self.assertTrue(any("'Winning Plan' is empty" in f for f in fails))

    def test_two_failure_modes(self):
        text = good_report().replace("3. Competitors undercut the price.\n", "")
        fails, _ = board_check.check_resolution(text)
        self.assertTrue(any("lists 2 items" in f for f in fails))

    def test_four_failure_modes(self):
        text = good_report().replace("3. Competitors undercut the price.\n", "3. Competitors undercut the price.\n4. Support load grows.\n")
        fails, _ = board_check.check_resolution(text)
        self.assertTrue(any("lists 4 items" in f for f in fails))

    def test_multiple_next_actions(self):
        text = good_report().replace(
            "Offer the $29 plan to the 40 trial users this week and record conversions.",
            "1. Offer the $29 plan.\n2. Email past customers.",
        )
        fails, _ = board_check.check_resolution(text)
        self.assertTrue(any("Single Next Action lists 2" in f for f in fails))

    def test_missing_vote_tally(self):
        text = good_report().replace("### Final Vote Tally", "### Votes")
        fails, _ = board_check.check_resolution(text)
        self.assertTrue(any("Final Vote Tally" in f for f in fails))

    def test_flattery_warns(self):
        text = good_report().replace("Launch Option A", "This is a great idea. Launch Option A")
        fails, warns = board_check.check_resolution(text)
        self.assertEqual(fails, [])
        self.assertTrue(any("flattery" in w for w in warns))

    def test_missing_simulated_label_warns(self):
        text = good_report().replace(", simulated", "")
        _, warns = board_check.check_resolution(text)
        self.assertTrue(any("simulated" in w for w in warns))

    def test_false_unanimous_warns(self):
        text = good_report().replace(
            "Attention voted Option B: a lifetime deal is easier to package and share.", "None."
        ).replace("Totals: Option A 4, Option B 1.", "Totals: 4-1.")
        _, warns = board_check.check_resolution(text)
        self.assertTrue(any("not unanimous" in w for w in warns))

    def test_long_turn_warns(self):
        long = " ".join(["Point %d holds." % i for i in range(9)])
        text = good_report().replace("The lifetime deal trades future cash for cash today. Monthly keeps revenue recurring. I lean to Option A.", long, 1)
        _, warns = board_check.check_resolution(text)
        self.assertTrue(any("longer than" in w for w in warns))

    def test_swapped_seat_challenge_counts(self):
        self.assertTrue(board_check.mentions_other_seat("I challenge Retention on churn.", "Risk"))


class BriefTests(unittest.TestCase):
    def test_neutral_brief_passes(self):
        fails, warns = board_check.check_brief(
            "Executive session: Option A is keep the $140k job and build nights for 6 months. Option B is quit now with 9 months of runway."
        )
        self.assertEqual(fails, [])
        self.assertEqual(warns, [])

    def test_leading_brief_fails(self):
        fails, _ = board_check.check_brief("Tell me why I should quit my job to build this SaaS.")
        self.assertTrue(fails)

    def test_several_leading_phrases(self):
        for phrase in ["Convince me this works", "Isn't this a good plan?", "Obviously we launch", "Validate my idea"]:
            with self.subTest(phrase=phrase):
                self.assertTrue(board_check.check_brief(phrase)[0])

    def test_brief_without_numbers_warns(self):
        _, warns = board_check.check_brief("Option A or Option B for the launch?")
        self.assertTrue(any("no numbers" in w for w in warns))

    def test_brief_hype_warns(self):
        _, warns = board_check.check_brief("Option A or Option B for my brilliant 3 tier plan?")
        self.assertTrue(any("hype" in w for w in warns))


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)

    def write(self, text):
        f = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8")
        f.write(text)
        f.close()
        self.addCleanup(lambda: Path(f.name).unlink(missing_ok=True))
        return f.name

    def test_cli_good_resolution(self):
        r = self.run_cli("resolution", self.write(good_report()))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("0 fail, 0 warn", r.stdout)

    def test_cli_auto_detects_resolution(self):
        r = self.run_cli(self.write(good_report()), "--json")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(json.loads(r.stdout)["mode"], "resolution")

    def test_cli_auto_detects_brief(self):
        r = self.run_cli(self.write("Tell me why I should launch."), "--json")
        self.assertEqual(r.returncode, 1)
        self.assertEqual(json.loads(r.stdout)["mode"], "brief")

    def test_cli_bad_resolution_exit_1(self):
        r = self.run_cli("resolution", self.write("# Board Resolution\n"))
        self.assertEqual(r.returncode, 1)

    def test_cli_missing_file_exit_2(self):
        r = self.run_cli("resolution", "/nonexistent/report.md")
        self.assertEqual(r.returncode, 2)

    def test_cli_usage_exit_2(self):
        r = self.run_cli()
        self.assertEqual(r.returncode, 2)

    def test_cli_does_not_modify_file(self):
        p = Path(self.write(good_report()))
        before = p.read_bytes()
        self.run_cli("resolution", str(p))
        self.assertEqual(p.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
