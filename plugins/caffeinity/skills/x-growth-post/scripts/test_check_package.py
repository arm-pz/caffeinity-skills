#!/usr/bin/env python3
"""Self-check: python3 -I scripts/test_check_package.py"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import check_package as c  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "references" / "examples.md"
REPO = "https://github.com/arm-pz/caffeinity-skills"

MAIN_OK = """I used to paste the same prompts into a new chat, then lose them a week later.

A single markdown file per workflow fixed that. The agent reads the description and loads the file.

72 of those files in the repo, counted on 5 Dec 2026.

The repo link is in the first reply."""
REPLY_OK = "Star or fork it: https://github.com/arm-pz/caffeinity-skills"


def findings_map(pkg: c.Package, repo: str = REPO) -> dict[str, c.Finding]:
    return {f.rule: f for f in c.check_package(pkg, repo)}


class Tests(unittest.TestCase):
    def test_char_count_strips_one_trailing_newline(self):
        self.assertEqual(c.char_count("ab\ncd"), 5)
        self.assertEqual(c.char_count("ab\ncd\n"), 5)
        self.assertEqual(c.char_count("ab\ncd\n\n"), 6)

    def test_good_package_passes(self):
        pkg = c.Package(MAIN_OK, REPLY_OK, label="good")
        findings = c.check_package(pkg, REPO)
        fails = [f for f in findings if not f.ok]
        self.assertEqual(fails, [], [f.detail for f in fails])
        self.assertEqual(c.char_count(MAIN_OK), 272)
        self.assertEqual(c.char_count(REPLY_OK), 60)

    def test_examples_markdown_passes(self):
        pkgs = c.extract_packages(EXAMPLES.read_text(), source="examples")
        good = [p for p in pkgs if c._is_good_example(EXAMPLES.read_text(), p)]
        self.assertGreaterEqual(len(good), 2)
        findings = []
        for pkg in good:
            findings.extend(c.check_package(pkg, REPO))
        fails = [f for f in findings if not f.ok]
        self.assertEqual(fails, [], [f.detail for f in fails])

    def test_link_in_main_fails(self):
        main = MAIN_OK + "\nhttps://github.com/arm-pz/caffeinity-skills"
        found = findings_map(c.Package(main, REPLY_OK, label="link"))
        self.assertFalse(found["main-no-link"].ok)
        self.assertFalse(found["main-no-repo"].ok)

    def test_missing_repo_in_reply_fails(self):
        found = findings_map(c.Package(MAIN_OK, "Star it if you like the idea.", label="norepo"))
        self.assertFalse(found["reply-has-repo"].ok)

    def test_wrong_repo_in_reply_fails(self):
        found = findings_map(
            c.Package(MAIN_OK, "Star it: https://github.com/other/repo", label="wrong")
        )
        self.assertFalse(found["reply-has-repo"].ok)

    def test_over_280_fails(self):
        main = "x" * 281
        found = findings_map(c.Package(main, REPLY_OK, label="long"))
        self.assertFalse(found["main-280"].ok)
        self.assertTrue(findings_map(c.Package("x" * 280, REPLY_OK, label="edge"))["main-280"].ok)

    def test_npx_cta_fails_in_main_or_reply(self):
        found = findings_map(
            c.Package("Agent skills are the future.", "npx skills add arm-pz/caffeinity-skills", label="npx")
        )
        self.assertFalse(found["no-npx-cta"].ok)
        found = findings_map(
            c.Package("Try it: npx skills add arm-pz/foo\nThe link is in the reply.", REPLY_OK, label="npx-main")
        )
        self.assertFalse(found["no-npx-cta"].ok)

    def test_install_cta_without_npx_fails(self):
        found = findings_map(
            c.Package(MAIN_OK, REPLY_OK + "\nAdd this skill tonight.", label="install")
        )
        self.assertFalse(found["no-npx-cta"].ok)

    def test_hashtag_spam_fails(self):
        found = findings_map(
            c.Package(MAIN_OK + "\n#buildinpublic #ai", REPLY_OK, label="tags")
        )
        self.assertFalse(found["no-hashtag-spam"].ok)
        found = findings_map(c.Package(MAIN_OK, REPLY_OK, label="clean"))
        self.assertTrue(found["no-hashtag-spam"].ok)

    def test_empty_parts_fail(self):
        found = findings_map(c.Package("   ", "", label="empty"))
        self.assertFalse(found["main-present"].ok)
        self.assertFalse(found["reply-present"].ok)

    def test_cli_check_examples(self):
        code = c.main(["check", str(EXAMPLES), "--repo", REPO])
        self.assertEqual(code, 0)

    def test_cli_rejects_bad_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.txt"
            path.write_text(
                "MAIN\nAgent skills are the future.\n\n"
                "npx skills add arm-pz/caffeinity-skills\n\n"
                "REPLY\nhttps://example.com\n"
            )
            code = c.main(["check", str(path), "--repo", REPO])
            self.assertEqual(code, 1)

    def test_cli_main_reply_flags(self):
        with tempfile.TemporaryDirectory() as tmp:
            main = Path(tmp) / "main.txt"
            reply = Path(tmp) / "reply.txt"
            main.write_text(MAIN_OK)
            reply.write_text(REPLY_OK)
            code = c.main(["check", "--main", str(main), "--reply", str(reply), "--repo", REPO])
            self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
