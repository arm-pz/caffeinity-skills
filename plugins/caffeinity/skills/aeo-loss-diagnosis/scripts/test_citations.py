#!/usr/bin/env python3
"""Self-check for citations.py. Run: python3 -I scripts/test_citations.py"""
import contextlib
import copy
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import citations as ct  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "examples" / "citations.example.json").read_text(encoding="utf-8"))
ROUNDUP = "https://roundups.example/best-payroll-small-business"


def fresh():
    return copy.deepcopy(EXAMPLE)


def log(engine="claude", **questions):
    """log(Q1=[[urls run 1], [urls run 2]]) builds a log with no reviewed pages."""
    return {"runs": [{"id": q, "engine": engine, "run": i, "own_status": "absent", "cited": cited}
                     for q, runs in questions.items() for i, cited in enumerate(runs, 1)], "pages": []}


class Tests(unittest.TestCase):
    def page(self, **kw):
        return {**fresh()["pages"][0], **kw}

    def assertRejected(self, page, text):
        keep, reason = ct.verdict(page)
        self.assertFalse(keep)
        self.assertIn(text, reason)

    def test_example_is_clean(self):
        self.assertEqual(ct.check(fresh()), ([], []))

    def test_norm_merges_variants_and_keeps_real_queries(self):
        self.assertEqual(ct.norm("http://www.A.example/x/?utm_source=chatgpt.com#top"), ct.norm("https://a.example/x"))
        self.assertNotEqual(ct.norm("https://a.example/x?id=1"), ct.norm("https://a.example/x?id=2"))
        self.assertNotEqual(ct.norm("https://a.example/X"), ct.norm("https://a.example/x"))

    def test_ranks_by_distinct_questions_not_raw_citations(self):
        one, two = "https://one.example/a", "https://two.example/a"
        rows = ct.overlap(log(Q1=[[one, two]] * 3, Q2=[[two], [two], []], Q3=[[one], [], []]))
        self.assertEqual(rows[0]["url"], two)
        self.assertEqual(rows[0]["steady"], ["Q1", "Q2"])
        self.assertEqual((rows[1]["questions"], rows[1]["steady"]), (["Q1", "Q3"], ["Q1"]))

    def test_same_page_twice_in_one_run_counts_once(self):
        rows = ct.overlap(log(Q1=[[ROUNDUP, ROUNDUP + "/#a"]]))
        self.assertEqual((len(rows), rows[0]["runs"]), (1, 1))

    def test_steady_needs_enough_runs_on_one_engine(self):
        self.assertEqual(ct.overlap(log(Q1=[[ROUNDUP]]))[0]["steady"], [])
        d = log(Q1=[[ROUNDUP]] * 2)
        d["runs"] += log("chatgpt", Q1=[[ROUNDUP]] * 2)["runs"]
        self.assertEqual(ct.overlap(d)[0]["steady"], [])

    def test_few_runs_warn(self):
        self.assertTrue(ct.check(log(Q1=[[ROUNDUP]]))[1])

    def test_filter_reasons(self):
        self.assertTrue(ct.verdict(self.page())[0])
        self.assertRejected(None, "not reviewed")
        self.assertRejected(self.page(opened=False, reason="timeout"), "timeout")
        self.assertRejected(self.page(owner="competitor"), "competitor")
        self.assertRejected(self.page(owner="own-site"), "our own")
        self.assertRejected(self.page(owner="community"), "do not pitch")
        self.assertRejected(self.page(url="https://roundups.example/"), "homepage")
        self.assertRejected(self.page(names_us=True), "already names us")
        self.assertRejected(self.page(names_competitors=[]), "no competitor")
        self.assertRejected(self.page(accepts_additions="no"), "closed")

    def test_paid_and_unknown_are_flagged(self):
        reason = ct.verdict(self.page(paid=True, accepts_additions="unknown"))[1]
        self.assertIn("disclosed", reason)
        self.assertIn("not known", reason)

    def test_outreach_lists_only_kept_pages_and_marks_gaps(self):
        text = ct.render_outreach(fresh())
        self.assertIn("Contact: Editorial team (found at https://roundups.example/contact)", text)
        self.assertIn("State: ready for review", text)
        self.assertIn("incomplete, missing contact, section, pitch", text)
        self.assertNotIn("forum.example", text)
        self.assertNotIn("gusto.example", text)

    def test_bad_logs_rejected(self):
        def errs(change):
            d = fresh()
            change(d)
            return " ".join(ct.check(d)[0])
        self.assertIn("found_at", errs(lambda d: d["pages"][0].update(contact={"name": "Sam"})))
        self.assertIn("duplicate run", errs(lambda d: d["runs"][1].update(run=1)))
        self.assertIn("duplicate page", errs(lambda d: d["pages"].append(self.page(url=ROUNDUP + "/"))))
        self.assertIn("names_us", errs(lambda d: d["pages"][0].pop("names_us")))
        self.assertIn("cited", errs(lambda d: d["runs"][0].update(cited=["not a url"])))
        self.assertIn("cited", errs(lambda d: d["runs"][0].update(cited=["https://[broken"])))
        self.assertIn("reason", errs(lambda d: d["pages"][4].pop("reason")))
        self.assertIn("run must be", errs(lambda d: d["runs"][0].update(run=True)))
        for bad in ([], {}, {"runs": []}, {"runs": [1]}, {"runs": log(Q1=[[]])["runs"], "pages": 3}):
            self.assertTrue(ct.check(bad)[0])

    def test_compare_labels_only_full_flips(self):
        a, b = "https://a.example/x", "https://b.example/x"
        r = ct.compare(log(Q1=[[b], [], []]), log(Q1=[[a, b], [a, b], [a]]))["rows"][0]
        self.assertEqual({c["url"]: c["consistent"] for c in r["changes"]}, {a: True, b: False})
        self.assertFalse(ct.compare(log(Q1=[[]]), log(Q1=[[a]]))["rows"][0]["changes"][0]["consistent"])

    def test_compare_uses_rates_when_run_counts_differ(self):
        r = ct.compare(log(Q1=[[ROUNDUP]] * 3), log(Q1=[[ROUNDUP]] * 5))["rows"][0]
        self.assertEqual(r["changes"], [])

    def test_compare_skips_unmatched_questions_and_engines(self):
        res = ct.compare(log(Q1=[[]], Q2=[[]]), {"runs": log(Q1=[[]])["runs"] + log("chatgpt", Q2=[[]])["runs"]})
        self.assertEqual([r["id"] for r in res["rows"]], ["Q1"])
        self.assertEqual(res["unmatched"], [("Q2", "chatgpt"), ("Q2", "claude")])

    def test_compare_reports_placement_and_recommendations(self):
        after = fresh()
        after["pages"][0]["names_us"] = True
        for r in after["runs"][:3]:
            r["own_status"] = "recommended"
        text = ct.render_compare(fresh(), after)
        self.assertIn(f"## Pages that now name us\n\n- {ROUNDUP}", text)
        self.assertIn("0 of 3 runs before, 3 of 3 after (every run flipped)", text)
        self.assertIn("does not show what caused it", text)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as t, contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            good, bad, out = Path(t) / "g.json", Path(t) / "b.json", Path(t) / "aeo" / "o.md"
            good.write_text(json.dumps(EXAMPLE), encoding="utf-8")
            bad.write_text("{}", encoding="utf-8")
            for cmd in ("overlap", "outreach"):
                self.assertEqual(ct.main([cmd, str(good), "-o", str(out)]), 0)
                self.assertTrue(out.read_text(encoding="utf-8").startswith("# "))
                self.assertEqual(ct.main([cmd, str(bad)]), 1)
            self.assertEqual(ct.main(["compare", str(good), str(good)]), 0)
            self.assertEqual(ct.main(["compare", str(good), str(Path(t) / "nope.json")]), 1)


if __name__ == "__main__":
    unittest.main(verbosity=1)
