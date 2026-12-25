#!/usr/bin/env python3
"""Check a Google Account security audit report.

Usage: python3 scripts/audit_report_check.py REPORT.md

Fails when a required area is missing, a status is not one of the four allowed
values, an ok or action-needed area has no evidence, a not-applicable area has
no reason, or the report appears to contain a password or verification code.
Standard library only.
"""
import re
import sys
from pathlib import Path

AREAS = [
    "Signed-in devices",
    "Linked apps",
    "Passkeys",
    "2-Step Verification",
    "Recovery information",
    "Recovery contacts",
]
STATUSES = {"ok", "action needed", "not checked", "not applicable"}
SECRET_RE = re.compile(
    r"(?im)^[ \t]*(password|passwd|passcode|recovery code|backup code|verification code|otp|2sv code)\s*[:=]\s*\S+"
)


def sections(text):
    found = {}
    current = None
    buf = []
    for line in text.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            if current is not None:
                found[current] = "\n".join(buf)
            current = m.group(1).strip()
            buf = []
        elif current is not None:
            buf.append(line)
    if current is not None:
        found[current] = "\n".join(buf)
    return found


def field(body, name):
    m = re.search(rf"(?im)^[ \t]*{name}[ \t]*:[ \t]*(.*)$", body)
    if not m:
        return None
    return m.group(1).strip()


def check(text):
    problems = []
    if SECRET_RE.search(text):
        problems.append("report appears to contain a password or verification code")
    found = sections(text)
    for area in AREAS:
        if area not in found:
            problems.append(f"missing section: {area}")
            continue
        body = found[area]
        status = field(body, "Status")
        if status is None:
            problems.append(f"{area}: missing Status")
            continue
        status_norm = status.lower()
        if status_norm not in STATUSES:
            problems.append(f"{area}: status '{status}' is not allowed")
            continue
        evidence = field(body, "Evidence")
        notes = field(body, "Notes") or ""
        if status_norm in {"ok", "action needed"}:
            if not evidence or evidence.lower() in {"blank", "none", "n/a", "-", "not checked"}:
                problems.append(f"{area}: status '{status_norm}' needs Evidence from what the person confirmed")
        if status_norm == "not applicable" and not notes:
            problems.append(f"{area}: not applicable needs a reason in Notes")
        if status_norm == "not checked" and evidence and evidence.lower() not in {"blank", ""}:
            # Evidence on an unchecked area is contradictory.
            if evidence.lower() not in {"or blank"}:
                problems.append(f"{area}: not checked but Evidence is filled in")
    if "Open actions" not in found and not re.search(r"(?im)^##\s+Open actions\s*$", text):
        problems.append("missing section: Open actions")
    return problems


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    path = Path(argv[1])
    if not path.is_file():
        print(f"FAIL  no such file: {path}")
        return 1
    problems = check(path.read_text(encoding="utf-8"))
    for p in problems:
        print(f"FAIL  {p}")
    if problems:
        print(f"\n{len(problems)} fail")
        return 1
    print("0 fail")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
