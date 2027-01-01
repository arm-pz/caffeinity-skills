#!/usr/bin/env python3
"""Read-only projection of SkillEvaluator Tier 1 JSON; never changes scan verdicts."""
import argparse
import json
import re
from collections import Counter
from pathlib import Path


STATES = {"passed", "failed", "incomplete", "skipped", "neutral", "not_run"}


def strings(value):
    if not isinstance(value, list) or not all(isinstance(x, str) for x in value):
        raise ValueError("expected string list")
    return value


def read(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("expected report object")
    return data


def project(data):
    results = data.get("results")
    if results is None and "validator" in data:
        results = [data]
    if not isinstance(results, list) or not results:
        raise ValueError("missing validator results")
    findings, validators, counts = [], [], Counter()
    missing = set(strings(data.get("incomplete_scans", [])))
    required, observed, unavailable = set(), set(), set()
    incomplete_harness = False
    for result in results:
        if not isinstance(result, dict):
            raise ValueError("invalid validator")
        name, state = result.get("validator"), result.get("status")
        if not isinstance(name, str) or state not in STATES:
            raise ValueError("validator name or status missing")
        required.update(strings(result.get("tier1_required_checks", [])))
        publication = result.get("publication_evidence") or {}
        if isinstance(publication, dict) and isinstance(publication.get("check_id"), str):
            observed.add(publication["check_id"])
            if state not in {"passed", "failed"} or result.get("skipped") is True:
                unavailable.add(publication["check_id"])
        if state == "passed" and result.get("passed") is False:
            missing.add(name + ":contradictory-status")
        scans = strings(result.get("incomplete_scans", []))
        missing.update(scans)
        unscanned = strings(result.get("tier1_unscanned_paths", []))
        if unscanned:
            missing.add(name)
        if (state in {"skipped", "not_run"} or result.get("skipped") is True) and result.get("optional_skip") is not True:
            missing.add(name)
        counts[state] += 1
        validators.append({"validator": name, "status": state,
                           "incomplete_scans": scans, "unscanned_paths": unscanned,
                           "optional_skip": result.get("optional_skip") is True})
        rows = result.get("findings")
        if not isinstance(rows, list):
            raise ValueError("validator findings missing")
        for f in rows:
            if not isinstance(f, dict):
                raise ValueError("invalid finding")
            rule = f.get("check_name")
            if not isinstance(rule, str) or not rule:
                raise ValueError("missing check name")
            meta = f.get("metadata") or {}
            if not isinstance(meta, dict):
                raise ValueError("invalid finding metadata")
            # Only evidence coordinates, IDs, and severity. Text can contain sensitive data.
            row = {k: f.get(k) for k in ("finding_id", "occurrence_id", "category",
                                         "severity", "file_path", "line_number")}
            match = re.search(r"\(([A-Z][A-Z0-9_-]*[0-9]+)\)$", rule)
            row.update(validator=name, rule_id=meta.get("rule_id", match.group(1) if match else rule), check_name=rule)
            for key in ("end_line", "end_line_number", "reference_path", "harness", "effect", "target_path"):
                if key in meta:
                    row[key] = meta[key]
            evidence = meta.get("skillspector_evidence")
            if isinstance(evidence, dict):
                row["artifact_evidence"] = {k: evidence[k] for k in ("target_path", "target_disposition")
                                            if k in evidence and isinstance(evidence[k], str)}
                reasons = evidence.get("reasons")
                if isinstance(reasons, list):
                    row["artifact_evidence"]["reasons"] = [
                        {k: x[k] for k in ("reason_code", "start_line", "end_line")
                         if k in x and isinstance(x[k], (str, int))}
                        for x in reasons if isinstance(x, dict)]
            refs = meta.get("skillspector_occurrences", meta.get("reference_occurrences"))
            if isinstance(refs, list):
                row["reference_occurrences"] = [
                    {k: x[k] for k in ("path", "file", "file_path", "line", "line_number", "start_line", "end_line")
                     if k in x and isinstance(x[k], (str, int))}
                    for x in refs if isinstance(x, dict)]
            if meta.get("effect") == "not_loaded":
                incomplete_harness = True
            findings.append(row)
    report_state = data.get("overall_status", data.get("status"))
    if report_state not in STATES:
        raise ValueError("missing report verdict")
    missing.update(required - observed)
    missing.update(required & unavailable)
    expected = {"schema", "security", "pii", "license", "code-integrity", "unicode", "version", "quality", "lint"}
    coverage_unverified = not expected.issubset(required) or not expected.issubset(observed)
    if coverage_unverified:
        missing.add("required-check-lineup-unverified")
    if data.get("overall_passed") is False and report_state == "passed":
        missing.add("contradictory-report-status")
    hold = bool(incomplete_harness or missing or report_state != "passed" or counts["failed"] or counts["incomplete"] or counts["not_run"])
    return {"reported_status": report_state, "hold": hold, "harness_not_loaded": incomplete_harness,
            "coverage_unverified": coverage_unverified, "required_checks": sorted(required), "observed_check_ids": sorted(observed),
            "incomplete_scans": sorted(missing), "counts": {s: counts[s] for s in sorted(STATES)},
            "validators": validators, "findings": findings}


def identity(row):
    # An occurrence identifies a concrete location; even duplicate IDs retain multiplicity.
    return tuple(row.get(k) for k in ("validator", "check_name", "rule_id", "file_path",
                                      "line_number", "occurrence_id", "finding_id"))


def compare(before, after):
    b, a = project(before), project(after)
    bc, ac = Counter(map(identity, b["findings"])), Counter(map(identity, a["findings"]))
    def take(rows, counter):
        out = []
        for row in rows:
            k = identity(row)
            if counter[k]:
                counter[k] -= 1
                out.append(row)
        return out
    return {"before": b, "after": a,
            "retained": take(a["findings"], bc & ac),
            "added": take(a["findings"], ac - bc),
            "absent_unverified": take(b["findings"], bc - ac),
            "review_required": True,
            "note": "Absence is not a verified fix. Review scope, versions, source and tests."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    a = subs.add_parser("audit")
    a.add_argument("report")
    c = subs.add_parser("compare")
    c.add_argument("before")
    c.add_argument("after")
    args = parser.parse_args()
    try:
        result = project(read(args.report)) if args.command == "audit" else compare(
            read(args.before), read(args.after))
        print(json.dumps(result, indent=2, ensure_ascii=True, sort_keys=True))
    except (ValueError, OSError, TypeError):
        parser.exit(2, "Invalid or unreadable report; no pass claimed.\n")
    # Successful parsing is not an acceptance verdict. Explicit HOLD is in the JSON.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
