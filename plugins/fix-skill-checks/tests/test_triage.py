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

# These are a distinct set: reconstructions of the Jan 1 Markdown report's
# 43 non-passing sections. They are not original JSON, source files, or fresh
# scans. Synthetic IDs/paths intentionally replace all repository identities.
from collections import Counter

benchmark = json.loads((Path(__file__).parent /
                        "fixtures/jan01-benchmark-sanitized.json").read_text(encoding="utf-8"))
assert benchmark["catalog_summary"] == {"total": 112, "passed": 69, "failed": 42, "incomplete": 1}
assert len(benchmark["cases"]) == 43
assert Counter(c["reported_status"] for c in benchmark["cases"]) == {"failed": 42, "incomplete": 1}
assert len({c["case_id"] for c in benchmark["cases"]}) == 43
projected = []
incomplete_statuses = Counter()
details = 0
with tempfile.TemporaryDirectory() as td:
    path = Path(td) / "synthetic-report.json"
    for case in benchmark["cases"]:
        inp = case["synthetic_report"]
        expected_rows = [f for v in inp["results"] for f in v["findings"]]
        details += case["reported_detail_records"]
        assert len(expected_rows) + len(inp["incomplete_scans"]) == case["reported_detail_records"]
        path.write_text(json.dumps(inp), encoding="utf-8")
        run = subprocess.run([sys.executable, str(P), "audit", str(path)],
                             capture_output=True, text=True, check=False)
        assert run.returncode == 0, case["case_id"]
        result = json.loads(run.stdout)
        assert result["hold"] and result["coverage_unverified"], case["case_id"]
        assert result["reported_status"] == case["reported_status"], case["case_id"]
        if inp["incomplete_scans"]:
            assert "skillspector" in result["incomplete_scans"], case["case_id"]
            incomplete_statuses[result["reported_status"]] += 1
            if case["reported_status"] == "failed":
                assert result["counts"]["failed"] >= 1
        assert len(result["findings"]) == len(expected_rows), case["case_id"]
        for f, out in zip(expected_rows, result["findings"]):
            assert out["rule_id"] == f["check_name"] and out["check_name"] == f["check_name"]
            for field in ("finding_id", "occurrence_id", "file_path", "line_number", "severity", "category"):
                assert out[field] == f[field], (case["case_id"], field)
            if f["file_path"]:
                assert f["file_path"].startswith("synthetic/")
            assert "message" not in out and "line_content" not in out
            if "skillspector_evidence" in f["metadata"]:
                assert out["artifact_evidence"] == f["metadata"]["skillspector_evidence"]
            if "effect" in f["metadata"]:
                assert out["effect"] == f["metadata"]["effect"]
        projected.extend(result["findings"])
        repeat = mod.compare(inp, inp)
        assert len(repeat["retained"]) == len(expected_rows)
        assert not repeat["added"] and not repeat["absent_unverified"]
        # An empty partial report still cannot verify fixes, even if it claims PASS.
        changed = report([], "passed")
        difference = mod.compare(inp, changed)
        assert difference["after"]["hold"] and difference["review_required"]
        assert len(difference["absent_unverified"]) == len(expected_rows)

assert details == 259
assert incomplete_statuses == {"failed": 1, "incomplete": 1}
assert len(projected) == 257
assert Counter(f["category"] for f in projected) == {
    "Security Scan": 220, "Code Risk Analysis": 11, "Schema & Repository Governance": 3,
    "Harness": 3, "QUALITY": 8, "PII Scan": 12,
}
assert sum(f["file_path"] is not None for f in projected) == 254
assert sum(f["line_number"] is not None for f in projected) == 243
rules = Counter(f["rule_id"] for f in projected)
assert rules["AE1"] == 36 and rules["P5"] == 1 and rules["B104"] == 2
assert Counter(f["effect"] for f in projected if "effect" in f) == {"degraded": 2, "not_loaded": 1}
assert Counter(f["artifact_evidence"]["target_path"].split("/")[1]
               for f in projected if f["rule_id"] == "AE1") == {"scripts": 19, "docs": 11, "assets": 6}
print("PASS: 43/43 report-derived reconstructed cases HOLD; 257/257 findings retained; "
      "259 detail records, 2 explicit incomplete scanner records, 43/43 comparisons, "
      "43/43 absent-finding controls; raw JSON/scans unavailable")
