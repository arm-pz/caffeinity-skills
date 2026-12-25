"""Tests for check_gemini_setup.py. Run: python3 -m unittest discover -s scripts"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("check_gemini_setup.py")
URL = "https://gemini-api-docs-mcp.dev"
SECRET = "test-secret-value-do-not-print"


def run(project, home, *extra, env_key=None):
    env = dict(os.environ)
    env.pop("GEMINI_API_KEY", None)
    if env_key:
        env["GEMINI_API_KEY"] = env_key
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), str(project), "--home", str(home), "--json", *extra],
        capture_output=True, text=True, env=env)
    return proc


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class CheckGeminiSetupTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.project = base / "project"
        self.home = base / "home"
        self.project.mkdir()
        self.home.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def add_skill(self, root, folder, name=None):
        body = f"---\nname: {name or folder}\ndescription: x\n---\n# {folder}\n"
        write(root / folder / "SKILL.md", body)

    def test_empty_project_is_incomplete(self):
        p = run(self.project, self.home)
        self.assertEqual(p.returncode, 1, p.stderr)
        data = json.loads(p.stdout)
        self.assertFalse(data["docs_mcp"]["found"])
        self.assertFalse(data["skills"]["found"])
        self.assertEqual(data["gemini_api_key"], "not set")

    def test_cursor_project_mcp_and_project_skill(self):
        write(self.project / ".cursor/mcp.json", json.dumps(
            {"mcpServers": {"geminiDocs": {"url": URL}}}))
        self.add_skill(self.project / ".agents/skills", "gemini-api-dev")
        p = run(self.project, self.home)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        data = json.loads(p.stdout)
        self.assertEqual(data["docs_mcp"]["locations"][0]["agent"], "Cursor (project)")
        self.assertEqual(data["skills"]["installed"][0]["skill"], "gemini-api-dev")

    def test_mcp_only_is_incomplete(self):
        write(self.home / ".cursor/mcp.json", json.dumps(
            {"mcpServers": {"geminiDocs": {"url": URL}}}))
        p = run(self.project, self.home)
        self.assertEqual(p.returncode, 1)
        data = json.loads(p.stdout)
        self.assertTrue(data["docs_mcp"]["found"])
        self.assertFalse(data["skills"]["found"])

    def test_skill_only_is_incomplete(self):
        self.add_skill(self.home / ".claude/skills", "gemini-live-api-dev")
        p = run(self.project, self.home)
        self.assertEqual(p.returncode, 1)
        data = json.loads(p.stdout)
        self.assertFalse(data["docs_mcp"]["found"])
        self.assertTrue(data["skills"]["found"])

    def test_codex_toml(self):
        write(self.home / ".codex/config.toml",
              f'[mcp_servers.geminiDocs]\nurl = "{URL}"\n')
        self.add_skill(self.home / ".codex/skills", "gemini-api-dev")
        p = run(self.project, self.home)
        self.assertEqual(p.returncode, 0, p.stdout)
        self.assertEqual(json.loads(p.stdout)["docs_mcp"]["locations"][0]["agent"], "Codex (user)")

    def test_vscode_workspace(self):
        write(self.project / ".vscode/mcp.json", json.dumps(
            {"servers": {"geminiDocs": {"type": "http", "url": URL}}}))
        p = run(self.project, self.home)
        agents = [h["agent"] for h in json.loads(p.stdout)["docs_mcp"]["locations"]]
        self.assertIn("VS Code (workspace)", agents)

    def test_claude_project_mcp_json(self):
        write(self.project / ".mcp.json", json.dumps(
            {"mcpServers": {"geminiDocs": {"type": "http", "url": URL}}}))
        p = run(self.project, self.home)
        agents = [h["agent"] for h in json.loads(p.stdout)["docs_mcp"]["locations"]]
        self.assertIn("Claude Code (project)", agents)

    def test_other_mcp_server_does_not_count(self):
        write(self.project / ".cursor/mcp.json", json.dumps(
            {"mcpServers": {"other": {"url": "https://example.com/mcp"}}}))
        p = run(self.project, self.home)
        self.assertFalse(json.loads(p.stdout)["docs_mcp"]["found"])

    def test_alias_skill_name_in_frontmatter(self):
        self.add_skill(self.project / ".claude/skills", "interactions", name="gemini-interactions-api")
        p = run(self.project, self.home)
        names = [s["skill"] for s in json.loads(p.stdout)["skills"]["installed"]]
        self.assertEqual(names, ["gemini-interactions-api"])

    def test_plugin_cache_skill(self):
        self.add_skill(self.home / ".claude/plugins/cache/gemini-skills/skills", "gemini-omni-flash-api")
        p = run(self.project, self.home)
        self.assertTrue(json.loads(p.stdout)["skills"]["found"])

    def test_unrelated_skill_ignored(self):
        self.add_skill(self.project / ".claude/skills", "post-hooks")
        p = run(self.project, self.home)
        self.assertFalse(json.loads(p.stdout)["skills"]["found"])

    def test_rules_detected_and_legacy_flagged(self):
        write(self.project / "AGENTS.md",
              "# Gemini API Guidelines\n- check gemini_search_docs\n- old: google-generativeai\n")
        p = run(self.project, self.home)
        rules = json.loads(p.stdout)["rules"]
        self.assertEqual(rules[0]["file"], "AGENTS.md")
        self.assertTrue(rules[0]["gemini_guidelines"])
        self.assertEqual(rules[0]["legacy_sdk_mentioned"], ["google-generativeai"])

    def test_key_in_environment_never_printed(self):
        p = run(self.project, self.home, env_key=SECRET)
        self.assertEqual(json.loads(p.stdout)["gemini_api_key"], "set (environment)")
        self.assertNotIn(SECRET, p.stdout + p.stderr)

    def test_key_in_dotenv_never_printed(self):
        write(self.project / ".env", f"OTHER=1\nexport GEMINI_API_KEY={SECRET}\n")
        p = run(self.project, self.home)
        self.assertTrue(json.loads(p.stdout)["gemini_api_key"].startswith("set (.env"))
        self.assertNotIn(SECRET, p.stdout + p.stderr)

    def test_empty_key_in_dotenv_is_not_set(self):
        write(self.project / ".env", "GEMINI_API_KEY=\n")
        p = run(self.project, self.home)
        self.assertEqual(json.loads(p.stdout)["gemini_api_key"], "not set")

    def test_text_output(self):
        env = dict(os.environ)
        env.pop("GEMINI_API_KEY", None)
        p = subprocess.run([sys.executable, str(SCRIPT), str(self.project), "--home", str(self.home)],
                           capture_output=True, text=True, env=env)
        self.assertEqual(p.returncode, 1)
        self.assertIn("Docs MCP (geminiDocs): not found", p.stdout)
        self.assertIn("Result: incomplete", p.stdout)

    def test_missing_directory_is_usage_error(self):
        p = run(self.project / "nope", self.home)
        self.assertEqual(p.returncode, 2)

    def test_unknown_flag_is_usage_error(self):
        p = run(self.project, self.home, "--bogus")
        self.assertEqual(p.returncode, 2)

    def test_read_only(self):
        write(self.project / ".cursor/mcp.json", "{}")
        before = sorted(str(p.relative_to(self.project)) for p in self.project.rglob("*"))
        content = (self.project / ".cursor/mcp.json").read_text()
        run(self.project, self.home)
        after = sorted(str(p.relative_to(self.project)) for p in self.project.rglob("*"))
        self.assertEqual(before, after)
        self.assertEqual(content, (self.project / ".cursor/mcp.json").read_text())


if __name__ == "__main__":
    unittest.main()
