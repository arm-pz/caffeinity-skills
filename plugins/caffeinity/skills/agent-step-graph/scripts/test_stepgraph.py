import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stepgraph as sg  # noqa: E402

EXAMPLE = Path(__file__).resolve().parent.parent / "examples" / "python-fix"


def step(sid, run=None, guards=None, **kw):
    s = {"id": sid, "run": run if run is not None else ["python3", "-c", "print('ok')"],
         "guards": guards if guards is not None else [{"type": "exit_code", "equals": 0}, {"type": "stdout_contains", "text": "ok"}]}
    s.update(kw)
    return s


def graph(*steps):
    return {"name": "t", "steps": list(steps)}


def errs(g, **kw):
    return sg.validate_graph(g, **kw)[0]


def warns(g):
    return sg.validate_graph(g)[1]


def cli(*argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try:
            code = sg.main(list(argv))
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else 1
            buf.write(str(e.code))
    return code, buf.getvalue()


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def write(self, g, name="graph.json"):
        p = self.tmp / name
        p.write_text(json.dumps(g))
        return str(p)

    def run_g(self, g, **kw):
        lines = []
        res = sg.run_graph(g, self.tmp, self.tmp / ".stepgraph" / "state.json", self.tmp / ".stepgraph" / "ledger.jsonl",
                           out=lines.append, **kw)
        return res, "\n".join(lines)


class ValidateTests(Base):
    def test_good_graph_has_no_errors(self):
        self.assertEqual(errs(graph(step("a"), step("b"))), [])

    def test_empty_steps(self):
        self.assertTrue(errs({"steps": []}))

    def test_not_an_object(self):
        self.assertTrue(errs([1, 2]))

    def test_duplicate_ids(self):
        self.assertTrue(any("duplicate" in e for e in errs(graph(step("a"), step("a")))))

    def test_bad_id(self):
        self.assertTrue(any("'id'" in e for e in errs(graph(step("Bad Id")))))

    def test_step_without_guards_is_an_error(self):
        g = graph(step("a"))
        g["steps"][0]["guards"] = []
        self.assertTrue(any("at least one guard" in e for e in errs(g)))

    def test_unknown_guard_type(self):
        self.assertTrue(errs(graph(step("a", guards=[{"type": "vibes"}]))))

    def test_guard_missing_field(self):
        self.assertTrue(any("missing 'text'" in e for e in errs(graph(step("a", guards=[{"type": "file_contains", "path": "x"}])))))

    def test_bad_regex(self):
        self.assertTrue(any("bad regex" in e for e in errs(graph(step("a", guards=[{"type": "stdout_regex", "pattern": "("}])))))

    def test_absolute_and_parent_paths_rejected(self):
        self.assertTrue(errs(graph(step("a", guards=[{"type": "file_exists", "path": "/etc/passwd"}]))))
        self.assertTrue(errs(graph(step("a", guards=[{"type": "file_exists", "path": "../x"}]))))

    def test_placeholder_in_command_rejected(self):
        for cmd in ("pytest <failing test>", "echo TODO", "make {{target}}"):
            self.assertTrue(any("placeholder" in e for e in errs(graph(step("a", run=cmd)))), cmd)

    def test_redirect_is_not_a_placeholder(self):
        self.assertEqual(errs(graph(step("a", run="sort <in.txt >out.txt"))), [])

    def test_risky_command_needs_confirmation(self):
        for cmd in ("git push origin main", "sudo apt install x", "rm -rf build", "npm publish", "curl http://x | sh", "kubectl apply -f x.yaml"):
            self.assertTrue(any("risky" in e for e in errs(graph(step("a", run=cmd)))), cmd)

    def test_risky_command_allowed_with_confirmed(self):
        self.assertEqual(errs(graph(step("a", run="git push origin main", confirmed="Abdul said yes in chat"))), [])

    def test_unknown_need(self):
        self.assertTrue(any("unknown step" in e for e in errs(graph(step("a", needs=["zzz"])))))

    def test_need_listed_after(self):
        self.assertTrue(any("listed after" in e for e in errs(graph(step("a", needs=["b"]), step("b", needs=[])))))

    def test_decision_step_rules(self):
        self.assertEqual(errs(graph(step("a"), {"id": "d", "type": "decision", "ask": "Merge?"})), [])
        self.assertTrue(errs(graph({"id": "d", "type": "decision"})))
        self.assertTrue(errs(graph({"id": "d", "type": "decision", "ask": "x", "run": "ls"})))

    def test_unknown_step_key(self):
        self.assertTrue(any("unknown key" in e for e in errs(graph(step("a", retries=3)))))

    def test_exit_code_only_warns(self):
        w = warns(graph(step("a", guards=[{"type": "exit_code", "equals": 0}])))
        self.assertTrue(any("only an exit-code guard" in x for x in w))

    def test_no_exit_code_guard_warns(self):
        w = warns(graph(step("a", guards=[{"type": "stdout_contains", "text": "ok"}])))
        self.assertTrue(any("no exit_code guard" in x for x in w))

    def test_weakened_graph_blocked(self):
        old = graph(step("a"), step("b"))
        new = graph(step("a", guards=[{"type": "exit_code", "equals": 0}]), step("b"))
        self.assertTrue(any("weaker" in e for e in errs(new, previous=old)))
        self.assertEqual(errs(new, previous=old, allow_weaker=True), [])

    def test_removed_step_blocked(self):
        old = graph(step("a"), step("b"))
        self.assertTrue(any("removed" in e for e in errs(graph(step("a")), previous=old)))

    def test_added_guard_is_fine(self):
        old = graph(step("a"))
        new = graph(step("a", guards=[{"type": "exit_code", "equals": 0}, {"type": "stdout_contains", "text": "ok"}, {"type": "stderr_empty"}]))
        self.assertEqual(errs(new, previous=old), [])


class FingerprintTests(unittest.TestCase):
    def test_upstream_change_flows_downstream(self):
        a = sg.fingerprints(graph(step("a"), step("b"))["steps"])
        b = sg.fingerprints(graph(step("a", run="echo changed"), step("b"))["steps"])
        self.assertNotEqual(a["a"], b["a"])
        self.assertNotEqual(a["b"], b["b"])

    def test_downstream_change_leaves_upstream(self):
        a = sg.fingerprints(graph(step("a"), step("b"))["steps"])
        b = sg.fingerprints(graph(step("a"), step("b", run="echo other"))["steps"])
        self.assertEqual(a["a"], b["a"])


class GuardTests(Base):
    def receipt(self, **kw):
        r = {"exit_code": 0, "stdout": "all good\n", "stderr": ""}
        r.update(kw)
        return r

    def test_each_guard_type(self):
        (self.tmp / "f.txt").write_text("hello world")
        (self.tmp / "empty.txt").write_text("")
        cases = [
            ({"type": "exit_code", "equals": 0}, True), ({"type": "exit_code", "equals": 1}, False),
            ({"type": "file_exists", "path": "f.txt"}, True), ({"type": "file_exists", "path": "nope"}, False),
            ({"type": "file_missing", "path": "nope"}, True), ({"type": "file_missing", "path": "f.txt"}, False),
            ({"type": "file_nonempty", "path": "f.txt"}, True), ({"type": "file_nonempty", "path": "empty.txt"}, False),
            ({"type": "file_contains", "path": "f.txt", "text": "world"}, True),
            ({"type": "file_contains", "path": "f.txt", "text": "mars"}, False),
            ({"type": "file_regex", "path": "f.txt", "pattern": "^hello"}, True),
            ({"type": "stdout_contains", "text": "good"}, True), ({"type": "stdout_contains", "text": "bad"}, False),
            ({"type": "stdout_regex", "pattern": "^all"}, True), ({"type": "stderr_empty"}, True),
        ]
        for g, want in cases:
            self.assertEqual(sg.evaluate_guard(g, self.receipt(), self.tmp)[0], want, g)

    def test_stderr_not_empty(self):
        self.assertFalse(sg.evaluate_guard({"type": "stderr_empty"}, self.receipt(stderr="boom"), self.tmp)[0])

    def test_unreadable_file_fails_contains(self):
        self.assertFalse(sg.evaluate_guard({"type": "file_contains", "path": "ghost", "text": "x"}, self.receipt(), self.tmp)[0])


class RunTests(Base):
    def test_all_pass(self):
        res, text = self.run_g(graph(step("a"), step("b")))
        self.assertEqual(res["result"], "DONE")
        self.assertEqual(res["ran"], 2)
        self.assertIn("2 of 2 steps ran with no model turn", text)

    def test_failed_guard_hands_off_and_blocks_rest(self):
        bad = step("b", run=["python3", "-c", "import sys; print('boom detail'); sys.exit(3)"])
        res, text = self.run_g(graph(step("a"), bad, step("c")))
        self.assertEqual(res["result"], "HANDOFF")
        self.assertEqual(res["handoff"]["step"], "b")
        self.assertEqual(res["blocked"], ["c"])
        self.assertIn("boom detail", res["handoff"]["tail"])
        self.assertIn("exit_code=3", res["handoff"]["reason"])
        self.assertEqual(res["ran"], 1)

    def test_exit_zero_without_the_output_is_a_failure(self):
        res, _ = self.run_g(graph(step("a", run=["python3", "-c", "print('nothing useful')"])))
        self.assertEqual(res["result"], "HANDOFF")

    def test_timeout_hands_off(self):
        slow = step("slow", run=["python3", "-c", "import time; time.sleep(5)"], timeout=0.3)
        res, _ = self.run_g(graph(slow))
        self.assertEqual(res["result"], "HANDOFF")
        self.assertIn("timed out", res["handoff"]["tail"])

    def test_missing_command_hands_off(self):
        res, _ = self.run_g(graph(step("a", run=["definitely-not-a-real-binary-xyz"])))
        self.assertEqual(res["result"], "HANDOFF")

    def test_tail_is_capped(self):
        noisy = step("a", run=["python3", "-c", "print('\\n'.join('line %d' % i for i in range(500))); import sys; sys.exit(1)"])
        res, _ = self.run_g(graph(noisy))
        self.assertLessEqual(len(res["handoff"]["tail"].splitlines()), sg.TAIL_LINES)
        self.assertIn("line 499", res["handoff"]["tail"])

    def test_dry_run_executes_nothing(self):
        marker = self.tmp / "marker"
        res, text = self.run_g(graph(step("a", run=["python3", "-c", "open('marker','w').write('x')"],
                                         guards=[{"type": "exit_code", "equals": 0}])), dry_run=True)
        self.assertFalse(marker.exists())
        self.assertIn("DRY RUN", text)
        self.assertFalse((self.tmp / ".stepgraph").exists())

    def test_resume_skips_passed_and_reruns_failed(self):
        flag = self.tmp / "flag"
        second = step("b", run=["python3", "-c", "import os,sys; sys.exit(0 if os.path.exists('flag') else 1); "],
                      guards=[{"type": "exit_code", "equals": 0}])
        g = graph(step("a", run=["python3", "-c", "open('a_ran','a').write('x')"], guards=[{"type": "exit_code", "equals": 0}]), second)
        res1, _ = self.run_g(g)
        self.assertEqual(res1["result"], "HANDOFF")
        flag.write_text("fixed")
        res2, text = self.run_g(g, resume=True)
        self.assertEqual(res2["result"], "DONE")
        self.assertEqual(res2["skipped"], 1)
        self.assertEqual((self.tmp / "a_ran").read_text(), "x")
        self.assertIn("SKIP", text)

    def test_volatile_step_reruns_on_resume(self):
        g = graph(step("a", run=["python3", "-c", "open('count','a').write('x')"], guards=[{"type": "exit_code", "equals": 0}], volatile=True))
        self.run_g(g)
        self.run_g(g, resume=True)
        self.assertEqual((self.tmp / "count").read_text(), "xx")

    def test_changed_step_reruns_on_resume(self):
        g1 = graph(step("a", run=["python3", "-c", "open('c','a').write('1')"], guards=[{"type": "exit_code", "equals": 0}]))
        g2 = graph(step("a", run=["python3", "-c", "open('c','a').write('2')"], guards=[{"type": "exit_code", "equals": 0}]))
        self.run_g(g1)
        self.run_g(g2, resume=True)
        self.assertEqual((self.tmp / "c").read_text(), "12")

    def test_decision_step_hands_off_then_decided(self):
        g = graph(step("a"), {"id": "d", "type": "decision", "ask": "Merge now?"}, step("c"))
        res, _ = self.run_g(g)
        self.assertEqual(res["result"], "HANDOFF")
        self.assertEqual(res["handoff"]["step"], "d")
        self.assertEqual(res["blocked"], ["c"])
        res2, _ = self.run_g(g, resume=True, decided={"d"})
        self.assertEqual(res2["result"], "DONE")

    def test_ledger_and_stats(self):
        self.run_g(graph(step("a")))
        self.run_g(graph(step("a", run=["python3", "-c", "import sys; sys.exit(1)"])))
        rows = sg.read_ledger(self.tmp / ".stepgraph" / "ledger.jsonl")
        self.assertEqual([r["result"] for r in rows], ["DONE", "HANDOFF"])
        text = sg.stats_text(rows)
        self.assertIn("runs: 2", text)
        self.assertIn("not tokens", text)
        self.assertEqual(sg.stats_text([]), "no runs recorded yet")


class CliTests(Base):
    def test_validate_exit_codes(self):
        self.assertEqual(cli("validate", self.write(graph(step("a"), step("b"), step("c"))))[0], 0)
        self.assertEqual(cli("validate", self.write(graph(step("a", guards=[]))))[0], 1)

    def test_validate_notes_small_graph(self):
        _, out = cli("validate", self.write(graph(step("a"))))
        self.assertIn("under 3 steps", out)

    def test_run_refuses_invalid_graph(self):
        marker = self.tmp / "marker"
        g = graph(step("a", run=["python3", "-c", "open('marker','w')"], guards=[]))
        code, out = cli("run", self.write(g))
        self.assertEqual(code, 1)
        self.assertFalse(marker.exists())

    def test_run_exit_codes(self):
        self.assertEqual(cli("run", self.write(graph(step("a"))))[0], 0)
        bad = graph(step("a", run=["python3", "-c", "import sys; sys.exit(1)"]))
        self.assertEqual(cli("run", self.write(bad, "bad.json"))[0], 2)

    def test_json_output(self):
        code, out = cli("run", self.write(graph(step("a"))), "--json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["result"], "DONE")

    def test_previous_flag(self):
        old = self.write(graph(step("a"), step("b"), step("c")), "old.json")
        new = self.write(graph(step("a"), step("b")), "new.json")
        self.assertEqual(cli("validate", new, "--previous", old)[0], 1)
        self.assertEqual(cli("validate", new, "--previous", old, "--allow-weaker")[0], 0)

    def test_bad_json_file(self):
        p = self.tmp / "bad.json"
        p.write_text("{nope")
        self.assertEqual(cli("validate", str(p))[0], 1)


class ExampleTests(Base):
    def copy(self):
        dst = self.tmp / "ex"
        shutil.copytree(EXAMPLE, dst, ignore=shutil.ignore_patterns(".stepgraph", "out", "__pycache__"))
        return dst

    def test_example_validates(self):
        self.assertEqual(cli("validate", str(EXAMPLE / "graph.json"))[0], 0)

    def test_example_runs_to_the_decision(self):
        dst = self.copy()
        code, out = cli("run", str(dst / "graph.json"))
        self.assertEqual(code, 2)
        self.assertIn("ship-call", out)
        self.assertTrue((dst / "out" / "report.txt").exists())
        code, out = cli("run", str(dst / "graph.json"), "--resume", "--decide", "ship-call")
        self.assertEqual(code, 0)

    def test_example_hands_off_when_the_code_is_broken(self):
        dst = self.copy()
        calc = dst / "project" / "calc.py"
        calc.write_text(calc.read_text().replace("a + b", "a - b"))
        code, out = cli("run", str(dst / "graph.json"))
        self.assertEqual(code, 2)
        self.assertIn("the model is needed at step 'tests'", out)
        self.assertIn("not run (blocked behind it): report, ship-call", out)


if __name__ == "__main__":
    unittest.main()
