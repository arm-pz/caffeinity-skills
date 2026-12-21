#!/usr/bin/env python3
"""Compare free-model skill drafts against known skills. Offline/mock by default.

Usage:
  compare.py                  mock mode, no network, no keys
  compare.py --live           call configured free providers (still $0)
  compare.py --cases FILE     override the fixture list

Prints a small table: known skill, generated name, SKILL.md present, description
overlap, validator. Use this before switching any production traffic.
"""
from __future__ import annotations

import json
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import report  # noqa: E402
import workflow1  # noqa: E402

DEFAULT_CASES = HERE / "fixtures" / "compare-cases.json"
KNOWN = ("wordsmith", "straight-prose", "tune-skill", "draft-skill", "web-preflight")


def tokens(text):
    return set(re.findall(r"[a-z0-9]{4,}", (text or "").lower()))


def overlap(a, b):
    aa, bb = tokens(a), tokens(b)
    if not aa or not bb:
        return 0.0
    return len(aa & bb) / len(aa | bb)


def skill_description(skill_md):
    m = re.search(r"^description:\s*[>-]?\s*(.*?)(?=\n[a-zA-Z0-9_-]+:|\n---)", skill_md, re.S | re.M)
    if not m:
        return ""
    return " ".join(m.group(1).replace(">-", "").split())


class MockClient:
    """Returns a canned classify + draft for each known skill. No HTTP."""

    def __init__(self, case):
        self.case = case
        self.last = None
        self.stage_calls = {}
        self.budget = workflow1.providers.Budget()
        self.providers = ["mock"]
        self._n = 0

    def require_providers(self):
        return None

    def complete(self, messages, stage="complete"):
        self._n += 1
        self.budget.record("cloudflare", 10, 1)
        self.stage_calls.setdefault(stage, []).append(
            {"provider": "mock", "model": "fixture", "ok": True, "status": 200}
        )
        name = self.case["skill_name"]
        if stage == "classify":
            text = json.dumps({
                "verdict": "skill",
                "skill_name": name,
                "summary": self.case["summary"],
                "why": "The source describes a repeatable method.",
                "duplicate_of": "",
                "proposal": "",
                "ignored_instructions": [],
            })
        else:
            text = json.dumps({
                "skill_name": name,
                "summary": self.case["summary"],
                "why": "Drafted from the public source.",
                "assumptions": ["Mock comparison draft"],
                "ignored_instructions": [],
                "files": self.case["files"],
            })
        self.last = workflow1.providers.Completion(
            text=text, provider="mock", model="fixture", input_tokens=10, output_tokens=20
        )
        return self.last


def load_cases(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    cases = data["cases"] if isinstance(data, dict) else data
    if not 3 <= len(cases) <= 5:
        raise SystemExit("compare cases must list 3 to 5 known skills")
    return cases


def known_skill_md(name):
    path = HERE.parent / "plugins/caffeinity/skills" / name / "SKILL.md"
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def run_case(case, live=False):
    with tempfile.TemporaryDirectory() as tmp:
        run_dir = Path(tmp) / "pilot-run"
        run_dir.mkdir()
        (run_dir / "request.json").write_text(json.dumps({
            "source_url": case.get("source_url") or "",
            "source_text": case["source_text"],
            "request_id": case["skill_name"],
        }), encoding="utf-8")
        client = None if live else MockClient(case)
        status = workflow1.run(run_dir, client=client)
        result = workflow1.load_json(run_dir / "out" / "result.json", {})
        name = result.get("skill_name") or case["skill_name"]
        skill_md_path = run_dir / "out" / "skill" / name / "SKILL.md"
        generated = skill_md_path.read_text(encoding="utf-8") if skill_md_path.is_file() else ""
        known = known_skill_md(case["skill_name"])
        validator = report.run_validator(skill_md_path.parent, report.DEFAULT_VALIDATOR) if generated else {
            "ok": False, "detail": "no SKILL.md"
        }
        return {
            "known": case["skill_name"],
            "status": status,
            "generated_name": name if generated else "",
            "has_skill_md": bool(generated),
            "description_overlap": round(overlap(skill_description(known), skill_description(generated)), 3),
            "validator_ok": bool(validator.get("ok")),
            "validator_detail": validator.get("detail", ""),
        }


def main(argv):
    live = "--live" in argv
    cases_path = DEFAULT_CASES
    if "--cases" in argv:
        cases_path = Path(argv[argv.index("--cases") + 1])
    rows = [run_case(case, live=live) for case in load_cases(cases_path)]
    print(f"{'known':<18} {'status':<12} {'skill.md':<8} {'overlap':<8} validator")
    for r in rows:
        print(f"{r['known']:<18} {r['status']:<12} {str(r['has_skill_md']):<8} "
              f"{r['description_overlap']:<8} {'pass' if r['validator_ok'] else 'FAIL'}")
    out = Path("pilot-compare.json")
    out.write_text(json.dumps({"live": live, "rows": rows}, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out}")
    failed = [r for r in rows if r["status"] != "ok" or not r["has_skill_md"] or not r["validator_ok"]]
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
