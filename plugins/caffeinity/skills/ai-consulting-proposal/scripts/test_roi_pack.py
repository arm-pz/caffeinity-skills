#!/usr/bin/env python3
"""Self-check for roi_pack.py. Run: python3 -I scripts/test_roi_pack.py"""
import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import roi_pack  # noqa: E402

EXAMPLE = os.path.join(HERE, "..", "references", "example-ledger.json")
SCRIPT = os.path.join(HERE, "roi_pack.py")


def load():
    with open(EXAMPLE, encoding="utf-8") as fh:
        return json.load(fh)


class Ledger(unittest.TestCase):
    def test_example_is_clean(self):
        self.assertEqual(roi_pack.validate(load()), [])

    def test_headline_excludes_assumptions(self):
        c = roi_pack.compute(load())
        self.assertEqual(c["headline"], 108700)
        self.assertEqual(c["assumed"]["improve_quality"], 6000)

    def test_bucket_totals_and_share(self):
        c = roi_pack.compute(load())
        self.assertEqual(c["totals"]["make_money"], 67680)
        self.assertEqual(c["totals"]["improve_quality"], 28080)
        self.assertEqual(c["totals"]["save_time"], 12940)
        self.assertEqual(round(c["shares"]["make_money"]), 62)

    def test_price_is_rate_times_year1(self):
        c = roi_pack.compute(load(), 0.30)
        self.assertAlmostEqual(c["price"], 32610)
        c = roi_pack.compute(load(), 0.25)
        self.assertAlmostEqual(c["price"], 27175)

    def test_year1_factor_scales_price(self):
        d = load()
        d["year1_factor"] = 0.5
        self.assertAlmostEqual(roi_pack.compute(d)["price"], 16305)

    def test_build_order_fastest_first(self):
        days = [f["days_to_roi"] for f in roi_pack.compute(load())["build_order"]]
        self.assertEqual(days, sorted(days))
        self.assertEqual(days[0], 21)

    def test_payback_months(self):
        self.assertAlmostEqual(roi_pack.compute(load())["payback_months"], 3.6, places=1)


class Rejections(unittest.TestCase):
    def errs(self, mutate):
        d = copy.deepcopy(load())
        mutate(d)
        return roi_pack.validate(d)

    def test_missing_quote_fails(self):
        e = self.errs(lambda d: d["pains"][1].update(quote=""))
        self.assertTrue(any("no quote, no number" in x for x in e))

    def test_missing_speaker_fails(self):
        e = self.errs(lambda d: d["pains"][0].pop("speaker"))
        self.assertTrue(any("speaker is required" in x for x in e))

    def test_derived_needs_formula(self):
        e = self.errs(lambda d: d["pains"][0].pop("formula"))
        self.assertTrue(any("formula is required" in x for x in e))

    def test_assumption_needs_note(self):
        e = self.errs(lambda d: d["pains"][4].pop("note"))
        self.assertTrue(any("note is required" in x for x in e))

    def test_bad_bucket_fails(self):
        e = self.errs(lambda d: d["pains"][0].update(bucket="cost_cutting"))
        self.assertTrue(any("bucket must be" in x for x in e))

    def test_zero_or_text_value_fails(self):
        self.assertTrue(self.errs(lambda d: d["pains"][0].update(annual_value=0)))
        self.assertTrue(self.errs(lambda d: d["pains"][0].update(annual_value="41k")))

    def test_duplicate_id_fails(self):
        e = self.errs(lambda d: d["pains"][1].update(id="slow-quotes"))
        self.assertTrue(any("duplicate id" in x for x in e))

    def test_feature_needs_done_when(self):
        e = self.errs(lambda d: d["features"][0].update(done_when=""))
        self.assertTrue(any("done_when is required" in x for x in e))

    def test_vague_done_when_fails(self):
        e = self.errs(lambda d: d["features"][0].update(done_when="The quote assistant works well for the team"))
        self.assertTrue(any("vague" in x for x in e))

    def test_short_done_when_fails(self):
        e = self.errs(lambda d: d["features"][0].update(done_when="It works"))
        self.assertTrue(any("too short" in x for x in e))

    def test_feature_unknown_pain_id_fails(self):
        e = self.errs(lambda d: d["features"][0].update(pain_ids=["nope"]))
        self.assertTrue(any("unknown id" in x for x in e))

    def test_unquantified_must_be_a_list(self):
        e = self.errs(lambda d: d.pop("unquantified"))
        self.assertTrue(any("unquantified" in x for x in e))

    def test_bad_rate_fails(self):
        self.assertTrue(roi_pack.validate(load(), 1.5))
        self.assertTrue(roi_pack.validate(load(), 0))

    def test_bad_year1_factor_fails(self):
        self.assertTrue(self.errs(lambda d: d.update(year1_factor=0)))

    def test_empty_pains_fails(self):
        self.assertTrue(self.errs(lambda d: d.update(pains=[])))


class Cli(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-I", SCRIPT, *args], capture_output=True, text=True)

    def test_check_ok(self):
        r = self.run_cli("check", EXAMPLE)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("OK", r.stdout)

    def test_summary_prints_numbers(self):
        r = self.run_cli("summary", EXAMPLE)
        self.assertEqual(r.returncode, 0)
        self.assertIn("$108,700", r.stdout)
        self.assertIn("$32,610", r.stdout)

    def test_summary_rate_flag(self):
        r = self.run_cli("summary", EXAMPLE, "--rate", "0.25")
        self.assertIn("$27,175", r.stdout)

    def test_bad_ledger_exits_1(self):
        d = load()
        d["pains"][0]["quote"] = ""
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump(d, fh)
        try:
            r = self.run_cli("check", fh.name)
        finally:
            os.unlink(fh.name)
        self.assertEqual(r.returncode, 1)
        self.assertIn("FAIL", r.stdout)

    def test_missing_file_exits_1(self):
        self.assertEqual(self.run_cli("check", "/nonexistent/ledger.json").returncode, 1)

    def test_usage_exits_2(self):
        self.assertEqual(self.run_cli().returncode, 2)
        self.assertEqual(self.run_cli("check", EXAMPLE, "--rate", "x").returncode, 2)


if __name__ == "__main__":
    unittest.main()
