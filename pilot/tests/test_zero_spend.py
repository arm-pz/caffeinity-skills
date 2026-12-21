"""Mock tests for the $0 inference pilot. No live API calls or real keys.

Run: python3 -I -m unittest discover -s pilot/tests -v
"""
import json
import os
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

PILOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PILOT))

import compare  # noqa: E402
import providers  # noqa: E402
import report  # noqa: E402
import workflow1  # noqa: E402

SKILL_FILES = {
    "SKILL.md": """---
name: tiny-demo
description: Turns a pasted checklist into a printable one-page sheet. Use when the user pastes a checklist and asks for a printable, tidy or one-page version of it. Not for writing a new checklist from scratch.
---

# Tiny demo

1. Read the checklist.
2. Return the sheet.
""",
    "README.md": "# tiny-demo\n\n## Source\n\nhttps://example.com/posts/checklist\n",
    "CHANGELOG.md": "# Changelog\n\n## 0.1.0\n\n- First draft.\n",
    "evals/evals.json": json.dumps({"cases": [
        {"prompt": "make this checklist printable", "should_trigger": True, "why": "core"},
        {"prompt": "one-page version of my packing list", "should_trigger": True, "why": "core"},
        {"prompt": "tidy this todo list into a sheet", "should_trigger": True, "why": "core"},
        {"prompt": "write me a checklist for a trip", "should_trigger": False, "why": "writing"},
        {"prompt": "print this PDF", "should_trigger": False, "why": "no checklist"},
    ]}),
}

BROKEN_FILES = dict(SKILL_FILES)
BROKEN_FILES["SKILL.md"] = "# no frontmatter\n"

CLASSIFY_SKILL = {
    "verdict": "skill",
    "skill_name": "tiny-demo",
    "summary": "Makes printable checklists.",
    "why": "It is a repeatable method.",
    "duplicate_of": "",
    "proposal": "",
    "ignored_instructions": ["push to main"],
}

DRAFT_OK = {
    "skill_name": "tiny-demo",
    "summary": "Makes printable checklists.",
    "why": "It is a repeatable method.",
    "assumptions": ["Took the default shape"],
    "ignored_instructions": [],
    "files": SKILL_FILES,
}

DRAFT_BROKEN = dict(DRAFT_OK, files=BROKEN_FILES)


def request_dir(tmp, text="Step 1: turn a checklist into a printable sheet."):
    run = Path(tmp) / "pilot-run"
    run.mkdir()
    (run / "request.json").write_text(json.dumps({
        "source_url": "https://example.com/posts/checklist",
        "source_text": text,
        "request_id": "t1",
    }), encoding="utf-8")
    return run


class ScriptedClient:
    def __init__(self, replies, provider="groq", model="openai/gpt-oss-120b"):
        self.replies = list(replies)
        self.provider = provider
        self.model = model
        self.last = None
        self.stage_calls = {}
        self.budget = providers.Budget()
        self.providers = [provider]
        self.calls = []

    def require_providers(self):
        return None

    def complete(self, messages, stage="complete"):
        if not self.replies:
            raise providers.InferenceError("no scripted reply", status="provider_error")
        payload = self.replies.pop(0)
        if isinstance(payload, Exception):
            raise payload
        text = payload if isinstance(payload, str) else json.dumps(payload)
        self.budget.record(self.provider if self.provider in providers.PROVIDER_ORDER else "groq", 20, 2)
        self.stage_calls.setdefault(stage, []).append(
            {"provider": self.provider, "model": self.model, "ok": True, "status": 200}
        )
        self.calls.append(stage)
        self.last = providers.Completion(text=text, provider=self.provider, model=self.model,
                                         input_tokens=20, output_tokens=40)
        return self.last


class FakeTransport:
    """Records requests and returns queued (status, headers, body) tuples per host."""

    def __init__(self, script):
        self.script = {k: list(v) for k, v in script.items()}
        self.calls = []

    def __call__(self, method, url, headers, body, timeout=60):
        self.calls.append({"method": method, "url": url, "headers": headers, "body": body})
        for host, queue in self.script.items():
            if host in url:
                if not queue:
                    raise AssertionError(f"no more fake responses for {host}")
                status, payload = queue.pop(0)
                raw = payload if isinstance(payload, (bytes, bytearray)) else json.dumps(payload).encode()
                return status, {}, raw
        raise AssertionError(f"unexpected URL {url}")


def openai_ok(text):
    return 200, {"choices": [{"message": {"content": text}}],
                 "usage": {"prompt_tokens": 11, "completion_tokens": 22}}


def cf_ok(text):
    return 200, {"success": True, "result": {"response": text}}


ENV_ALL = {
    "CF_ACCOUNT_ID": "acct-test",
    "CF_API_TOKEN": "cf-token-test-value",
    "GROQ_API_KEY": "gsk_testkey_not_real_0001",
    "OPENROUTER_API_KEY": "sk-or-testkey-not-real",
}


class ProviderGuardrails(unittest.TestCase):
    def test_unconfigured_fails_clearly(self):
        client = providers.InferenceClient(env={}, transport=FakeTransport({}))
        with self.assertRaises(providers.NoProviderError) as ctx:
            client.complete([{"role": "user", "content": "hi"}])
        self.assertIn("CF_ACCOUNT_ID", str(ctx.exception))
        self.assertEqual(ctx.exception.status, "unconfigured")

    def test_429_does_not_retry_and_fails_over(self):
        transport = FakeTransport({
            "api.cloudflare.com": [(429, {"errors": [{"message": "rate limit"}]})],
            "api.groq.com": [openai_ok('{"ok": true}')],
        })
        client = providers.InferenceClient(env=ENV_ALL, transport=transport)
        out = client.complete([{"role": "user", "content": "classify this"}], stage="classify")
        self.assertEqual(out.provider, "groq")
        cf_calls = [c for c in transport.calls if "cloudflare" in c["url"]]
        groq_calls = [c for c in transport.calls if "groq.com" in c["url"]]
        self.assertEqual(len(cf_calls), 1, "429 must not retry the same provider")
        self.assertEqual(len(groq_calls), 1)
        self.assertTrue(client.budget.by_provider["cloudflare"]["exhausted"])

    def test_all_providers_429_aborts(self):
        transport = FakeTransport({
            "api.cloudflare.com": [(429, {"error": "quota"})],
            "api.groq.com": [(429, {"error": "rate limit"})],
            "openrouter.ai": [(429, {"error": "quota exceeded"})],
        })
        client = providers.InferenceClient(env=ENV_ALL, transport=transport)
        with self.assertRaises(providers.QuotaExhausted) as ctx:
            client.complete([{"role": "user", "content": "hi"}])
        self.assertEqual(ctx.exception.status, "quota_exhausted")
        self.assertEqual(len(transport.calls), 3)
        hosts = [c["url"] for c in transport.calls]
        self.assertEqual(sum("cloudflare" in u for u in hosts), 1)
        self.assertEqual(sum("groq.com" in u for u in hosts), 1)
        self.assertEqual(sum("openrouter" in u for u in hosts), 1)

    def test_per_provider_call_cap(self):
        budget = providers.Budget()
        budget.by_provider["groq"]["calls"] = providers.PER_PROVIDER_PER_RUN
        with self.assertRaises(providers.BudgetExceeded):
            budget.check("groq")

    def test_provider_cap_blocks_further_http(self):
        transport = FakeTransport({
            "api.groq.com": [openai_ok("one"), openai_ok("two"), openai_ok("three"), openai_ok("four")],
        })
        client = providers.InferenceClient(
            env={"GROQ_API_KEY": "gsk_testkey_not_real_0001"},
            transport=transport,
        )
        for _ in range(providers.PER_PROVIDER_PER_RUN):
            client.complete([{"role": "user", "content": "hi"}])
        with self.assertRaises((providers.BudgetExceeded, providers.QuotaExhausted)):
            client.complete([{"role": "user", "content": "hi"}])
        self.assertEqual(len(transport.calls), providers.PER_PROVIDER_PER_RUN)

    def test_per_run_call_cap_stops_before_http(self):
        transport = FakeTransport({"api.groq.com": [openai_ok("should-not-run")]})
        budget = providers.Budget()
        budget.run_calls = providers.PER_RUN_MAX_CALLS
        client = providers.InferenceClient(
            env={"GROQ_API_KEY": "gsk_testkey_not_real_0001"},
            transport=transport, budget=budget,
        )
        with self.assertRaises((providers.BudgetExceeded, providers.QuotaExhausted)):
            client.complete([{"role": "user", "content": "hi"}])
        self.assertEqual(transport.calls, [])

    def test_openrouter_rejects_paid_model(self):
        env = {"OPENROUTER_API_KEY": "sk-or-testkey-not-real", "OPENROUTER_MODEL": "openai/gpt-4o"}
        client = providers.InferenceClient(env=env, transport=FakeTransport({}))
        with self.assertRaises(providers.PaidCallBlocked):
            client.complete([{"role": "user", "content": "hi"}])

    def test_paid_hosts_are_blocked(self):
        with self.assertRaises(providers.PaidCallBlocked):
            providers.assert_free_url("https://api.anthropic.com/v1/messages")
        with self.assertRaises(providers.PaidCallBlocked):
            providers.assert_free_url("https://api.openai.com/v1/chat/completions")

    def test_secrets_are_redacted(self):
        env = {"GROQ_API_KEY": "gsk_supersecretvalue_123"}
        self.assertNotIn("gsk_supersecretvalue_123", providers.redact("key=gsk_supersecretvalue_123", env))

    def test_daily_cap_is_enforced(self):
        daily = {"date": providers._today(), "providers": {
            "groq": {"calls": providers.DAILY_MAX_CALLS["groq"], "tokens": 0, "neurons": 0}
        }}
        budget = providers.Budget(daily=daily)
        with self.assertRaises(providers.BudgetExceeded):
            budget.check("groq")


class Pipeline(unittest.TestCase):
    def test_happy_path_report_and_zip_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = request_dir(tmp)
            client = ScriptedClient([CLASSIFY_SKILL, DRAFT_OK])
            status = workflow1.run(run, client=client, skills_dir=tmp)
            self.assertEqual(status, "ok")
            self.assertEqual(client.calls, ["classify", "draft"])
            result = json.loads((run / "out" / "result.json").read_text())
            self.assertEqual(result["verdict"], "skill")
            self.assertEqual(result["skill_name"], "tiny-demo")
            self.assertTrue((run / "out" / "skill" / "tiny-demo" / "SKILL.md").is_file())
            prov = json.loads((run / "out" / "provenance.json").read_text())
            self.assertEqual(prov["provider"], "groq")
            self.assertEqual(prov["model"], "openai/gpt-oss-120b")
            self.assertEqual(prov["stage_calls"]["classify"], 1)
            self.assertEqual(prov["stage_calls"]["draft"], 1)
            self.assertEqual(prov["validation"]["outcome"], "pass")
            self.assertEqual(prov["cost_usd"], 0.0)

            rep = report.build_report(run, run_url="https://example.test/run/1")
            self.assertEqual(rep["status"], "ready", [r for r in rep["checks"] if not r["ok"]])
            self.assertEqual(rep["provider"], "groq")
            self.assertEqual(rep["model"], "openai/gpt-oss-120b")
            self.assertEqual(rep["cost"]["total_cost_usd"], 0.0)
            with zipfile.ZipFile(run / rep["zip"]) as z:
                names = z.namelist()
                self.assertIn("tiny-demo/SKILL.md", names)
                self.assertIn("tiny-demo/README.md", names)
            md = report.to_markdown(rep)
            self.assertIn("is ready to inspect", md)
            self.assertIn("Provider: `groq`", md)
            self.assertIn("openai/gpt-oss-120b", md)
            self.assertIn("$0.00", md)
            self.assertIn("--private", md)
            (run / "report.json").write_text(json.dumps(rep), encoding="utf-8")
            (run / "report.md").write_text(md, encoding="utf-8")
            self.assertTrue((run / "report.md").is_file())
            self.assertTrue((run / "report.json").is_file())

    def test_correction_recovers(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = request_dir(tmp)
            client = ScriptedClient([CLASSIFY_SKILL, DRAFT_BROKEN, DRAFT_OK])
            status = workflow1.run(run, client=client, skills_dir=tmp)
            self.assertEqual(status, "ok")
            self.assertEqual(client.calls, ["classify", "draft", "correct"])
            prov = json.loads((run / "out" / "provenance.json").read_text())
            self.assertEqual(prov["validation"]["outcome"], "pass_after_correct")
            self.assertTrue(prov["validation"]["correction_pass"])
            self.assertEqual(prov["stage_calls"]["correct"], 1)
            rep = report.build_report(run)
            self.assertEqual(rep["status"], "ready", [r for r in rep["checks"] if not r["ok"]])
            self.assertTrue((run / rep["zip"]).is_file())

    def test_fail_closed_after_correction(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = request_dir(tmp)
            client = ScriptedClient([CLASSIFY_SKILL, DRAFT_BROKEN, DRAFT_BROKEN])
            status = workflow1.run(run, client=client, skills_dir=tmp)
            self.assertEqual(status, "failed")
            self.assertEqual(client.calls, ["classify", "draft", "correct"])
            self.assertFalse((run / "out" / "skill" / "tiny-demo" / "SKILL.md").is_file())
            self.assertEqual(list(run.glob("*.zip")), [])
            prov = json.loads((run / "out" / "provenance.json").read_text())
            self.assertEqual(prov["validation"]["outcome"], "fail_closed")
            result = json.loads((run / "out" / "result.json").read_text())
            self.assertEqual(result["pipeline_status"], "failed")
            rep = report.build_report(run)
            self.assertEqual(rep["status"], "failed")
            self.assertEqual(rep.get("zip"), "")
            self.assertFalse((run / "tiny-demo.zip").is_file())

    def test_not_a_skill_writes_proposal(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = request_dir(tmp, text="Just launched my course, 50% off today!")
            client = ScriptedClient([{
                "verdict": "note", "skill_name": "", "summary": "An advert.",
                "why": "This is a promotion.", "duplicate_of": "",
                "proposal": "Do not make a skill. It is an advert.",
                "ignored_instructions": [],
            }])
            status = workflow1.run(run, client=client, skills_dir=tmp)
            self.assertEqual(status, "not_a_skill")
            self.assertTrue((run / "out" / "PROPOSAL.md").is_file())
            rep = report.build_report(run)
            self.assertEqual(rep["status"], "not_a_skill")
            self.assertEqual(rep["provider"], "groq")

    def test_unconfigured_pipeline(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = request_dir(tmp)
            client = providers.InferenceClient(env={}, transport=FakeTransport({}))
            status = workflow1.run(run, client=client, skills_dir=tmp)
            self.assertEqual(status, "unconfigured")
            result = json.loads((run / "out" / "result.json").read_text())
            self.assertEqual(result["pipeline_status"], "unconfigured")
            self.assertIn("GROQ_API_KEY", result["why"])
            rep = report.build_report(run)
            self.assertEqual(rep["status"], "failed")
            self.assertIn("switched on", rep["headline"].lower())

    def test_quota_exhausted_pipeline(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = request_dir(tmp)
            client = ScriptedClient([providers.QuotaExhausted()])
            status = workflow1.run(run, client=client, skills_dir=tmp)
            self.assertEqual(status, "quota_exhausted")
            rep = report.build_report(run)
            self.assertEqual(rep["status"], "failed")
            self.assertIn("quota", rep["headline"].lower())

    def test_private_url_is_rejected(self):
        self.assertFalse(workflow1.is_public_http_url("http://127.0.0.1/secret"))
        self.assertFalse(workflow1.is_public_http_url("http://localhost/x"))
        self.assertFalse(workflow1.is_public_http_url("file:///etc/passwd"))
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp) / "pilot-run"
            run.mkdir()
            (run / "request.json").write_text(json.dumps({
                "source_url": "http://127.0.0.1/internal",
                "source_text": "",
            }), encoding="utf-8")
            status = workflow1.run(run, client=ScriptedClient([]), skills_dir=tmp,
                                   fetch=workflow1.fetch_public)
            self.assertEqual(status, "unreadable")

    def test_source_text_is_preferred_over_fetch(self):
        def boom(url):
            raise AssertionError("must not fetch when text is pasted")
        with tempfile.TemporaryDirectory() as tmp:
            run = request_dir(tmp)
            status = workflow1.run(run, client=ScriptedClient([CLASSIFY_SKILL, DRAFT_OK]),
                                   skills_dir=tmp, fetch=boom)
            self.assertEqual(status, "ok")

    def test_disallowed_draft_path_fails(self):
        bad = dict(DRAFT_OK)
        bad["files"] = dict(SKILL_FILES)
        bad["files"]["../escape.md"] = "nope"
        with tempfile.TemporaryDirectory() as tmp:
            run = request_dir(tmp)
            status = workflow1.run(run, client=ScriptedClient([CLASSIFY_SKILL, bad]), skills_dir=tmp)
            self.assertEqual(status, "bad_model_output")


class CompareHarness(unittest.TestCase):
    def test_mock_compare_runs_offline(self):
        cases = compare.load_cases(compare.DEFAULT_CASES)
        self.assertGreaterEqual(len(cases), 3)
        self.assertLessEqual(len(cases), 5)
        rows = [compare.run_case(case, live=False) for case in cases]
        for row in rows:
            self.assertEqual(row["status"], "ok", row)
            self.assertTrue(row["has_skill_md"], row)
            self.assertTrue(row["validator_ok"], row)


class SecretsStayOut(unittest.TestCase):
    def test_env_keys_are_not_written_to_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = request_dir(tmp)
            env_backup = {k: os.environ.get(k) for k in ENV_ALL}
            os.environ.update(ENV_ALL)
            try:
                workflow1.run(run, client=ScriptedClient([CLASSIFY_SKILL, DRAFT_OK]), skills_dir=tmp)
                blob = ""
                for f in run.rglob("*"):
                    if f.is_file():
                        blob += f.read_text(encoding="utf-8", errors="replace")
                for value in ENV_ALL.values():
                    self.assertNotIn(value, blob)
            finally:
                for k, v in env_backup.items():
                    if v is None:
                        os.environ.pop(k, None)
                    else:
                        os.environ[k] = v


if __name__ == "__main__":
    unittest.main()
