#!/usr/bin/env python3
"""Executable tests for capture-taste (stdlib only, zero paid API calls).

Covers:
  1. Project-specific rejection ("Use a shallow brass dabara") never becomes universal
     and never leaks into another project's brief.
  2. Explicit voice-to-brief constraints (exact numbers, keep/do-not-touch items,
     negations, stop points, explicit overrides) are preserved when applying taste.
  3. Honest review gate passes valid verdict+quotes+rule-IDs and fails any rewrite.
  4. Failure cases: unscoped/vague taste entries, single-project rule promoted to global,
     cross-project leak, dropped brief constraint, and smuggled rewrite in review gate.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "taste_check.py"

VALID_TASTE = """# Taste Profile

Updated: 2026-12-25
Swipe folder: swipe/

## Loves
- [global] Concrete physical details over abstract praise.

## Hates
- [global] Hype adjectives ("ultimate", "revolutionary").

## Rules

| ID | Scope | Rule | Why (1-sentence rejection reason) | Source | Date |
| --- | --- | --- | --- | --- | --- |
| T-001 | project:coffee-mockups | Use a shallow brass dabara | Rejected v2/v3 because a tall steel tumbler hid the froth and broke the Madras filter-coffee silhouette. | coffee-mockups batch #1 (v1 won) | 2026-12-25 |
| T-002 | domain:product-mockups | Natural side window light with matte shadows | Rejected v4 because glossy overhead studio lighting made the brass look like plastic. | coffee-mockups batch #1 (v1 won) | 2026-12-25 |
| T-003 | global | Cut hype adjectives; name one concrete physical detail | Rejected v5 because "ultimate artisanal experience" sounded like generic ad copy. | coffee-mockups batch #1; saas-launch batch #1 | 2026-12-25 |
"""


def run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
    )


class CaptureTasteTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.taste = self.dir / "taste.md"
        self.taste.write_text(VALID_TASTE, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    # Test 1: Scope isolation — project:coffee-mockups rule excluded from project:saas-launch
    def test_project_rejection_never_leaks_across_projects(self):
        res = run_cli("filter", str(self.taste), "--project", "saas-launch", "--domain", "landing-copy")
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        active_ids = [r["id"] for r in data["active"]]
        excluded_ids = [r["id"] for r in data["excluded"]]
        self.assertEqual(active_ids, ["T-003"])
        self.assertIn("T-001", excluded_ids)
        self.assertIn("T-002", excluded_ids)

    # Test 2: Failure case — single-project rejection promoted to global fails validation
    def test_failure_single_project_prop_promoted_to_global(self):
        bad_taste = self.dir / "bad_global.md"
        bad_taste.write_text(
            VALID_TASTE.replace(
                "| T-001 | project:coffee-mockups |",
                "| T-001 | global |",
            ),
            encoding="utf-8",
        )
        res = run_cli("validate-taste", str(bad_taste))
        self.assertEqual(res.returncode, 1)
        self.assertIn("global rule requires >=2 project sources", res.stdout)

    # The global guard counts distinct projects and exact approval, not punctuation or substrings
    def test_global_source_needs_two_projects_or_exact_approval(self):
        cases = {
            "coffee-mockups batch #1, v1 won": 1,
            "coffee-mockups batch #1; coffee-mockups batch #2": 1,
            "coffee-mockups batch #1 (v1 won; saas-launch batch #1 not checked)": 1,
            "coffee-mockups batch #1; v1 won": 1,
            "coffee-mockups batch #1 (not user-approved)": 1,
            "coffee-mockups batch #1; not user-approved": 1,
            "coffee-mockups batch #1; saas-launch batch #1": 0,
            "coffee-mockups batch #1 (v1 won); saas-launch batch #2 (v3 won)": 0,
            "coffee-mockups batch #1; user-approved": 0,
            "coffee-mockups batch #1; user-approved 2026-12-25": 0,
        }
        taste = self.dir / "global.md"
        for source, code in cases.items():
            with self.subTest(source=source):
                taste.write_text(
                    VALID_TASTE.replace("coffee-mockups batch #1; saas-launch batch #1", source),
                    encoding="utf-8",
                )
                res = run_cli("validate-taste", str(taste))
                self.assertEqual(res.returncode, code, res.stdout)
                if code:
                    self.assertIn("(T-003): global rule requires >=2 project sources", res.stdout)

    # Test 3: Explicit voice-to-brief constraints preserved + zero cross-project leakage
    def test_voice_to_brief_constraints_preserved_pass(self):
        constraints = self.dir / "constraints.json"
        constraints.write_text(
            json.dumps({
                "must_include": ["SyncPulse", "14-day trial"],
                "negations": ["Do not touch the pricing table"],
                "preserve_items": ["pricing table"],
                "stop_point": "Stop after the headline and subhead",
            }),
            encoding="utf-8",
        )
        brief = self.dir / "brief.txt"
        brief.write_text(
            "Write the hero headline and subhead for SyncPulse. Lead with one concrete product detail. "
            "Keep the 14-day trial number exact. Do not touch the pricing table. "
            "Stop after the headline and subhead.",
            encoding="utf-8",
        )
        res = run_cli(
            "check-brief",
            "--taste", str(self.taste),
            "--project", "saas-launch",
            "--domain", "landing-copy",
            "--constraints", str(constraints),
            "--brief", str(brief),
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    # Test 4: Failure case — cross-project leak ("shallow brass dabara" in saas-launch) caught
    def test_failure_cross_project_leak_caught(self):
        constraints = self.dir / "constraints.json"
        constraints.write_text(json.dumps({"must_include": ["SyncPulse", "14-day trial"]}), encoding="utf-8")
        leaky_brief = self.dir / "leaky.txt"
        leaky_brief.write_text(
            "Write the SyncPulse hero with a shallow brass dabara and keep the 14-day trial exact.",
            encoding="utf-8",
        )
        res = run_cli(
            "check-brief",
            "--taste", str(self.taste),
            "--project", "saas-launch",
            "--domain", "landing-copy",
            "--constraints", str(constraints),
            "--brief", str(leaky_brief),
        )
        self.assertEqual(res.returncode, 1)
        self.assertIn("cross-project leak", res.stdout)

    # Test 5: Failure case — dropped voice-to-brief explicit constraint caught
    def test_failure_dropped_voice_to_brief_constraint_caught(self):
        constraints = self.dir / "constraints.json"
        constraints.write_text(
            json.dumps({
                "must_include": ["SyncPulse", "14-day trial"],
                "preserve_items": ["pricing table"],
                "stop_point": "Stop after the headline and subhead",
            }),
            encoding="utf-8",
        )
        bad_brief = self.dir / "dropped.txt"
        bad_brief.write_text(
            "Write the hero headline and subhead for SyncPulse with a free trial.",
            encoding="utf-8",
        )
        res = run_cli(
            "check-brief",
            "--taste", str(self.taste),
            "--project", "saas-launch",
            "--domain", "landing-copy",
            "--constraints", str(constraints),
            "--brief", str(bad_brief),
        )
        self.assertEqual(res.returncode, 1)
        self.assertIn("14-day trial", res.stdout)
        self.assertIn("pricing table", res.stdout)

    def check_negations(self, constraints: dict, brief_text: str) -> subprocess.CompletedProcess:
        constraints_path = self.dir / "constraints.json"
        constraints_path.write_text(json.dumps(constraints), encoding="utf-8")
        brief = self.dir / "brief.txt"
        brief.write_text(brief_text, encoding="utf-8")
        return run_cli(
            "check-brief",
            "--taste", str(self.taste),
            "--project", "saas-launch",
            "--domain", "landing-copy",
            "--constraints", str(constraints_path),
            "--brief", str(brief),
        )

    # A brief that keeps a negation passes; one that drops or reverses it fails
    def test_negation_kept_passes_and_dropped_fails(self):
        constraints = {"negations": ["Do not mention pricing.", "Don't add a second button"]}
        kept = self.check_negations(
            constraints, "Write the SyncPulse hero. Do not mention\npricing. Don\u2019t add a second button."
        )
        self.assertEqual(kept.returncode, 0, kept.stdout)
        for text in ("Write the SyncPulse hero.", "Mention pricing and add a second button."):
            with self.subTest(brief=text):
                dropped = self.check_negations(constraints, text)
                self.assertEqual(dropped.returncode, 1)
                self.assertIn("dropped explicit negation: 'Do not mention pricing.'", dropped.stdout)
                self.assertIn("Don't add a second button", dropped.stdout)

    # A bare forbidden phrase cannot show that the negation survived, so it is refused
    def test_bare_forbidden_phrase_is_refused(self):
        bare = self.check_negations({"negations": ["mention pricing"]}, "Mention pricing.")
        self.assertEqual(bare.returncode, 1)
        self.assertIn("must be the full negation", bare.stdout)
        old_key = self.check_negations({"must_not_include": ["mention pricing"]}, "Do not mention pricing.")
        self.assertEqual(old_key.returncode, 1)
        self.assertIn("under 'negations'", old_key.stdout)

    # The worked example's own Step 3A brief passes with its own constraints
    def test_worked_example_step_3a_brief_passes(self):
        text = (SCRIPT.parents[1] / "examples" / "coffee-mockups-worked-example.md").read_text(encoding="utf-8")
        brief = text.split("## Step 3A", 1)[1].split("```text\n", 1)[1].split("```", 1)[0]
        self.assertIn('"ultimate"', brief)
        res = self.check_negations(
            {
                "must_include": ["SyncPulse", "14-day trial"],
                "negations": ["Do not touch the pricing table"],
                "stop_point": "Stop after the headline and subhead",
            },
            brief,
        )
        self.assertEqual(res.returncode, 0, res.stdout)

    # Test 6: Honest review gate passes valid FIX output and fails smuggled rewrite
    def test_honest_review_gate_pass_and_fail_on_rewrite(self):
        good_review = self.dir / "review_ok.md"
        good_review.write_text(
            """Verdict: FIX

Findings:
- [T-003] "The ultimate team sync tool" — uses hype adjective "ultimate".
- [BRIEF] "Start your free trial today" — dropped "14-day trial".
""",
            encoding="utf-8",
        )
        res_ok = run_cli("check-review", str(good_review))
        self.assertEqual(res_ok.returncode, 0, res_ok.stdout)

        bad_review = self.dir / "review_rewrite.md"
        bad_review.write_text(
            """Verdict: FIX

Findings:
- [T-003] "The ultimate team sync tool" — uses hype adjective "ultimate".

Suggested rewrite: SyncPulse syncs 12 team calendars in 40ms.
""",
            encoding="utf-8",
        )
        res_bad = run_cli("check-review", str(bad_review))
        self.assertEqual(res_bad.returncode, 1)
        self.assertIn("no-rewrite", res_bad.stdout)

    # Every phrase the review contract forbids, and any stray line, fails the gate
    def test_review_gate_rejects_every_forbidden_rewrite_form(self):
        finding = '- [T-003] "The ultimate team sync tool" — uses hype adjective "ultimate".'
        review = self.dir / "review.md"
        phrases = [
            "Suggested rewrite:",
            "Here is an improved version:",
            "Here's a better version:",
            "Here\u2019s the fixed draft:",
            "Rewritten paragraph:",
            "Rewritten paragraphs:",
            "Improved version:",
        ]
        text = "SyncPulse syncs 12 team calendars in 40ms."
        bodies = [f"{finding}\n\n{p} {text}" for p in phrases]
        bodies += [f"{finding} {p} {text}" for p in phrases]
        bodies += [f"{finding}\n\n{text}", f"{finding}\n```\n{text}\n```"]
        for body in bodies:
            with self.subTest(body=body):
                review.write_text(f"Verdict: FIX\n\nFindings:\n{body}\n", encoding="utf-8")
                res = run_cli("check-review", str(review))
                self.assertEqual(res.returncode, 1, res.stdout)
                self.assertIn("no-rewrite", res.stdout)

    # Contract-shaped reviews pass, including a finding that quotes a marker phrase from the draft
    def test_review_gate_accepts_contract_output(self):
        review = self.dir / "review.md"
        for body in (
            "Verdict: PASS\n\nFindings: none\n",
            'Verdict: FIX\n\nFindings:\n- [T-003] "Here is an improved version: 2.0" — hype, no detail.\n',
        ):
            with self.subTest(body=body):
                review.write_text(body, encoding="utf-8")
                res = run_cli("check-review", str(review))
                self.assertEqual(res.returncode, 0, res.stdout)

    # Test 7: Failure case — malformed taste.md (missing scope + vague reason)
    def test_failure_malformed_taste_entries(self):
        bad = self.dir / "malformed.md"
        bad.write_text(
            """## Rules

| ID | Scope | Rule | Why | Source | Date |
| --- | --- | --- | --- | --- | --- |
| T-001 | universal | Use warm light | feels off | batch 1 | 2026-12-25 |
""",
            encoding="utf-8",
        )
        res = run_cli("validate-taste", str(bad))
        self.assertEqual(res.returncode, 1)
        self.assertIn("invalid scope", res.stdout)
        self.assertIn("concrete 1-sentence rejection explanation", res.stdout)


if __name__ == "__main__":
    unittest.main()
