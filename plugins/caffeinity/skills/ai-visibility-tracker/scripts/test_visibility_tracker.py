#!/usr/bin/env python3
"""Tests for visibility_tracker.py. Standard library only."""
import contextlib
import csv
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import visibility_tracker as vt  # noqa: E402


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = vt.main(argv)
    return code, out.getvalue(), err.getvalue()


QUESTIONS = [f"buyer question number {i}" for i in range(1, 31)]


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.ws = self.root / "ws"
        qf = self.root / "questions.txt"
        qf.write_text("\n".join(QUESTIONS) + "\n", encoding="utf-8")
        code, _, err = run(["init", str(self.ws), "--brand", "Acme", "--alias", "Acme CRM",
                            "--competitors", "Beta:Beta Inc|BetaCRM,Gamma", "--questions", str(qf),
                            "--brand-domain", "https://www.acme.com/"])
        self.assertEqual(code, 0, err)

    def tearDown(self):
        self.tmp.cleanup()

    def write_jsonl(self, name, rows):
        p = self.root / name
        p.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
        return p

    def ingest(self, rows, name="runs.jsonl", extra=()):
        p = self.write_jsonl(name, rows)
        return run(["ingest", str(self.ws), str(p), *extra])

    def log(self):
        return vt.load_log(self.ws)


def row(qid, engine, date, text, urls=None, **kw):
    r = {"question_id": qid, "engine": engine, "date": date, "response_text": text}
    if urls is not None:
        r["cited_urls"] = urls
    r.update(kw)
    return r


class TestInit(Base):
    def test_workspace_files(self):
        for name in ("config.json", "questions.json", "runs", "reports"):
            self.assertTrue((self.ws / name).exists(), name)
        cfg = json.loads((self.ws / "config.json").read_text())
        self.assertEqual(cfg["brand"]["aliases"], ["Acme", "Acme CRM"])
        self.assertEqual(cfg["brand"]["domains"], ["acme.com"])
        self.assertEqual(cfg["competitors"][0]["aliases"], ["Beta", "Beta Inc", "BetaCRM"])
        qs = json.loads((self.ws / "questions.json").read_text())
        self.assertEqual(len(qs), 30)
        self.assertEqual(qs[0]["id"], "q01")

    def test_refuses_overwrite_without_force(self):
        code, _, err = run(["init", str(self.ws), "--brand", "Other"])
        self.assertEqual(code, 2)
        self.assertIn("already has config.json", err)

    def test_notes_question_count_outside_range(self):
        qf = self.root / "few.txt"
        qf.write_text("q07 | only one\n", encoding="utf-8")
        code, out, _ = run(["init", str(self.root / "small"), "--brand", "Acme", "--questions", str(qf)])
        self.assertEqual(code, 0)
        self.assertIn("25-50", out)
        qs = json.loads((self.root / "small" / "questions.json").read_text())
        self.assertEqual(qs, [{"id": "q07", "text": "only one"}])

    def test_json_and_csv_question_files(self):
        jf = self.root / "q.json"
        jf.write_text(json.dumps({"questions": [{"id": "a1", "text": "one"}, "two"]}))
        self.assertEqual(vt.read_questions_file(jf), [{"id": "a1", "text": "one"}, {"id": "q02", "text": "two"}])
        cf = self.root / "q.csv"
        cf.write_text("question_id,question\nq05,five\n")
        self.assertEqual(vt.read_questions_file(cf), [{"id": "q05", "text": "five"}])

    def test_template_rows(self):
        code, out, _ = run(["template", str(self.ws)])
        self.assertEqual(code, 0)
        with (self.ws / "runs" / "template.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 120)
        self.assertEqual(rows[0]["response_text"], "")


class TestValidation(Base):
    def test_rejects_invalid_engine_and_writes_nothing(self):
        code, out, _ = self.ingest([row("q01", "bing", "2026-10-05", "Acme")])
        self.assertEqual(code, 1)
        self.assertIn("invalid engine", out)
        self.assertEqual(self.log(), [])

    def test_rejects_missing_fields(self):
        code, out, _ = self.ingest([
            {"engine": "claude", "date": "2026-10-05", "response_text": "x"},
            {"question_id": "q01", "date": "2026-10-05", "response_text": "x"},
            {"question_id": "q01", "engine": "claude", "response_text": "x"},
            {"question_id": "q01", "engine": "claude", "date": "2026-10-05"},
        ])
        self.assertEqual(code, 1)
        for msg in ("missing question_id", "missing engine", "missing date", "missing response_text"):
            self.assertIn(msg, out)
        self.assertEqual(self.log(), [])

    def test_rejects_bad_date_and_unknown_question(self):
        code, out, _ = self.ingest([row("q01", "claude", "05/10/2026", "x"), row("q99", "claude", "2026-10-05", "x")])
        self.assertEqual(code, 1)
        self.assertIn("invalid date", out)
        self.assertIn("unknown question_id", out)

    def test_one_bad_row_blocks_whole_file_unless_skip_invalid(self):
        rows = [row("q01", "claude", "2026-10-05", "Acme"), row("q02", "bing", "2026-10-05", "Acme")]
        code, _, _ = self.ingest(rows)
        self.assertEqual(code, 1)
        self.assertEqual(self.log(), [])
        code, out, _ = self.ingest(rows, extra=("--skip-invalid",))
        self.assertEqual(code, 0)
        self.assertIn("invalid skipped 1", out)
        self.assertEqual(len(self.log()), 1)

    def test_engine_aliases_normalized(self):
        code, _, _ = self.ingest([row("q01", "ChatGPT", "2026-10-05", "a"), row("q01", "Google Gemini", "2026-10-05", "b"),
                                  row("q01", "PPLX", "2026-10-05", "c")])
        self.assertEqual(code, 0)
        self.assertEqual([r["engine"] for r in self.log()], ["chatgpt", "gemini", "perplexity"])

    def test_duplicate_runs_skipped_but_repeat_runs_kept(self):
        rows = [row("q01", "claude", "2026-10-05", "Acme wins")]
        self.ingest(rows)
        code, out, _ = self.ingest(rows)
        self.assertIn("duplicates skipped 1", out)
        self.ingest([row("q01", "claude", "2026-10-05", "Beta wins today")], name="again.jsonl")
        self.assertEqual(len(self.log()), 2)

    def test_csv_ingest_and_directory(self):
        d = self.ws / "runs"
        with (d / "week1.csv").open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["question_id", "engine", "date", "response_text", "cited_urls"])
            w.writerow(["q01", "perplexity", "2026-10-05", "Beta then Acme", "https://www.reddit.com/r/x | https://g2.com/y"])
        code, out, _ = run(["ingest", str(self.ws), str(d)])
        self.assertEqual(code, 0, out)
        logged = self.log()
        self.assertEqual(len(logged), 1)
        self.assertEqual(logged[0]["cited_domains"], ["reddit.com", "g2.com"])
        self.assertEqual(logged[0]["brand_rank"], 2)

    def test_structured_fields_without_text(self):
        code, out, _ = self.ingest([
            {"question_id": "q01", "engine": "gemini", "date": "2026-10-05", "brand_named": "no",
             "competitors_named": "BetaCRM", "cited_urls": ["https://youtube.com/watch?v=1"]},
            {"question_id": "q02", "engine": "gemini", "date": "2026-10-05", "brand_named": True, "brand_rank": 1},
        ])
        self.assertEqual(code, 0, out)
        a, b = self.log()
        self.assertFalse(a["brand_named"])
        self.assertEqual(a["competitors_named"], ["Beta"])
        self.assertEqual(a["winner"], "Beta")
        self.assertEqual(a["named_source"], "logged")
        self.assertTrue(b["brand_named"])
        self.assertEqual(b["winner"], "Acme")

    def test_unknown_winner_rejected(self):
        code, out, _ = self.ingest([row("q01", "claude", "2026-10-05", "x", winner="Delta")])
        self.assertEqual(code, 1)
        self.assertIn("winner", out)


class TestMatching(unittest.TestCase):
    def test_alias_case_insensitive(self):
        self.assertIsNotNone(vt.first_mention("we like ACME crm a lot", ["Acme CRM"]))

    def test_alias_word_boundary(self):
        self.assertIsNone(vt.first_mention("Acmecorp is unrelated", ["Acme"]))
        self.assertIsNotNone(vt.first_mention("Acme, the CRM", ["Acme"]))

    def test_alias_with_symbols(self):
        self.assertIsNotNone(vt.first_mention("Try C++ Builder today", ["C++"]))

    def test_domain_normalization(self):
        cases = {
            "https://WWW.Reddit.com/r/crm/comments/1": "reddit.com",
            "http://youtube.com:443/watch?v=abc": "youtube.com",
            "www.g2.com/categories/crm": "g2.com",
            "https://old.reddit.com/r/x": "reddit.com",
            "https://Example.COM./page": "example.com",
            "": None,
        }
        for url, want in cases.items():
            self.assertEqual(vt.norm_domain(url), want, url)
        self.assertEqual(vt.norm_domain("https://youtu.be/abc"), "youtube.com")

    def test_split_urls(self):
        self.assertEqual(vt.split_urls("https://a.com, https://b.com|https://c.com"),
                         ["https://a.com", "https://b.com", "https://c.com"])
        self.assertEqual(vt.split_urls('["https://a.com"]'), ["https://a.com"])


CONFIG = {
    "brand": {"name": "Acme", "aliases": ["Acme", "Acme CRM"], "domains": ["acme.com"]},
    "competitors": [{"name": "Beta", "aliases": ["Beta", "Beta Inc"]}, {"name": "Gamma", "aliases": ["Gamma"]}],
}


class TestScoring(Base):
    def test_rank_and_winner_from_first_mention(self):
        self.ingest([row("q01", "chatgpt", "2026-10-05", "Beta Inc leads, then Acme CRM, then Gamma.")])
        r = self.log()[0]
        self.assertEqual(r["winner"], "Beta")
        self.assertEqual(r["brand_rank"], 2)
        self.assertEqual(r["competitors_named"], ["Beta", "Gamma"])

    def test_sov_overall_and_per_engine(self):
        self.ingest([
            row("q01", "chatgpt", "2026-10-05", "Acme is best"),
            row("q02", "chatgpt", "2026-10-05", "Beta is best"),
            row("q01", "claude", "2026-10-05", "Gamma and Beta"),
            row("q02", "claude", "2026-10-05", "No brands here"),
        ])
        stats = vt.sov_stats(self.log(), vt.load_config(self.ws))
        self.assertEqual(stats["overall"]["runs"], 4)
        self.assertEqual(stats["overall"]["brand_named_rate"], 25.0)
        self.assertEqual(stats["overall"]["wins"], {"Acme": 1, "Beta": 1, "Gamma": 1})
        self.assertEqual(stats["overall"]["no_winner"], 1)
        self.assertEqual(stats["engines"]["chatgpt"]["brand_named_rate"], 50.0)
        self.assertEqual(stats["engines"]["claude"]["brand_named_rate"], 0.0)
        self.assertEqual(stats["replaced_by"], {"Beta": 1, "Gamma": 1})
        code, out, _ = run(["sov", str(self.ws)])
        self.assertEqual(code, 0)
        self.assertIn("| overall | 4 | 1 | 25.0% |", out)


class TestOutreach(Base):
    def setUp(self):
        super().setUp()
        self.ingest([
            # gap: competitor named, brand absent, cites youtube + reddit
            row("q01", "chatgpt", "2026-10-05", "Beta is the pick", ["https://www.youtube.com/watch?v=1", "https://reddit.com/r/a"]),
            row("q02", "claude", "2026-10-06", "Gamma wins", ["https://youtu.be/2", "https://youtube.com/watch?v=3"]),
            # brand named: reddit cited but not a gap
            row("q03", "gemini", "2026-10-07", "Acme and Beta", ["https://www.reddit.com/r/b", "https://acme.com/crm"]),
            # nobody named: g2 cited, not a gap
            row("q04", "perplexity", "2026-10-08", "It depends on needs", ["https://g2.com/crm"]),
        ])
        self.items = vt.outreach_rows(self.log(), vt.load_config(self.ws))
        self.by = {x["domain"]: x for x in self.items}

    def test_gap_citations_counted_only_when_competitor_named_and_brand_missing(self):
        self.assertEqual(self.by["youtube.com"]["gap_citations"], 2)
        self.assertEqual(self.by["youtube.com"]["citations"], 2)  # same domain twice in one run counts once
        self.assertEqual(self.by["reddit.com"]["citations"], 2)
        self.assertEqual(self.by["reddit.com"]["gap_citations"], 1)
        self.assertEqual(self.by["g2.com"]["gap_citations"], 0)

    def test_priority_orders_gap_first(self):
        self.assertEqual([x["domain"] for x in self.items][:2], ["youtube.com", "reddit.com"])
        self.assertEqual(self.items[0]["priority"], 1)
        self.assertEqual(self.items[0]["gap_questions"], ["q01", "q02"])

    def test_domain_kinds_and_actions(self):
        self.assertEqual(self.by["youtube.com"]["kind"], "video")
        self.assertEqual(self.by["reddit.com"]["kind"], "forum")
        self.assertEqual(self.by["g2.com"]["kind"], "review")
        self.assertEqual(self.by["acme.com"]["kind"], "own")
        self.assertEqual(vt.domain_kind("someblog.example", set(), set())[0], "site")
        self.assertEqual(vt.domain_kind("docs.example.com", set(), set())[0], "docs")

    def test_outreach_cli_top_and_json(self):
        code, out, _ = run(["outreach", str(self.ws), "--top", "1", "--json"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["domain"], "youtube.com")

    def test_no_citations_message(self):
        code, out, _ = run(["outreach", str(self.root / "empty")])
        self.assertNotEqual(code, 0)


class TestTrends(Base):
    def test_multi_month_rollup_and_deltas(self):
        self.ingest([
            # September: two ISO weeks, 1 of 4 named = 25%
            row("q01", "chatgpt", "2026-09-07", "Acme"),
            row("q02", "chatgpt", "2026-09-07", "Beta"),
            row("q01", "chatgpt", "2026-09-14", "Beta"),
            row("q02", "chatgpt", "2026-09-14", "Gamma"),
            # October: two weeks, 3 of 4 named = 75%
            row("q01", "chatgpt", "2026-10-05", "Acme"),
            row("q02", "chatgpt", "2026-10-05", "Acme"),
            row("q01", "chatgpt", "2026-10-12", "Acme CRM"),
            row("q02", "chatgpt", "2026-10-12", "Beta"),
            # November: one week only, noisy
            row("q01", "chatgpt", "2026-11-02", "Beta"),
            row("q02", "chatgpt", "2026-11-03", "Beta"),
        ])
        trends = vt.month_trends(self.log(), vt.load_config(self.ws))
        self.assertEqual([t["month"] for t in trends], ["2026-09", "2026-10", "2026-11"])
        sep, octo, nov = trends
        self.assertEqual(sep["brand_named_rate"], 25.0)
        self.assertIsNone(sep["delta_named"])
        self.assertEqual(sep["compare_note"], "baseline")
        self.assertFalse(sep["noisy"])
        self.assertEqual(octo["brand_named_rate"], 75.0)
        self.assertEqual(octo["delta_named"], 50.0)
        self.assertEqual(octo["compare_note"], "ok")
        self.assertTrue(nov["noisy"])
        self.assertEqual(nov["weeks"], 1)
        self.assertIn("noisy", nov["compare_note"])
        self.assertEqual(nov["delta_named"], -75.0)

    def test_engine_mix_change_noted(self):
        self.ingest([
            row("q01", "chatgpt", "2026-09-07", "Acme"), row("q01", "chatgpt", "2026-09-14", "Acme"),
            row("q01", "claude", "2026-10-05", "Acme"), row("q01", "claude", "2026-10-12", "Acme"),
        ])
        trends = vt.month_trends(self.log(), vt.load_config(self.ws))
        self.assertIn("engine mix changed", trends[1]["compare_note"])

    def test_report_writes_file_and_log_command(self):
        self.ingest([row("q01", "chatgpt", "2026-10-05", "Beta", ["https://reddit.com/r/x"])])
        out_file = self.ws / "reports" / "r.md"
        code, out, _ = run(["report", str(self.ws), "-o", str(out_file)])
        self.assertEqual(code, 0)
        text = out_file.read_text()
        for heading in ("# AI visibility report: Acme", "## Share of voice", "## Cited-domain to-do list", "## Monthly trends"):
            self.assertIn(heading, text)
        self.assertIn("noisy: single-week snapshot", text)
        code, out, _ = run(["log", str(self.ws), "--month", "2026-10"])
        self.assertIn("q01 | chatgpt | 2026-10-05 | no | - | Beta | Beta | reddit.com", out)

    def test_missing_workspace_errors(self):
        code, _, err = run(["sov", str(self.root / "nope")])
        self.assertEqual(code, 2)
        self.assertIn("run init first", err)


if __name__ == "__main__":
    unittest.main()
