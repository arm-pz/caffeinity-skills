#!/usr/bin/env python3
"""Self-check for triage.py. Run: python3 -I scripts/test_triage.py"""
import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import triage as tr  # noqa: E402


def case(name="c", tech="yes", comm="yes", ready="in_place", **over):
    c = {
        "name": name,
        "simpler_option": "none",
        "technical": {k: tech for k in tr.TECHNICAL},
        "commercial": {k: comm for k in tr.COMMERCIAL},
        "readiness": {k: ready for k in tr.READINESS},
    }
    for k, v in over.items():
        if isinstance(v, dict):
            c[k].update(v)
        else:
            c[k] = v
    return c


def run(*args):
    return subprocess.run([sys.executable, os.path.join(HERE, "triage.py")] + list(args), capture_output=True, text=True)


class Verdicts(unittest.TestCase):
    def test_build(self):
        r = tr.triage(case())
        self.assertEqual(r["verdict"], "BUILD")
        self.assertEqual((r["tech"], r["commercial"], r["score"]), (10, 10, 20))
        self.assertEqual(r["grid"], "highest priority")

    def test_build_with_dated_items_still_builds_and_holds_dates(self):
        r = tr.triage(case(readiness={"data_access": "dated"}))
        self.assertEqual(r["verdict"], "BUILD")
        self.assertTrue(any("data_access" in s for s in r["next_steps"]))

    def test_delay_when_agent_shaped_but_missing(self):
        r = tr.triage(case(readiness={"security": "missing", "people": "missing"}))
        self.assertEqual(r["verdict"], "DELAY")
        self.assertEqual(r["not_ready"], ["people", "security"])

    def test_redirect_when_not_shaped_but_ready(self):
        r = tr.triage(case(tech="no"))
        self.assertEqual(r["verdict"], "REDIRECT")

    def test_backlog_when_not_shaped_and_not_ready(self):
        r = tr.triage(case(tech="no", ready="missing"))
        self.assertEqual(r["verdict"], "BACKLOG")

    def test_threshold_edge(self):
        # 3 yes + 1 partly + 1 no = 7 passes; 3 yes + 0 partly + 2 no = 6 does not
        seven = {"orchestration": "yes", "judgment": "yes", "steerability": "yes", "verifiable_output": "partly", "definability": "no"}
        six = {"orchestration": "yes", "judgment": "yes", "steerability": "yes", "verifiable_output": "no", "definability": "no"}
        self.assertEqual(tr.triage(case(technical=seven))["verdict"], "BUILD")
        self.assertEqual(tr.triage(case(technical=six))["verdict"], "REDIRECT")

    def test_judgment_no_blocks_even_with_high_score(self):
        r = tr.triage(case(technical={"judgment": "no"}))
        self.assertEqual(r["tech"], 8)
        self.assertEqual(r["verdict"], "REDIRECT")
        self.assertTrue(any("judgment" in b for b in r["blockers"]))

    def test_no_business_value_blocks(self):
        r = tr.triage(case(commercial={"business_value": "no"}))
        self.assertEqual(r["commercial"], 8)
        self.assertNotEqual(r["verdict"], "BUILD")
        self.assertTrue(any("business_value" in b for b in r["blockers"]))

    def test_simpler_option_redirects(self):
        for opt in ("existing_product", "plain_code", "ml_model", "single_call"):
            r = tr.triage(case(simpler_option=opt))
            self.assertEqual(r["verdict"], "REDIRECT", opt)
            self.assertTrue(any("simpler option" in b for b in r["blockers"]), opt)

    def test_blocker_overrides_grid_label(self):
        r = tr.triage(case(simpler_option="plain_code"))
        self.assertNotEqual(r["grid"], "highest priority")
        self.assertIn("blocker", r["grid"])

    def test_simpler_option_and_not_ready_is_backlog(self):
        r = tr.triage(case(simpler_option="plain_code", ready="missing"))
        self.assertEqual(r["verdict"], "BACKLOG")

    def test_partly_scores_one(self):
        r = tr.triage(case(tech="partly"))
        self.assertEqual(r["tech"], 5)

    def test_gaps_list_the_no_answers(self):
        r = tr.triage(case(technical={"definability": "no"}, commercial={"durability": "no"}))
        self.assertEqual(r["gaps"], ["commercial.durability=no", "technical.definability=no"])


class Grid(unittest.TestCase):
    def test_four_quadrants(self):
        self.assertEqual(tr.quadrant(10, 10), "highest priority")
        self.assertIn("prove the tech case", tr.quadrant(2, 9))
        self.assertIn("prove the business case", tr.quadrant(9, 2))
        self.assertEqual(tr.quadrant(3, 3), "deprioritize")


class Unknowns(unittest.TestCase):
    def test_unknown_is_not_guessed(self):
        c = case()
        c["technical"]["judgment"] = "unknown"
        r = tr.triage(c)
        self.assertEqual(r["verdict"], "NEED_ANSWERS")
        self.assertIn("technical.judgment", r["unanswered"])
        self.assertIsNone(r["score"])

    def test_missing_key_counts_as_unknown(self):
        c = case()
        del c["readiness"]["security"]
        r = tr.triage(c)
        self.assertEqual(r["verdict"], "NEED_ANSWERS")
        self.assertIn("readiness.security", r["unanswered"])

    def test_unknown_readiness_blocks_verdict(self):
        r = tr.triage(case(readiness={"people": "unknown"}))
        self.assertEqual(r["verdict"], "NEED_ANSWERS")


class Validation(unittest.TestCase):
    def test_bad_answer(self):
        with self.assertRaises(tr.InputError):
            tr.triage(case(technical={"judgment": "maybe"}))

    def test_bad_status(self):
        with self.assertRaises(tr.InputError):
            tr.triage(case(readiness={"people": "yes"}))

    def test_unknown_key(self):
        c = case()
        c["technical"]["vibes"] = "yes"
        with self.assertRaises(tr.InputError):
            tr.triage(c)

    def test_bad_simpler_option(self):
        with self.assertRaises(tr.InputError):
            tr.triage(case(simpler_option="magic"))

    def test_missing_name(self):
        c = case()
        c["name"] = " "
        with self.assertRaises(tr.InputError):
            tr.triage(c)

    def test_missing_section(self):
        c = case()
        del c["commercial"]
        with self.assertRaises(tr.InputError):
            tr.triage(c)


class Ranking(unittest.TestCase):
    def test_order_by_verdict_then_score(self):
        rs = [tr.triage(x) for x in (
            case("backlog", tech="no", ready="missing"),
            case("delay", ready="missing"),
            case("build-low", comm="partly", tech="yes", commercial={"business_value": "yes", "volume": "yes", "error_tolerance": "yes"}),
            case("build-high"),
            case("redirect", tech="no"),
            case("needs", technical={"judgment": "unknown"}),
        )]
        self.assertEqual([r["name"] for r in tr.rank(rs)], ["build-high", "build-low", "delay", "redirect", "backlog", "needs"])

    def test_tie_breaks_by_name(self):
        rs = tr.rank([tr.triage(case("b")), tr.triage(case("a"))])
        self.assertEqual([r["name"] for r in rs], ["a", "b"])


class Data(unittest.TestCase):
    def test_fifteen_questions(self):
        self.assertEqual(len(tr.ALL_QUESTIONS), 15)
        self.assertEqual(len({k for _, k, _ in tr.ALL_QUESTIONS}), 15)

    def test_four_routes_plus_need_answers(self):
        self.assertEqual(set(tr.VERDICTS), {"BUILD", "DELAY", "REDIRECT", "BACKLOG", "NEED_ANSWERS"})

    def test_template_round_trips_to_need_answers(self):
        t = tr.template()
        r = tr.triage(t)
        self.assertEqual(r["verdict"], "NEED_ANSWERS")
        self.assertEqual(len(r["unanswered"]), 15)


class Cli(unittest.TestCase):
    def write(self, data):
        fh = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
        json.dump(data, fh)
        fh.close()
        self.addCleanup(os.unlink, fh.name)
        return fh.name

    def test_text_report(self):
        p = run(self.write([case("alpha"), case("beta", tech="no", ready="missing")]))
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("1. alpha: BUILD", p.stdout)
        self.assertIn("2. beta: BACKLOG", p.stdout)

    def test_json_output(self):
        p = run(self.write({"cases": [case("alpha")]}), "--json")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout)[0]["verdict"], "BUILD")

    def test_single_object(self):
        p = run(self.write(case("solo")), "--json")
        self.assertEqual(json.loads(p.stdout)[0]["name"], "solo")

    def test_bad_input_exit_2(self):
        bad = case()
        bad["technical"]["judgment"] = "maybe"
        p = run(self.write(bad))
        self.assertEqual(p.returncode, 2)
        self.assertIn("input error", p.stderr)

    def test_duplicate_names_exit_2(self):
        self.assertEqual(run(self.write([case("x"), case("x")])).returncode, 2)

    def test_missing_file_exit_2(self):
        self.assertEqual(run("/nonexistent/cases.json").returncode, 2)

    def test_template_and_questions(self):
        self.assertEqual(json.loads(run("--template").stdout)["simpler_option"], "none")
        self.assertEqual(len(run("--questions").stdout.strip().splitlines()), 15)

    def test_input_not_mutated_shape(self):
        c = case()
        before = copy.deepcopy(c)
        tr.triage(c)
        self.assertEqual(c["technical"], before["technical"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
