#!/usr/bin/env python3
"""Self-check: a good brief passes and each planted fault is rejected. Run: python scripts/test_brief.py"""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import brief

GOOD = {
    "Ask": "summarise Q3 churn", "Outcome": "the team knows which cause to fix first",
    "Access": "billing export HAVE; exit survey MISSING",
    "Deliverables asked": "one-page summary", "Deliverables now": "one-page summary",
    "Unasked": "separate failed cards from real cancellations",
    "Raw material": "billing event export", "Methods": "cohort table, survival curve in lifelines",
    "Borrowed": "epidemiology -> define the case first; auditing -> reconcile to a control total",
    "Judge": "the finance ledger", "Check": "sum cancelled MRR and compare with the ledger",
    "Pass if": "difference under 1%", "Fail if": "difference of 1% or more",
}


class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.p = Path(self.d.name) / "brief.md"
        self.ev = Path(self.d.name) / "out.txt"
        self.ev.write_text("diff 0.4%")

    def tearDown(self):
        self.d.cleanup()

    def put(self, **kw):
        self.p.write_text("\n".join(f"{k}: {v}" for k, v in {**GOOD, **kw}.items()))

    def go(self, *a):
        self.out = io.StringIO()
        with contextlib.redirect_stdout(self.out):
            return brief.main([a[0], str(self.p), *a[1:]])

    def close(self, verdict="pass"):
        return self.go("close", "--evidence", str(self.ev), "--observed", "0.4%", "--verdict", verdict)

    def test_good_brief_locks_and_closes(self):
        self.put()
        self.assertEqual(self.go("lock"), 0)
        self.assertEqual(self.close(), 0)

    def test_planted_faults_rejected(self):
        faults = [
            {"Raw material": ""}, {"Methods": "TBD"}, {"Check": "<command>"},
            {"Deliverables now": "one-page summary; dashboard"},
            {"Judge": "me"}, {"Judge": "Claude"}, {"Judge": "the user"},
            {"Judge": "another model"}, {"Judge": "a second subagent"}, {"Judge": "self-review"},
            {"Judge": "Claude reviews the result"}, {"Judge": "an LLM judge"}, {"Judge": "the user approves it"},
            {"Pass if": "it looks good"}, {"Fail if": "difference under 1%"},
            {"Borrowed": "auditing -> reconcile"},
            {"Borrowed": "auditing; law"},
            {"Borrowed": "law -> act as a judge; auditing -> reconcile"},
        ]
        for f in faults:
            with self.subTest(f):
                self.put(**f)
                self.assertEqual(self.go("lock"), 1)

    def test_real_judges_accepted(self):
        for j in ["the user's bank statement", "pytest suite already in the repo",
                  "AI Act text on EUR-Lex", "model card published by the vendor"]:
            with self.subTest(j):
                self.assertEqual(brief.lint({**GOOD, "Judge": j}), [])

    def test_bar_cannot_move(self):
        self.put()
        self.go("lock")
        self.put(**{"Pass if": "difference under 50%"})
        self.assertEqual(self.close(), 1)
        self.assertEqual(self.go("lock"), 1)
        self.assertEqual(self.go("lock", "--relock", "ledger excludes refunds"), 0)
        self.assertEqual(self.close(), 0)
        self.assertIn("relocked 1", self.out.getvalue())

    def test_no_judge_only_unproven(self):
        self.put(Judge="none available")
        self.assertEqual(self.go("lock"), 0)
        self.assertEqual(self.close(), 1)
        self.assertEqual(self.go("close", "--verdict", "unproven"), 0)

    def test_close_needs_lock_and_evidence(self):
        self.put()
        self.assertEqual(self.close(), 1)
        self.go("lock")
        self.ev.write_text("")
        self.assertEqual(self.close(), 1)
        self.assertEqual(self.close("fail"), 1)


if __name__ == "__main__":
    unittest.main()
