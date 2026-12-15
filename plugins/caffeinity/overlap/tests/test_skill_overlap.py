"""Tests for the duplicate-skill check. No network and no model.

    python -I plugins/caffeinity/overlap/tests/test_skill_overlap.py

The JavaScript half (the copy inside workflows/build-a-skill.js) is checked through node when node
is installed; without it those tests are skipped.
"""
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import skill_overlap as so  # noqa: E402

NODE = shutil.which("node")
HARNESS = HERE / "workflow_harness.mjs"

QUERIES = [
    "create and edit Word documents docx",
    "build an MCP server",
    "fill in a pdf form",
    "make my GitHub repo easy to find with topics and README",
    "write a resume tailored to a job description",
    "deploy a container to Cloud Run",
    "weather forecast for my city",
    "translate a Tamil book into Malayalam",
    "",
]


def node(*args):
    out = subprocess.run([NODE, str(HARNESS), *args], capture_output=True, text=True, timeout=60)
    if out.returncode:
        raise AssertionError(out.stderr)
    return json.loads(out.stdout)


class Tokens(unittest.TestCase):
    def test_stop_words_and_stems(self):
        self.assertEqual(so.tokenize("A skill that drafts release notes from merged PRs"),
                         ["draft", "release", "note", "merg", "prs"])
        self.assertEqual(so.tokenize("Don't use it for libraries' policies"), ["library", "policy"])
        self.assertEqual(so.tokenize("2026 x a"), [])


class Frontmatter(unittest.TestCase):
    def test_block_and_quoted(self):
        md = '---\nname: demo\ndescription: >-\n  Does one thing.\n  Use when asked.\nlicense: "Apache-2.0"\n---\nbody'
        fm = so.frontmatter(md)
        self.assertEqual(fm, {"name": "demo", "description": "Does one thing. Use when asked.", "license": "Apache-2.0"})

    def test_clip_drops_negative_sentences(self):
        self.assertEqual(so.clip("Builds X. Don't use for Y. Use when Z."), "Builds X. Use when Z.")


class License(unittest.TestCase):
    APACHE = "\n                                 Apache License\n   Version 2.0"

    def test_skill_file_wins_over_repo(self):
        files = {"s/a/LICENSE.txt": "© Anthropic. Users may not create derivative works."}
        self.assertEqual(so.license_of(files, "s/a", self.APACHE, None)[1], "no")

    def test_repo_license_applies(self):
        self.assertEqual(so.license_of({}, "s/a", self.APACHE, None), ("Apache-2.0", "ok"))

    def test_nothing_stated_means_ask(self):
        self.assertEqual(so.license_of({}, "s/a", None, None), ("not stated", "ask"))

    def test_advice_per_license(self):
        e = {"name": "x", "source": "anthropic", "publisher": "Anthropic", "install": "npx skills add a/b --skill x",
             "license": "proprietary", "fork": "no"}
        a = so.advice(e)
        self.assertIn("Anthropic already ships this one", a["headline"])
        self.assertTrue(a["fork"].startswith("Use it, don't fork it"))
        self.assertTrue(so.advice({**e, "fork": "ok", "license": "Apache-2.0"})["fork"].startswith("Fork it"))


class Catalog(unittest.TestCase):
    """Against the committed index: obvious duplicates are caught, unrelated requests are not."""

    def top(self, q):
        hits = so.check(q)
        return hits[0]["name"] if hits else None

    def test_official_matches(self):
        self.assertEqual(self.top("create and edit Word documents docx"), "docx")
        self.assertEqual(self.top("build an MCP server"), "mcp-builder")
        self.assertEqual(self.top("fill in a pdf form"), "pdf")

    def test_own_catalog_matches(self):
        self.assertEqual(self.top("make my GitHub repo easy to find with topics and README"), "findable")
        self.assertEqual(self.top("write a resume tailored to a job description"), "applicant-kit")

    def test_no_match(self):
        for q in ("weather forecast for my city", "translate a Tamil book into Malayalam", ""):
            self.assertEqual(so.check(q), [], q)

    def test_index_shape(self):
        entries = so.load_index()
        self.assertGreater(len(entries), 300)
        for e in entries:
            self.assertEqual(set(so.EMBED_KEYS) - set(e), set(), e.get("name"))
            self.assertIn(e["fork"], ("ok", "no", "ask"))

    def test_embedded_copy_is_current(self):
        self.assertEqual(so.embed(check_only=True), 0)


@unittest.skipUnless(NODE, "node is not installed")
class WorkflowCopy(unittest.TestCase):
    def test_js_scores_match_python(self):
        js = node("score", json.dumps(QUERIES))
        for q, got in zip(QUERIES, js):
            want = [(s, e["name"], shared) for s, e, shared in so.score(q, so.load_index())]
            self.assertEqual([g["name"] for g in got], [w[1] for w in want], q)
            self.assertEqual([g["shared"] for g in got], [w[2] for w in want], q)
            for g, w in zip(got, want):
                self.assertAlmostEqual(g["score"], w[0], places=3)

    def test_warns_before_drafting_and_goes_on(self):
        out = node("run", json.dumps({"idea": "create and edit Word documents docx"}))
        self.assertEqual(len(out["prompts"]), 1)  # no extra agent: step 1 runs as usual
        self.assertIn("docx (Anthropic", out["prompts"][0]["prompt"])
        self.assertIn("Fork it and tweak it", out["prompts"][0]["prompt"])
        self.assertEqual(out["result"]["overlap"]["matches"][0]["name"], "docx")
        self.assertTrue(out["logs"])

    def test_build_anyway_silences_it(self):
        out = node("run", json.dumps({"idea": "create and edit Word documents docx", "overlap": "build"}))
        self.assertNotIn("overlap", out["result"])
        self.assertNotIn("keyword check", out["prompts"][0]["prompt"])

    def test_fork_starts_from_the_base(self):
        out = node("run", json.dumps({"idea": "docx with our house style", "base": "docx"}))
        self.assertIn("Start from the existing skill docx", out["prompts"][0]["prompt"])
        self.assertNotIn("docx (Anthropic", out["prompts"][0]["prompt"])

    def test_no_fork_without_a_license(self):
        out = node("run", json.dumps({"idea": "co-author a doc", "base": "doc-coauthoring"}))
        self.assertEqual(out["result"]["status"], "needs_input")
        self.assertEqual(out["prompts"], [])

    def test_resumed_runs_do_not_recheck(self):
        out = node("run", json.dumps({"idea": "create and edit Word documents docx", "from": 2, "carried": "x"}))
        self.assertNotIn("overlap", out["result"])


if __name__ == "__main__":
    unittest.main()
