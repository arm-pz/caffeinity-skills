"""python -m unittest evals/test_feedback_gate.py   (from the skill folder)"""
import contextlib
import copy
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import feedback_gate as g  # noqa: E402

SOURCE = ROOT / "examples" / "first-try"


class Gate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name) / "work"
        shutil.copytree(SOURCE, self.dir)
        self.task = json.loads((self.dir / "task.json").read_text())
        self.lessons = [json.loads(x) for x in (self.dir / "lessons.jsonl").read_text().splitlines()]

    def review_again(self):
        """What an honest re-review does: rehash the files, then carry the new revision everywhere."""
        for f in self.task["files"]:
            f["sha256"] = g.sha256(self.dir / f["path"])
        new = g.revision_of(self.task, g.applicable(self.lessons, self.task["scopes"]))
        self.task["review"]["revision"] = new
        for entry in self.task["checks"] + list(self.task["lesson_results"].values()):
            for who in ("builder", "reviewer"):
                if who in entry:
                    entry[who]["revision"] = new

    def run_gate(self, run=True):
        (self.dir / "task.json").write_text(json.dumps(self.task))
        (self.dir / "lessons.jsonl").write_text("\n".join(json.dumps(x) for x in self.lessons))
        out, err = io.StringIO(), io.StringIO()
        args = ["gate", str(self.dir / "task.json"), "--lessons", str(self.dir / "lessons.jsonl")]
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = g.main(args + (["--run"] if run else []))
        return code, json.loads(out.getvalue()) if out.getvalue() else err.getvalue()

    def refuses(self, code, words):
        got, out = self.run_gate()
        self.assertEqual(got, code, out)
        self.assertIn(words, json.dumps(out) if isinstance(out, dict) else out)

    def test_example_is_ready(self):
        code, out = self.run_gate()
        self.assertEqual((code, out["problems"]), (g.READY, []))
        self.assertEqual(out["lessons_loaded"], ["first-try", "plain-first-minute"])
        self.assertIn("fresh-status (releases)", out["lessons_not_loaded"])

    def test_old_mistake_comes_back(self):
        # The live file regresses to the bug; the lesson from last time must stop it.
        shutil.copy(self.dir / "quiz_v1.py", self.dir / "quiz_v2.py")
        self.review_again()
        self.refuses(g.HOLD, "lesson first-try: failed with exit 1")

    def test_commands_need_run(self):
        code, out = self.run_gate(run=False)
        self.assertEqual((code, out["ran"]), (g.HOLD, []))

    def test_check_that_cannot_see_the_mistake(self):
        self.lessons[0]["control"][-1] = "quiz_v2.py"
        self.review_again()
        self.refuses(g.HOLD, "does not prove it catches")

    def test_control_that_cannot_start(self):
        self.lessons[0]["control"] = ["no-such-program-here"]
        self.review_again()
        self.refuses(g.HOLD, "does not prove it catches")

    def test_changed_file(self):
        with open(self.dir / "quiz_v2.py", "a") as f:
            f.write("\n# edited after review\n")
        self.refuses(g.HOLD, "file changed since it was recorded")

    def test_check_that_edits_the_file(self):
        self.task["checks"].append({"id": "C2", "claim": "x", "check": [
            "{python}", "-c", "open('quiz_v2.py','a').write('#')"]})
        self.review_again()
        self.refuses(g.HOLD, "file changed while the checks ran")

    def test_new_files_need_a_new_review(self):
        (self.dir / "new.txt").write_text("new")
        self.task["files"].append({"path": "new.txt", "sha256": g.sha256(self.dir / "new.txt")})
        self.refuses(g.HOLD, "the review is not for this version")

    def test_missing_file(self):
        (self.dir / "quiz_v2.py").unlink()
        self.refuses(g.HOLD, "file missing")

    def test_self_review(self):
        self.task["review"]["reviewer"] = "  agent   a "
        self.refuses(g.HOLD, "the reviewer is the builder")

    def test_no_review(self):
        del self.task["review"]
        self.refuses(g.HOLD, "no reviewer")

    def test_disagreement(self):
        self.task["review"]["disagreements"] = ["the wording is confusing"]
        self.refuses(g.HOLD, "open disagreements")

    def test_judgement_needs_the_reviewer(self):
        del self.task["checks"][0]["reviewer"]
        self.refuses(g.HOLD, "C1: reviewer result is missing")

    def test_judgement_lesson_cannot_be_skipped(self):
        self.task["lesson_results"] = {}
        self.refuses(g.HOLD, "lesson plain-first-minute: builder result is missing")

    def test_result_without_evidence(self):
        self.task["checks"][0]["builder"]["evidence"] = " "
        self.refuses(g.HOLD, "gave no evidence")

    def test_result_for_an_old_version(self):
        self.task["checks"][0]["reviewer"]["revision"] = "old"
        self.refuses(g.HOLD, "result is for another version")

    def test_score_does_not_help(self):
        self.task["score"] = 10
        self.task["checks"][0]["reviewer"]["result"] = "unknown"
        self.refuses(g.HOLD, "reviewer result is unknown")

    def test_blocking_gap(self):
        del self.task["gaps"][0]["blocks"]
        self.refuses(g.STOP, "needs five volunteers")

    def test_last_round(self):
        self.task["round"] = 3
        self.assertEqual(self.run_gate()[0], g.READY)
        self.task["review"]["verdict"] = "fail"
        self.refuses(g.STOP, "round 3 of 3 used")

    def test_past_the_limit(self):
        self.task["round"] = 4
        self.refuses(g.STOP, "round 4 of 3 used")

    def test_scope_all_always_loads(self):
        self.lessons[2]["scope"] = "All"
        self.review_again()
        self.refuses(g.HOLD, "lesson fresh-status")

    def test_retired_lesson(self):
        self.lessons[1]["retired"] = "the owner, 2027-01-10: lesson moved"
        self.review_again()
        code, out = self.run_gate()
        self.assertEqual(code, g.READY)
        self.assertNotIn("plain-first-minute", out["lessons_loaded"])
        self.lessons[1]["retired"] = True
        self.refuses(g.BAD, "retired must say who")

    def test_check_that_deletes_the_file(self):
        (self.dir / "page.html").write_text("hello")
        self.task["files"].append({"path": "page.html", "sha256": ""})
        self.task["checks"].append({"id": "C2", "claim": "x", "check": [
            "{python}", "-c", "import os; os.remove('page.html')"]})
        self.review_again()
        self.refuses(g.HOLD, "file changed while the checks ran: page.html")

    def test_check_weakened_after_review(self):
        self.lessons[0]["check"] = ["{python}", "-c", "pass"]
        self.refuses(g.HOLD, "the review is not for this version")

    def test_check_script_swapped_after_review(self):
        (self.dir / "check_first_try.py").write_text("")
        self.refuses(g.HOLD, "file changed since it was recorded: check_first_try.py")

    def test_check_script_not_listed(self):
        self.task["files"] = [f for f in self.task["files"] if f["path"] != "check_first_try.py"]
        self.review_again()
        self.refuses(g.HOLD, "uses check_first_try.py, which is not listed")

    def test_other_ways_to_name_a_script(self):
        (self.dir.parent / "outside.py").write_text("")
        (self.dir / "mychk.py").write_text("")
        (self.dir / "tests").mkdir()
        (self.dir / "tests" / "test_a.py").write_text("")
        for args, name in ((["../outside.py"], "../outside.py"), (["-m", "mychk"], "mychk.py"),
                           (["-c", "pass", "tests"], "test_a.py")):
            self.lessons[0]["check"] = ["{python}", "-B"] + args
            self.review_again()
            code, out = self.run_gate()
            self.assertEqual(code, g.HOLD, args)
            self.assertTrue(any(name in p and "not listed" in p for p in out["problems"]), out)

    def test_gap_switched_off_after_review(self):
        self.task["gaps"][0]["blocks"] = True
        self.review_again()
        self.task["gaps"][0]["blocks"] = False
        self.refuses(g.HOLD, "the review is not for this version")

    def test_control_with_a_syntax_error(self):
        (self.dir / "quiz_v1.py").write_text("def (")
        (self.dir / "bad.py").write_text("def (")
        self.task["files"].append({"path": "bad.py", "sha256": ""})
        for control in (["{python}", "bad.py"], ["{python}", "-m", "nosuchmod"]):
            self.lessons[0]["control"] = control
            self.review_again()
            self.refuses(g.HOLD, "does not prove it catches")

    def test_written_fail_is_not_lost(self):
        fail = {"reviewer": {"result": "fail", "evidence": "still wrong"}}
        self.task["lesson_results"]["First-Try"] = fail
        self.review_again()
        self.refuses(g.HOLD, "lesson first-try: reviewer result is fail")
        self.task["lesson_results"]["typo"] = self.task["lesson_results"].pop("First-Try")
        self.refuses(g.HOLD, "typo, which is not a known lesson")
        self.task["lesson_results"] = {"first-try": "fail"}
        self.refuses(g.BAD, "lesson_results must map")

    def test_broken_text_is_bad_input(self):
        self.task["files"][0]["path"] = "\ud800"
        self.assertIn(self.run_gate()[0], (g.BAD, g.HOLD))
        (self.dir / "task.json").write_text("[" * 200000)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(g.main(["gate", str(self.dir / "task.json"), "--lessons",
                                     str(self.dir / "lessons.jsonl")]), g.BAD)

    def test_disagreements_left_out(self):
        del self.task["review"]["disagreements"]
        self.refuses(g.HOLD, "did not say there are none")

    def test_reviewer_fail_beats_a_passing_command(self):
        self.task["lesson_results"]["first-try"] = {"reviewer": {"result": "fail", "evidence": "still wrong"}}
        self.review_again()
        self.refuses(g.HOLD, "lesson first-try: reviewer result is fail")

    def test_control_that_crashes(self):
        self.lessons[0]["control"] = ["{python}", "-c", "import no_such_module_here"]
        self.review_again()
        self.refuses(g.HOLD, "does not prove it catches")

    def test_odd_characters(self):
        # Output must survive a console that is not UTF-8, and U+2028 is legal inside JSON text.
        self.lessons[2]["retired"] = "owner\u2028\u0b85"
        (self.dir / "lessons.jsonl").write_text(
            "\n".join(json.dumps(x, ensure_ascii=False) for x in self.lessons), encoding="utf-8")
        p = subprocess.run([sys.executable, str(ROOT / "scripts" / "feedback_gate.py"), "gate",
                            str(self.dir / "task.json"), "--lessons", str(self.dir / "lessons.jsonl"), "--run"],
                           stdout=subprocess.PIPE, env=dict(os.environ, PYTHONIOENCODING="cp1252"))
        self.assertEqual((p.returncode, json.loads(p.stdout)["verdict"]), (g.READY, "READY"))

    def test_timeout(self):
        self.assertEqual(g.execute(["{python}", "-c", "import time; time.sleep(5)"], self.dir, 1)[0], None)

    def test_bad_input(self):
        good = copy.deepcopy(self.task)
        for change in ({"checks": []}, {"scopes": []}, {"round": 0}, {"round": True}, {"files": "x"},
                       {"gaps": ["x"]}, {"gaps": [{"what": "a", "needs": "b", "blocks": None}]},
                       {"checks": [{"id": "a", "claim": "b", "check": ["a\0b"]}]}, {"builder": ""}, {"checks": [{"id": "a", "claim": "b", "check": "rm x"}]},
                       {"checks": [good["checks"][0], good["checks"][0]]}):
            self.task = dict(good, **change)
            self.assertEqual(self.run_gate()[0], g.BAD, change)
        self.task = good
        self.lessons.append(dict(self.lessons[0], id=" FIRST-TRY "))
        self.refuses(g.BAD, "duplicate lesson id")

    def test_load_prints_only_what_applies(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            g.main(["load", str(self.dir / "lessons.jsonl"), "--scope", "releases"])
        self.assertEqual([x["id"] for x in json.loads(out.getvalue())], ["fresh-status"])


if __name__ == "__main__":
    unittest.main()
