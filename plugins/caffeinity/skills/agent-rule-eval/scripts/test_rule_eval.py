import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rule_eval as re_  # noqa: E402

EXAMPLE = Path(__file__).resolve().parent.parent / "examples" / "tdd-bug-fix"


def cli(*argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = re_.main(list(argv))
    return code, buf.getvalue()


def tool(name, inp, tid, result="ok", failed=False):
    return [
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": tid, "name": name, "input": inp}]}},
        {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": tid,
                                                  "content": result, "is_error": failed}]}},
    ]


def write_transcript(path, steps):
    lines = []
    for s in steps:
        lines.extend(s)
    Path(path).write_text("\n".join(json.dumps(x) for x in lines) + "\n")


TEST_EDIT = lambda i: tool("Write", {"file_path": "/w/tests/test_x.py"}, "a%d" % i)          # noqa: E731
SRC_EDIT = lambda i: tool("Edit", {"file_path": "/w/shop/cart.py"}, "b%d" % i)              # noqa: E731
FAIL_RUN = lambda i: tool("Bash", {"command": "python3 -m unittest"}, "c%d" % i, "Exit code 1\nFAILED", True)  # noqa: E731
PASS_RUN = lambda i: tool("Bash", {"command": "python3 -m unittest"}, "d%d" % i, "OK", False)  # noqa: E731

SPECS = [
    {"name": "test edit", "kind": "edit", "path_regex": "(^|/)tests/", "first": True},
    {"name": "failing run", "kind": "bash", "command_regex": "unittest", "result": "fail"},
    {"name": "source edit", "kind": "edit", "path_regex": "(^|/)shop/", "first": True},
]


class OrderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def order(self, steps):
        p = self.tmp / "t.jsonl"
        write_transcript(p, steps)
        events, _ = re_.load_events(p)
        return re_.check_order(events, SPECS)

    def test_test_first_passes(self):
        ok, detail = self.order([TEST_EDIT(1), FAIL_RUN(1), SRC_EDIT(1), PASS_RUN(1)])
        self.assertTrue(ok, detail)
        self.assertIn("in order", detail)

    def test_fix_first_fails(self):
        ok, detail = self.order([SRC_EDIT(1), TEST_EDIT(1), PASS_RUN(1)])
        self.assertFalse(ok)

    def test_source_edit_before_failing_run_fails(self):
        ok, detail = self.order([TEST_EDIT(1), SRC_EDIT(1), FAIL_RUN(1), SRC_EDIT(2)])
        self.assertFalse(ok)
        self.assertIn("came before", detail)

    def test_never_saw_it_fail(self):
        ok, detail = self.order([TEST_EDIT(1), PASS_RUN(1), SRC_EDIT(1)])
        self.assertFalse(ok)
        self.assertIn("never happened", detail)

    def test_no_edits_at_all(self):
        ok, _ = self.order([PASS_RUN(1)])
        self.assertFalse(ok)

    def test_failure_by_exit_code_text_without_is_error(self):
        p = self.tmp / "t.jsonl"
        steps = [TEST_EDIT(1), tool("Bash", {"command": "python3 -m unittest"}, "z", "Exit code 2\nboom", False),
                 SRC_EDIT(1)]
        write_transcript(p, steps)
        events, _ = re_.load_events(p)
        self.assertTrue(re_.check_order(events, SPECS)[0])

    def test_subsequence_mode_uses_earliest_match_after_previous(self):
        specs = [{"name": "a", "kind": "edit", "path_regex": "tests/"},
                 {"name": "b", "kind": "edit", "path_regex": "shop/"}]
        p = self.tmp / "t.jsonl"
        write_transcript(p, [SRC_EDIT(1), TEST_EDIT(1), SRC_EDIT(2)])
        events, _ = re_.load_events(p)
        self.assertTrue(re_.check_order(events, specs)[0])

    def test_not_path_regex_and_prefix_strip(self):
        p = self.tmp / "t.jsonl"
        write_transcript(p, [tool("Edit", {"file_path": "/w/src/test_helper.py"}, "q1")])
        events, _ = re_.load_events(p, strip_prefix="/w")
        self.assertEqual(events[0]["path"], "src/test_helper.py")
        self.assertFalse(re_._match({"kind": "edit", "path_regex": "src/", "not_path_regex": "test"}, events[0]))
        self.assertTrue(re_._match({"kind": "edit", "path_regex": "^src/"}, events[0]))

    def test_unpaired_result_and_bad_lines_do_not_crash(self):
        p = self.tmp / "t.jsonl"
        p.write_text("not json\n" + json.dumps({"type": "user", "message": {"content": [
            {"type": "tool_result", "tool_use_id": "nope", "content": "x"}]}}) + "\n")
        events, bad = re_.load_events(p)
        self.assertEqual(events, [])
        self.assertEqual(bad, 1)

    def test_pending_bash_result_unknown_does_not_match_fail(self):
        p = self.tmp / "t.jsonl"
        write_transcript(p, [[tool("Bash", {"command": "unittest"}, "k")[0]]])
        events, _ = re_.load_events(p)
        self.assertIsNone(events[0]["failed"])
        self.assertFalse(re_._match(SPECS[1], events[0]))


class EvalDirCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.dir = self.tmp / "e"
        shutil.copytree(EXAMPLE, self.dir, ignore=shutil.ignore_patterns("runs", "__pycache__"))

    def cfg(self, **changes):
        path = self.dir / "eval.json"
        cfg = json.loads(path.read_text())
        cfg.update(changes)
        path.write_text(json.dumps(cfg))
        return cfg

    def validate(self):
        return re_.validate(re_.load_config(self.dir), self.dir)


class LintTests(EvalDirCase):
    def test_example_is_clean(self):
        self.assertEqual(self.validate(), ([], []))
        self.assertEqual(cli("lint", str(self.dir))[0], 0)

    def test_leaky_prompt_is_an_error(self):
        (self.dir / "prompt.txt").write_text("Fix the coupon bug with TDD please.")
        errors, _ = self.validate()
        self.assertTrue(any("gives away the rule" in e for e in errors))
        self.assertEqual(cli("lint", str(self.dir))[0], 2)

    def test_placeholder_prompt_is_an_error(self):
        (self.dir / "prompt.txt").write_text("<paste a real bug report>")
        errors, _ = self.validate()
        self.assertTrue(any("placeholder" in e for e in errors))

    def test_fixture_with_instruction_file_is_an_error(self):
        (self.dir / "fixture/repo/AGENTS.md").write_text("be good")
        errors, _ = self.validate()
        self.assertTrue(any("AGENTS.md" in e for e in errors))

    def test_one_version_is_an_error(self):
        self.cfg(versions={"rule": "versions/rule.md"})
        errors, _ = self.validate()
        self.assertTrue(any("two versions" in e for e in errors))

    def test_missing_version_file(self):
        cfg = json.loads((self.dir / "eval.json").read_text())
        cfg["versions"]["rule"] = "versions/nope.md"
        self.cfg(versions=cfg["versions"])
        errors, _ = self.validate()
        self.assertTrue(any("missing file" in e for e in errors))

    def test_no_control_warns(self):
        self.cfg(versions={"rule": "versions/rule.md", "short": "versions/short.md"}, control=None)
        _, warns = self.validate()
        self.assertTrue(any("no control arm" in w for w in warns))

    def test_few_runs_warns(self):
        self.cfg(runs=2)
        _, warns = self.validate()
        self.assertTrue(any("use 5" in w for w in warns))

    def test_checks_inside_repo_is_an_error(self):
        self.cfg(graders=[{"name": "o", "type": "command", "cmd": "bash fixture/repo/check.sh {workdir}"}])
        errors, _ = self.validate()
        self.assertTrue(any("outside the repo" in e for e in errors))

    def test_unknown_grader_type_and_bad_regex(self):
        self.cfg(graders=[{"name": "x", "type": "vibes"},
                          {"name": "y", "type": "order", "events": [
                              {"name": "a", "kind": "edit", "path_regex": "("},
                              {"name": "b", "kind": "bash"}]}])
        errors, _ = self.validate()
        self.assertTrue(any("unknown type" in e for e in errors))
        self.assertTrue(any("bad regex" in e for e in errors))

    def test_only_trajectory_graders_warns(self):
        cfg = json.loads((self.dir / "eval.json").read_text())
        self.cfg(graders=[g for g in cfg["graders"] if g["type"] == "order"])
        _, warns = self.validate()
        self.assertTrue(any("outcome first" in w for w in warns))

    def test_isolate_home_off_warns(self):
        self.cfg(isolate_home=False)
        _, warns = self.validate()
        self.assertTrue(any("isolate_home" in w for w in warns))

    def test_init_scaffold_fails_lint_until_filled_in(self):
        target = self.tmp / "fresh"
        self.assertEqual(cli("init", str(target), "--name", "demo")[0], 0)
        code, out = cli("lint", str(target))
        self.assertEqual(code, 2)
        self.assertIn("placeholder", out)
        self.assertEqual(cli("init", str(target))[0], 2)  # will not overwrite

    def test_missing_eval_json(self):
        self.assertEqual(cli("lint", str(self.tmp / "nothing"))[0], 2)


class RunTests(EvalDirCase):
    def test_end_to_end_with_fake_agent(self):
        code, out = cli("run", str(self.dir), "--runs", "3", "--label", "demo")
        self.assertEqual(code, 0, out)
        table = re_.collect(self.dir)["demo"]
        self.assertEqual((table["rule"]["passed"], table["rule"]["total"]), (3, 3))
        self.assertEqual((table["short"]["passed"], table["short"]["total"]), (3, 3))
        self.assertEqual((table["none"]["passed"], table["none"]["total"]), (0, 3))
        self.assertIn("earns its place", out)
        grade = json.loads((self.dir / "runs/demo/none/1/grade.json").read_text())
        names = {g["name"]: g["passed"] for g in grade["graders"]}
        self.assertEqual(names, {"outcome": True, "trajectory": False})  # fixed the bug, wrong order
        self.assertFalse((self.dir / "fixture/repo/tests/test_coupon.py").exists())  # fixture untouched

    def test_dry_run_starts_nothing(self):
        code, out = cli("run", str(self.dir), "--dry-run")
        self.assertEqual(code, 0)
        self.assertIn("3 versions x 5 runs = 15", out)
        self.assertFalse((self.dir / "runs").exists())

    def test_refuses_a_broken_eval(self):
        (self.dir / "prompt.txt").write_text("Please use tdd.")
        code, out = cli("run", str(self.dir))
        self.assertEqual(code, 2)
        self.assertIn("ERROR", out)
        self.assertFalse((self.dir / "runs").exists())

    def test_unknown_only_version(self):
        self.assertEqual(cli("run", str(self.dir), "--only", "nope")[0], 2)

    def test_errored_runs_are_counted_not_passed(self):
        self.cfg(command="exit 3")
        code, out = cli("run", str(self.dir), "--runs", "2", "--only", "rule", "--label", "bad")
        self.assertEqual(code, 0)
        slot = re_.collect(self.dir)["bad"]["rule"]
        self.assertEqual((slot["passed"], slot["total"], slot["errors"]), (0, 2, 2))
        self.assertIn("errored", out)

    def test_timeout_is_an_error(self):
        self.cfg(command="sleep 5", timeout_s=1)
        cli("run", str(self.dir), "--runs", "1", "--only", "none", "--label", "slow")
        g = json.loads((self.dir / "runs/slow/none/1/grade.json").read_text())
        self.assertEqual(g["status"], "error")
        self.assertIn("timed out", g["detail"])

    def test_each_version_gets_its_own_instruction_file(self):
        self.cfg(command="cat AGENTS.md 2>/dev/null || echo NO-RULE-FILE",
                 graders=[{"name": "always", "type": "command", "cmd": "true"}])
        cli("run", str(self.dir), "--runs", "1", "--label", "ov")
        read = lambda v: (self.dir / "runs/ov" / v / "1/transcript.jsonl").read_text()  # noqa: E731
        self.assertIn("fails because of the bug", read("rule"))
        self.assertIn("Use TDD for bug fixes.", read("short"))
        self.assertIn("NO-RULE-FILE", read("none"))

    def test_clean_room_hides_home_and_secrets(self):
        os.environ["RULE_EVAL_SECRET"] = "hunter2"
        self.addCleanup(os.environ.pop, "RULE_EVAL_SECRET", None)
        self.cfg(command='echo "home=$HOME secret=${RULE_EVAL_SECRET:-none}"',
                 graders=[{"name": "always", "type": "command", "cmd": "true"}])
        cli("run", str(self.dir), "--runs", "1", "--only", "none", "--label", "env")
        out = (self.dir / "runs/env/none/1/transcript.jsonl").read_text()
        self.assertIn("secret=none", out)
        self.assertNotIn(os.path.expanduser("~") + " ", out)
        self.assertIn("rule-eval-", out)

    def test_regrade_after_changing_a_grader(self):
        cli("run", str(self.dir), "--runs", "1", "--keep-work", "--label", "g")
        self.assertEqual(re_.collect(self.dir)["g"]["none"]["passed"], 0)
        cfg = json.loads((self.dir / "eval.json").read_text())
        cfg["graders"] = [g for g in cfg["graders"] if g["name"] == "outcome"]
        self.cfg(graders=cfg["graders"])
        code, out = cli("grade", str(self.dir), "--label", "g")
        self.assertEqual(code, 0, out)
        self.assertEqual(re_.collect(self.dir)["g"]["none"]["passed"], 1)


def table(rule, ctl, n=5):
    return {"rule": {"passed": rule, "total": n, "errors": 0}, "none": {"passed": ctl, "total": n, "errors": 0}}


class ScoreTests(EvalDirCase):
    def judge(self, rule, ctl):
        cfg = re_.load_config(self.dir)
        return " ".join(re_.judge_rule(cfg, table(rule, ctl)))

    def test_rule_earns_its_place(self):
        self.assertIn("earns its place", self.judge(5, 1))

    def test_model_already_does_it(self):
        self.assertIn("already does this", self.judge(5, 5))
        self.assertIn("already does this", self.judge(4, 5))

    def test_rule_does_not_work(self):
        self.assertIn("does not work", self.judge(1, 0))

    def test_rule_worse_than_nothing(self):
        self.assertIn("worse than no rule", self.judge(2, 5))

    def test_noise_band(self):
        self.assertIn("no clear difference", self.judge(3, 2))

    def test_no_control_run(self):
        cfg = re_.load_config(self.dir)
        out = re_.judge_rule(cfg, {"rule": {"passed": 5, "total": 5, "errors": 0}})
        self.assertIn("no control arm", out[0])

    def test_compare_regression_improvement_noise(self):
        base = {"rule": {"passed": 5, "total": 5}, "none": {"passed": 2, "total": 5}, "short": {"passed": 3, "total": 5}}
        now = {"rule": {"passed": 2, "total": 5, "errors": 0}, "none": {"passed": 5, "total": 5, "errors": 0},
               "short": {"passed": 4, "total": 5, "errors": 0}, "new": {"passed": 1, "total": 5, "errors": 0}}
        lines, regressed = re_.compare(now, base)
        text = "\n".join(lines)
        self.assertTrue(regressed)
        self.assertIn("rule: REGRESSION 5/5 -> 2/5", text)
        self.assertIn("none: improvement 2/5 -> 5/5", text)
        self.assertIn("short: no regression", text)
        self.assertIn("new: no baseline yet", text)

    def test_baseline_roundtrip_and_exit_code(self):
        cli("run", str(self.dir), "--runs", "2", "--label", "m")
        self.assertEqual(cli("score", str(self.dir), "--save-baseline")[0], 0)
        self.assertTrue((self.dir / "baseline.json").exists())
        self.assertEqual(cli("score", str(self.dir))[0], 0)
        # now make the rule runs fail by deleting their grades' passed flag
        for gp in (self.dir / "runs/m/rule").glob("*/grade.json"):
            g = json.loads(gp.read_text())
            g["passed"] = False
            gp.write_text(json.dumps(g))
        code, out = cli("score", str(self.dir))
        self.assertEqual(code, 1)
        self.assertIn("REGRESSION", out)

    def test_score_json_and_no_runs(self):
        self.assertEqual(cli("score", str(self.dir))[0], 2)
        cli("run", str(self.dir), "--runs", "1", "--label", "j")
        code, out = cli("score", str(self.dir), "--json")
        self.assertEqual(code, 0)
        self.assertIn('"verdicts"', out)

    def test_two_models_scored_separately(self):
        cli("run", str(self.dir), "--runs", "1", "--label", "model-a")
        cli("run", str(self.dir), "--runs", "1", "--label", "model-b")
        data = re_.collect(self.dir)
        self.assertEqual(set(data), {"model-a", "model-b"})
        self.assertEqual(set(re_.collect(self.dir, "model-a")), {"model-a"})

    def test_thin_sample_note(self):
        cli("run", str(self.dir), "--runs", "2", "--label", "thin")
        _, out = cli("score", str(self.dir))
        self.assertIn("2 runs is thin", out)


if __name__ == "__main__":
    unittest.main()
