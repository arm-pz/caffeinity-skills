import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "audit_report_check.py"

GOOD = """# Google Account security audit

Account: personal
Date: 2026-12-25

## Signed-in devices
Status: action needed
Evidence: two sessions named Windows, one of them not recognized
Notes: sign out the unrecognized session

## Linked apps
Status: ok
Evidence: three linked apps, all still used
Notes:

## Passkeys
Status: action needed
Evidence: no passkeys listed
Notes: create one on a device they own

## 2-Step Verification
Status: ok
Evidence: they said 2-Step Verification is on
Notes:

## Recovery information
Status: not checked
Evidence:
Notes:

## Recovery contacts
Status: not applicable
Evidence:
Notes: Workspace account, which cannot add recovery contacts

## Open actions
1. Review the unrecognized session — https://support.google.com/accounts/answer/3067630
"""


def run(text):
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as fh:
        fh.write(text)
        name = fh.name
    proc = subprocess.run([sys.executable, str(SCRIPT), name], capture_output=True, text=True)
    Path(name).unlink(missing_ok=True)
    return proc


class ReportCheckTests(unittest.TestCase):
    def test_good_report_passes(self):
        proc = run(GOOD)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn("0 fail", proc.stdout)

    def test_missing_section_fails(self):
        proc = run(GOOD.replace("## Passkeys\n", "## Something else\n"))
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("missing section: Passkeys", proc.stdout)

    def test_ok_without_evidence_fails(self):
        bad = GOOD.replace(
            "Status: ok\nEvidence: three linked apps, all still used",
            "Status: ok\nEvidence:",
        )
        proc = run(bad)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("needs Evidence", proc.stdout)

    def test_unchecked_marked_ok_without_evidence_fails(self):
        bad = GOOD.replace(
            "## Recovery information\nStatus: not checked\nEvidence:",
            "## Recovery information\nStatus: ok\nEvidence:",
        )
        proc = run(bad)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("Recovery information", proc.stdout)

    def test_unknown_status_fails(self):
        bad = GOOD.replace("Status: action needed\nEvidence: no passkeys listed", "Status: pass\nEvidence: no passkeys listed")
        proc = run(bad)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("not allowed", proc.stdout)

    def test_not_applicable_without_reason_fails(self):
        bad = GOOD.replace("Notes: Workspace account, which cannot add recovery contacts", "Notes:")
        proc = run(bad)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("needs a reason", proc.stdout)

    def test_secret_fails(self):
        proc = run(GOOD + "\npassword: hunter2\n")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("password or verification code", proc.stdout)

    def test_not_checked_with_evidence_fails(self):
        bad = GOOD.replace(
            "## Recovery information\nStatus: not checked\nEvidence:",
            "## Recovery information\nStatus: not checked\nEvidence: recovery email is current",
        )
        proc = run(bad)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("not checked but Evidence", proc.stdout)

    def test_missing_file_fails(self):
        proc = subprocess.run([sys.executable, str(SCRIPT), "/tmp/does-not-exist-audit.md"], capture_output=True, text=True)
        self.assertNotEqual(proc.returncode, 0)

    def test_usage_without_argument(self):
        proc = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2)


if __name__ == "__main__":
    unittest.main()
