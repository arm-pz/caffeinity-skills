#!/usr/bin/env python3
"""Tests for check_chrome_skill.py. Run: python3 -m unittest discover -s scripts"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECK = HERE / "check_chrome_skill.py"

GOOD = """---
name: {name}
description: Works out the protein per serving for the recipe on the current page. Use when the user asks about protein for a recipe.
---

# Protein per serving

1. Read the ingredients and serving count on the current recipe page.
2. Return the protein per serving.
"""


def run(path, *extra):
    r = subprocess.run([sys.executable, str(CHECK), str(path), *extra], capture_output=True, text=True)
    return r.returncode, r.stdout


class ChromeSkillCheck(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def make(self, name, text, extra=None):
        d = self.root / name
        d.mkdir()
        (d / "SKILL.md").write_text(text, encoding="utf-8")
        for rel, content in (extra or {}).items():
            f = d / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(content if isinstance(content, bytes) else content.encode())
        return d

    def test_good_skill_passes(self):
        d = self.make("protein-per-serving", GOOD.format(name="protein-per-serving"))
        code, out = run(d)
        self.assertEqual(code, 0, out)
        self.assertIn("0 fail, 0 warn", out)

    def test_missing_skill_md(self):
        d = self.root / "empty"
        d.mkdir()
        code, out = run(d)
        self.assertEqual(code, 1)
        self.assertIn("no SKILL.md", out)

    def test_no_frontmatter(self):
        d = self.make("x", "# Just text\n\nRead the page.\n")
        code, out = run(d)
        self.assertEqual(code, 1)
        self.assertIn("no YAML frontmatter", out)

    def test_name_uppercase_fails(self):
        d = self.make("Bad-Name", GOOD.format(name="Bad-Name"))
        code, out = run(d)
        self.assertEqual(code, 1)
        self.assertIn("lowercase", out)

    def test_name_trailing_hyphen_fails(self):
        d = self.make("bad-", GOOD.format(name="bad-"))
        code, out = run(d)
        self.assertEqual(code, 1)

    def test_name_too_long_fails(self):
        n = "a" * 65
        d = self.make(n, GOOD.format(name=n))
        code, out = run(d)
        self.assertEqual(code, 1)
        self.assertIn("up to 64", out)

    def test_name_64_ok(self):
        n = "a" * 64
        d = self.make(n, GOOD.format(name=n))
        code, out = run(d)
        self.assertEqual(code, 0, out)

    def test_missing_description_fails(self):
        d = self.make("nodesc", "---\nname: nodesc\n---\n\nRead the page.\n")
        code, out = run(d)
        self.assertEqual(code, 1)
        self.assertIn("no description", out)

    def test_description_too_long_fails(self):
        desc = "Use when the user asks. " + "x" * 1024
        d = self.make("long", f"---\nname: long\ndescription: {desc}\n---\n\nRead the page.\n")
        code, out = run(d)
        self.assertEqual(code, 1)
        self.assertIn("up to 1024", out)

    def test_folded_description_counts_joined(self):
        text = "---\nname: folded\ndescription: >-\n  Reads the recipe on the current page.\n  Use when the user asks about protein.\n---\n\nRead the page.\n"
        d = self.make("folded", text)
        code, out = run(d, "--json")
        self.assertEqual(code, 0, out)
        self.assertIn('"description_chars": 75', out)

    def test_license_field_warns(self):
        text = GOOD.format(name="lic").replace("description:", "license: MIT\ndescription:", 1)
        d = self.make("lic", text)
        code, out = run(d)
        self.assertEqual(code, 0, out)
        self.assertIn("'license' is not supported", out)

    def test_metadata_non_string_fails(self):
        text = GOOD.format(name="meta").replace("---\n\n#", "metadata:\n  tags: [a, b]\n---\n\n#", 1)
        d = self.make("meta", text)
        code, out = run(d)
        self.assertEqual(code, 1, out)
        self.assertIn("not a plain string", out)

    def test_metadata_strings_ok(self):
        text = GOOD.format(name="meta2").replace("---\n\n#", "metadata:\n  author: someone\n---\n\n#", 1)
        d = self.make("meta2", text)
        code, out = run(d)
        self.assertEqual(code, 0, out)

    def test_script_file_fails(self):
        d = self.make("scr", GOOD.format(name="scr"), {"scripts/run.py": "print(1)\n"})
        code, out = run(d)
        self.assertEqual(code, 1)
        self.assertIn("script or code file", out)

    def test_supported_reference_ok(self):
        d = self.make("ref", GOOD.format(name="ref"), {"references/style-guide.pdf": b"%PDF-1.4"})
        code, out = run(d)
        self.assertEqual(code, 0, out)

    def test_unknown_reference_warns(self):
        d = self.make("img", GOOD.format(name="img"), {"assets/pic.png": b"\x89PNG"})
        code, out = run(d)
        self.assertEqual(code, 0, out)
        self.assertIn("not a documented reference format", out)

    def test_no_trigger_warns(self):
        text = "---\nname: notrig\ndescription: Summarizes the page.\n---\n\nRead the current page.\n"
        d = self.make("notrig", text)
        code, out = run(d)
        self.assertEqual(code, 0, out)
        self.assertIn("no trigger", out)

    def test_elsewhere_warns(self):
        text = "---\nname: away\ndescription: Finds prices. Use when the user asks for prices.\n---\n\nGo to the store website and navigate to the deals section.\n"
        d = self.make("away", text)
        code, out = run(d)
        self.assertIn("elsewhere", out)

    def test_folder_name_mismatch_warns(self):
        d = self.make("other-folder", GOOD.format(name="protein-per-serving"))
        code, out = run(d)
        self.assertEqual(code, 0, out)
        self.assertIn("differs from name", out)

    def test_empty_body_fails(self):
        d = self.make("nobody", "---\nname: nobody\ndescription: Use when the user asks.\n---\n")
        code, out = run(d)
        self.assertEqual(code, 1)
        self.assertIn("no instructions", out)

    def test_crlf_and_bom(self):
        text = "\ufeff" + GOOD.format(name="crlf").replace("\n", "\r\n")
        d = self.make("crlf", text)
        code, out = run(d)
        self.assertEqual(code, 0, out)

    def test_single_file_target(self):
        d = self.make("protein-per-serving", GOOD.format(name="protein-per-serving"))
        code, out = run(d / "SKILL.md")
        self.assertEqual(code, 0, out)

    def test_usage_without_args(self):
        r = subprocess.run([sys.executable, str(CHECK)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
