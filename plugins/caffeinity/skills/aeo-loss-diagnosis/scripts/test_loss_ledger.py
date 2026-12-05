#!/usr/bin/env python3
"""Self-check for loss_ledger.py. Run: python3 -I scripts/test_loss_ledger.py"""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import loss_ledger as ll  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "examples" / "ledger.example.json").read_text())


def fresh():
    return copy.deepcopy(EXAMPLE)


class Tests(unittest.TestCase):
    def test_example_is_clean(self):
        errors, warnings = ll.check(fresh())
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_two_classes_rejected(self):
        d = fresh(); d["losses"][0]["class"] = "wrong-facts, technical-access"
        self.assertTrue(any("exactly one" in e for e in ll.check(d)[0]))

    def test_fix_evidence_must_be_opened_source(self):
        d = fresh(); d["losses"][0]["fix"]["evidence_url"] = "https://dead.example/old-list"
        self.assertTrue(any("evidence_url" in e for e in ll.check(d)[0]))

    def test_unopened_source_needs_couldnt_check(self):
        d = fresh(); d["couldnt_check"] = []
        self.assertTrue(any("couldnt_check" in e for e in ll.check(d)[0]))

    def test_opened_source_needs_contribution(self):
        d = fresh(); d["losses"][0]["sources"][0]["contribution"] = ""
        self.assertTrue(any("contribution" in e for e in ll.check(d)[0]))

    def test_cited_needs_own_site_source(self):
        d = fresh(); d["losses"][0]["own_status"] = "cited"
        self.assertTrue(any("own-site" in e for e in ll.check(d)[0]))

    def test_not_a_fit_needs_no_fix(self):
        d = fresh(); L = d["losses"][0]; L["class"] = "not-a-fit"; del L["fix"]
        self.assertEqual(ll.check(d)[0], [])

    def test_missing_fix_rejected(self):
        d = fresh(); del d["losses"][0]["fix"]
        self.assertTrue(any("needs a fix" in e for e in ll.check(d)[0]))

    def test_new_page_warns_when_page_exists(self):
        d = fresh(); L = d["losses"][1]; L["fix"]["kind"] = "new-page"
        self.assertTrue(any("prefer editing" in w for w in ll.check(d)[1]))

    def test_duplicate_id_and_empty(self):
        d = fresh(); d["losses"][1]["id"] = "Q03"
        self.assertTrue(any("duplicate" in e for e in ll.check(d)[0]))
        self.assertTrue(ll.check({"losses": []})[0])

    def test_rank_by_intent_then_wins(self):
        d = fresh(); d["losses"][0]["intent"] = "low"
        self.assertEqual([L["id"] for L in ll.ranked(d)], ["Q09", "Q03"])
        d = fresh(); d["losses"][1]["intent"] = "high"; d["losses"][1]["competitor_wins"] = 5
        self.assertEqual(ll.ranked(d)[0]["id"], "Q09")

    def test_render_has_action_fields(self):
        text = ll.render(fresh())
        self.assertIn("**Q03**", text)
        self.assertIn("Source: https://roundups.example/best-payroll-small-business", text)
        self.assertIn("NOT OPENED", text)
        self.assertIn("dead.example/old-list: 404", text)

    def test_queries_extracts_unique_and_flags_added_terms(self):
        lines = [
            json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "WebSearch", "input": {"query": "best payroll tools 2026 Gusto vs Rippling"}}]}}),
            "not json",
            json.dumps({"x": {"query": "best payroll tools 2026 Gusto vs Rippling"}}),
            json.dumps({"x": [{"query": "Gusto pricing per employee"}]}),
        ]
        rows = ll.queries("\n".join(lines), "best payroll software for a 10 person company")
        self.assertEqual(len(rows), 2)
        self.assertIn("Gusto", rows[0]["possible_brands"])
        self.assertIn("Rippling", rows[0]["possible_brands"])

    def _run(self, *calls):
        evs = []
        for name, key, val in calls:
            evs.append(json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": name, "input": {key: val}}]}}))
        evs.append(json.dumps({"type": "result", "result": "answer mentions query: noise"}))
        return "\n".join(evs)

    def test_run_summary_uses_tool_calls_only(self):
        r = ll.run_summary(self._run(("WebSearch", "query", "best payroll 2026 Gusto vs Rippling"),
                                     ("WebFetch", "url", "https://a.example/x")), "best payroll for a 10 person company")
        self.assertEqual(r["first"], "best payroll 2026 Gusto vs Rippling")
        self.assertEqual(r["first_brands"], ["Gusto", "Rippling"])
        self.assertEqual(r["fetches"], ["https://a.example/x"])

    def test_probe_counts_runs_and_flags_own_and_competitors(self):
        q = "best payroll for a 10 person company"
        a = self._run(("WebSearch", "query", "best payroll 2026 Gusto vs Rippling"))
        b = self._run(("WebSearch", "query", "payroll small business Gusto pricing"), ("WebFetch", "url", "https://b.example/y"))
        c = self._run()  # answered without searching
        res = ll.probe([a, b, c], q, own="Acme", competitors=["Gusto", "Rippling"])
        self.assertEqual((res["runs"], res["runs_with_search"]), (3, 2))
        self.assertEqual(res["first_search_added_brands"], 2)
        self.assertEqual(res["brand_tally"]["Gusto"], 2)
        self.assertEqual(res["own_in_searches"], 0)
        self.assertEqual(res["competitors_in_searches"], {"Gusto": 2, "Rippling": 1})
        self.assertEqual(res["fetches"], ["https://b.example/y"])

    def test_capture_command_is_read_only_and_quoted(self):
        cmd = ll.capture_command("best payroll for a 10 person company's owner", "run1.jsonl")
        self.assertIn("--allowedTools WebSearch,WebFetch", cmd)
        self.assertIn("--strict-mcp-config", cmd)
        self.assertIn("--setting-sources project", cmd)
        self.assertTrue(cmd.endswith("> run1.jsonl"))
        import shlex
        self.assertEqual(shlex.split(cmd.split(" > ")[0])[2], "best payroll for a 10 person company's owner")

    def test_cli_probe_no_search_and_missing_file(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "r.jsonl"; f.write_text(self._run())
            self.assertEqual(ll.main(["probe", str(f), "--question", "x"]), 0)
            self.assertEqual(ll.main(["probe", str(Path(t) / "nope.jsonl")]), 1)
            self.assertEqual(ll.main(["command", "x"]), 0)

    def test_cli_render_and_fail_exit(self):
        with tempfile.TemporaryDirectory() as t:
            good = Path(t) / "g.json"; good.write_text(json.dumps(EXAMPLE))
            out = Path(t) / "aeo" / "losses.md"
            self.assertEqual(ll.main(["render", str(good), "-o", str(out)]), 0)
            self.assertTrue(out.read_text().startswith("# AEO losses"))
            bad = Path(t) / "b.json"; bad.write_text(json.dumps({"losses": []}))
            self.assertEqual(ll.main(["check", str(bad)]), 1)


if __name__ == "__main__":
    unittest.main(verbosity=1)
