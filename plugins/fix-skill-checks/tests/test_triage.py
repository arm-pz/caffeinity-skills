#!/usr/bin/env python3
"""Synthetic Tier 1 fixtures, never actual catalog reports."""
import importlib.util
import json
import tempfile
import subprocess
import sys
from pathlib import Path

P = Path(__file__).resolve().parents[1] / "skills/fix-skill-checks/scripts/triage.py"
spec = importlib.util.spec_from_file_location("triage", P)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

def f(rule, path, line):
    return {"finding_id": rule, "occurrence_id": str(line), "category": "security",
            "severity": "medium", "check_name": rule, "file_path": path,
            "line_number": line, "line_content": "PRIVATE FIXTURE CONTENT", "metadata": {}}

def report(rows, status="failed", missing=None):
    return {"overall_status": status, "incomplete_scans": missing or [],
            "results": [{"validator": "security", "status": status,
                         "findings": rows, "incomplete_scans": missing or []}]}

rows = [f("P5", "study-system/SKILL.md", 10),
        f("CP-DESC-LIMIT", "agent-audit/SKILL.md", 2),
        f("Artifact coverage (AE1)", "scripts/helper.py", 3),
        f("Artifact coverage (AE1)", "assets/image.png", 4),
        f("Artifact coverage (AE1)", "references/guide.md", 5),
        f("B104", "scripts/server.py", 6),
        f("gitleaks-example", "references/example.md", 7)]
base = report(rows, missing=["gitleaks"])
a = mod.project(base)
assert a["hold"] and a["counts"]["failed"] == 1 and "gitleaks" in a["incomplete_scans"]
assert [x["rule_id"] for x in a["findings"]][2:5] == ["AE1"] * 3
assert [x["file_path"] for x in a["findings"]][2:5] == ["scripts/helper.py", "assets/image.png", "references/guide.md"]
assert "PRIVATE FIXTURE CONTENT" not in json.dumps(a)
after = report(rows[2:] + [f("P5", "other/SKILL.md", 12)])
delta = mod.compare(base, after)
assert len(delta["retained"]) == 5 and len(delta["added"]) == 1 and len(delta["absent_unverified"]) == 2
assert delta["review_required"]
assert mod.project(report([], "incomplete"))["hold"]
assert mod.project(report([], "passed"))["hold"]
complete = report([], "passed")
expected = ["schema", "security", "pii", "license", "code-integrity", "unicode", "version", "quality", "lint"]
complete["results"] = [{"validator":name,"status":"passed","findings":[],"tier1_required_checks":expected,"publication_evidence":{"check_id":name}} for name in expected]
assert not mod.project(complete)["hold"]
assert mod.project(report([], "passed", ["bandit"]))["hold"]
assert len(mod.compare(report([rows[0]]*2), report([rows[0]]))["absent_unverified"]) == 1
for x in ({}, {"overall_status":"passed","results":[]}, {"status":"passed","validator":"security"}):
    try:
        mod.project(x)
    except ValueError:
        pass
    else:
        raise AssertionError("malformed report accepted")
with tempfile.TemporaryDirectory() as td:
    p = Path(td)/"report.json"
    p.write_text(json.dumps(base))
    run = subprocess.run([sys.executable, str(P), "audit", str(p)], capture_output=True, text=True, check=False)
    assert run.returncode == 0 and json.loads(run.stdout)["hold"], run.stderr
    assert "PRIVATE FIXTURE CONTENT" not in run.stdout
    p.write_text("{}")
    run = subprocess.run([sys.executable, str(P), "audit", str(p)], capture_output=True, text=True, check=False)
    assert run.returncode == 2
# Labeled synthetic 42 FAILED / 1 INCOMPLETE; no claim that these are benchmark records.
fixtures = [report([rows[i % len(rows)]]) for i in range(42)] + [report([], "incomplete")]
assert sum(mod.project(r)["hold"] for r in fixtures) == 43
print("PASS: fixture triage, deltas, invalid reports, private snippet exclusion, 43 synthetic non-passing cases")
