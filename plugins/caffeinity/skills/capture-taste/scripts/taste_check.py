#!/usr/bin/env python3
"""Deterministic validator for capture-taste artifacts.

Stdlib only, offline, zero paid API calls.

Subcommands:
  validate-taste <taste.md>
      Verify every rule row has a valid ID, explicit scope (global | domain:<slug> | project:<slug>),
      a concrete 1-sentence reason, and no single-project prop promoted to global without >=2 distinct projects
      or a separate 'user-approved' entry in Source.
  filter <taste.md> --project <slug> --domain <slug>
      Print active rules (JSON) for the given project and domain, excluding all other projects/domains.
  check-brief --taste <taste.md> --project <slug> --domain <slug> --constraints <constraints.json> --brief <brief.txt>
      Verify:
        1) No rule from another project:* leaked into the brief.
        2) Every explicit voice-to-brief constraint (exact values, keep/do-not-touch items,
           full negations such as "Do not mention pricing", stop point) survived in the brief.
  check-review <review.md>
      Verify honest review gate compliance: valid Verdict (PASS | FIX | START OVER),
      quoted findings with rule IDs when not PASS, and NO rewritten draft
      (any line outside the Verdict line, Findings heading and "- " findings fails).
"""
import argparse
import json
import re
import sys
from pathlib import Path

SCOPE_RE = re.compile(r"^(global|domain:[a-z0-9]+(?:-[a-z0-9]+)*|project:[a-z0-9]+(?:-[a-z0-9]+)*)$")
ID_RE = re.compile(r"^T-\d{3,}$")
VAGUE_REASONS = {
    "feels off",
    "looks bad",
    "boring",
    "not good",
    "don't like it",
    "didn't like it",
    "bad",
    "meh",
}
REWRITE_MARKERS = [
    re.compile(
        r"\b(suggested\s+rewrite|rewritten\s+(version|draft|copy|paragraphs?)|"
        r"here(\s+is|['\u2019]s)\s+((a|an|the)\s+)?(better|fixed|improved)\s+(version|draft|paragraph)|"
        r"(fixed|improved|better)\s+(version|draft|paragraph)\s*:)",
        re.I,
    ),
    re.compile(r"\x60\x60\x60"),
]
# The only non-blank lines the review contract allows.
REVIEW_LINE_RE = re.compile(r"Verdict:\s*(PASS|FIX|START OVER)|Findings:(\s*none\.?)?|- .+", re.I)
QUOTED_RE = re.compile(r'"[^"\n]*"')
# One Source entry: "<project-slug> batch #<n>", optionally followed by a note.
SOURCE_PROJECT_RE = re.compile(r"(?:project:)?([a-z0-9]+(?:-[a-z0-9]+)*)\s+batch\s+#?\d+\b", re.I)
APPROVAL_RE = re.compile(r"user-approved(\s+\d{4}-\d{2}-\d{2})?", re.I)


def parse_taste_table(text: str) -> list[dict]:
    """Parse markdown table rows under '## Rules'."""
    rows: list[dict] = []
    in_rules = False
    headers: list[str] = []
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("## "):
            in_rules = line.lower().startswith("## rules")
            headers = []
            continue
        if not in_rules:
            continue
        if not line.startswith("|"):
            if rows:
                break
            continue
        if re.fullmatch(r"\|[\s:|-]+\|?", line):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not headers:
            headers = [h.lower() for h in cells]
            continue
        if len(cells) < 5:
            rows.append({"_raw": line, "_error": f"expected at least 5 columns, got {len(cells)}"})
            continue
        row = {
            "id": cells[0],
            "scope": cells[1],
            "rule": cells[2],
            "reason": cells[3],
            "source": cells[4],
            "date": cells[5] if len(cells) > 5 else "",
        }
        rows.append(row)
    return rows


NEGATION_RE = re.compile(
    r"\b(no|not|never|none|nor|neither|nothing|without|avoid|exclude|omit|skip|cannot|\w+n't)\b", re.I
)


def norm_phrase(text: str) -> str:
    """Lowercase, straighten apostrophes, collapse whitespace and drop closing punctuation."""
    return " ".join(text.replace("\u2019", "'").lower().split()).rstrip(".!;,")


def global_source_ok(source: str) -> bool:
    """True when Source cites two distinct projects or has a standalone user-approved entry."""
    entries = [e.strip() for e in re.sub(r"\([^)]*\)", "", source).split(";")]
    if any(APPROVAL_RE.fullmatch(e) for e in entries):
        return True
    matches = (SOURCE_PROJECT_RE.match(e) for e in entries)
    return len({m.group(1).lower() for m in matches if m}) >= 2


def validate_taste(path: Path) -> tuple[list[str], list[dict]]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    rows = parse_taste_table(text)
    if not rows:
        errors.append("no rule rows found under '## Rules' table")
        return errors, rows

    seen_ids: set[str] = set()
    for idx, row in enumerate(rows, 1):
        if "_error" in row:
            errors.append(f"row {idx}: {row['_error']}")
            continue
        rid, scope, rule, reason, source = (
            row["id"],
            row["scope"],
            row["rule"],
            row["reason"],
            row["source"],
        )
        if not ID_RE.match(rid):
            errors.append(f"row {idx} ({rid!r}): ID must match T-001 format")
        if rid in seen_ids:
            errors.append(f"row {idx} ({rid}): duplicate rule ID")
        seen_ids.add(rid)

        if not SCOPE_RE.match(scope):
            errors.append(
                f"row {idx} ({rid}): invalid scope {scope!r}; must be global, domain:<slug>, or project:<slug>"
            )
        if not rule or len(rule) < 5:
            errors.append(f"row {idx} ({rid}): rule text is empty or too short")
        clean_reason = reason.strip().rstrip(".").lower()
        if not clean_reason or len(clean_reason) < 12 or clean_reason in VAGUE_REASONS:
            errors.append(
                f"row {idx} ({rid}): reason must be a concrete 1-sentence rejection explanation, got {reason!r}"
            )
        if not source:
            errors.append(f"row {idx} ({rid}): missing source/batch attribution")
        # Guard against silently promoting a single-project rejection to global without explicit approval or >=2 projects
        if scope == "global" and not global_source_ok(source):
            errors.append(
                f"row {idx} ({rid}): global rule requires >=2 project sources that differ "
                "('<project-slug> batch #<n>' entries separated by ';') or a separate 'user-approved' entry in Source"
            )
    return errors, rows


def filter_rules(rows: list[dict], project: str, domain: str) -> tuple[list[dict], list[dict]]:
    active, excluded = [], []
    want_proj = f"project:{project}" if project else None
    want_dom = f"domain:{domain}" if domain else None
    for r in rows:
        if "_error" in r:
            continue
        sc = r["scope"]
        if sc == "global" or (want_proj and sc == want_proj) or (want_dom and sc == want_dom):
            active.append(r)
        else:
            excluded.append(r)
    return active, excluded


def check_brief(taste_path: Path, project: str, domain: str, constraints_path: Path, brief_path: Path) -> list[str]:
    errors, rows = validate_taste(taste_path)
    if errors:
        return [f"taste.md invalid: {e}" for e in errors]

    brief_text = brief_path.read_text(encoding="utf-8")
    brief_low = brief_text.lower()
    constraints = json.loads(constraints_path.read_text(encoding="utf-8"))

    _, excluded = filter_rules(rows, project, domain)

    # 1. Check cross-project leakage from other project:* rules
    for r in excluded:
        if not r["scope"].startswith("project:"):
            continue
        rule_low = r["rule"].lower().strip()
        core = re.sub(r"^(use|keep|show|include|avoid|add)\s+(a|an|the)?\s*", "", rule_low).strip()
        if core and len(core) >= 6 and core in brief_low:
            errors.append(
                f"cross-project leak: excluded rule {r['id']} ({r['scope']}) phrase {core!r} appeared in brief for project:{project}"
            )

    # 2. Check explicit voice-to-brief constraints survived
    for val in constraints.get("must_include", []):
        if val.lower() not in brief_low:
            errors.append(f"missing explicit voice-to-brief constraint: {val!r}")

    # The brief is an instruction, so a surviving negation is the whole phrase, e.g. "Do not mention pricing".
    if "must_not_include" in constraints:
        errors.append(
            "constraints key 'must_not_include' is not supported; "
            "list each full negation from the brief under 'negations'"
        )
    brief_norm = norm_phrase(brief_text)
    for neg in constraints.get("negations", []):
        if not NEGATION_RE.search(neg.replace("\u2019", "'")):
            errors.append(f"negations entry must be the full negation (e.g. 'Do not mention pricing'), got {neg!r}")
        elif norm_phrase(neg) not in brief_norm:
            errors.append(f"dropped explicit negation: {neg!r}")

    for item in constraints.get("preserve_items", []):
        if item.lower() not in brief_low:
            errors.append(f"dropped preserved/do-not-touch item: {item!r}")

    stop_point = constraints.get("stop_point")
    if stop_point and stop_point.lower() not in brief_low:
        errors.append(f"missing explicit stop point: {stop_point!r}")

    return errors


def check_review(review_path: Path) -> list[str]:
    errors: list[str] = []
    text = review_path.read_text(encoding="utf-8")

    vm = re.search(r"^Verdict:\s*(PASS|FIX|START OVER)\s*$", text, re.M)
    if not vm:
        errors.append("missing or invalid 'Verdict: PASS | FIX | START OVER' line")
        return errors
    verdict = vm.group(1)

    for ln in text.splitlines():
        if ln.strip() and not REVIEW_LINE_RE.fullmatch(ln.strip()):
            errors.append(
                "review gate violated no-rewrite rule (only the Verdict line, the Findings heading and "
                f"one-line '- ' findings are allowed): {ln.strip()}"
            )

    # Quoted text is the draft being cited, so it may contain these words.
    unquoted = QUOTED_RE.sub('""', text)
    for rx in REWRITE_MARKERS:
        if rx.search(unquoted):
            errors.append("review gate violated no-rewrite rule (contains rewrite marker or fenced draft block)")
            break

    finding_lines = [ln.strip() for ln in text.splitlines() if ln.strip().startswith("- ")]
    if verdict == "PASS":
        if finding_lines:
            errors.append("Verdict is PASS but non-empty Findings bullets were listed")
    else:
        if not finding_lines:
            errors.append(f"Verdict is {verdict} but no Findings bullets were listed")
        for fl in finding_lines:
            if not re.search(r"\[(T-\d{3,}|BRIEF)\]", fl):
                errors.append(f"finding missing rule ID [T-xxx] or [BRIEF]: {fl}")
            if not re.search(r'"[^"]+"', fl):
                errors.append(f"finding missing exact quoted offending text: {fl}")

    return errors


def main() -> int:
    ap = argparse.ArgumentParser(description="Deterministic checker for capture-taste")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_val = sub.add_parser("validate-taste")
    p_val.add_argument("taste", type=Path)

    p_flt = sub.add_parser("filter")
    p_flt.add_argument("taste", type=Path)
    p_flt.add_argument("--project", default="")
    p_flt.add_argument("--domain", default="")

    p_brf = sub.add_parser("check-brief")
    p_brf.add_argument("--taste", type=Path, required=True)
    p_brf.add_argument("--project", default="")
    p_brf.add_argument("--domain", default="")
    p_brf.add_argument("--constraints", type=Path, required=True)
    p_brf.add_argument("--brief", type=Path, required=True)

    p_rev = sub.add_parser("check-review")
    p_rev.add_argument("review", type=Path)

    args = ap.parse_args()

    if args.cmd == "validate-taste":
        errs, rows = validate_taste(args.taste)
        if errs:
            for e in errs:
                print(f"FAIL  {e}")
            return 1
        print(f"PASS  {len(rows)} taste rules valid")
        return 0

    if args.cmd == "filter":
        errs, rows = validate_taste(args.taste)
        if errs:
            for e in errs:
                print(f"FAIL  {e}", file=sys.stderr)
            return 1
        active, excluded = filter_rules(rows, args.project, args.domain)
        print(json.dumps({"active": active, "excluded": excluded}, indent=2))
        return 0

    if args.cmd == "check-brief":
        errs = check_brief(args.taste, args.project, args.domain, args.constraints, args.brief)
        if errs:
            for e in errs:
                print(f"FAIL  {e}")
            return 1
        print("PASS  brief respects scope isolation and preserves all explicit voice-to-brief constraints")
        return 0

    if args.cmd == "check-review":
        errs = check_review(args.review)
        if errs:
            for e in errs:
                print(f"FAIL  {e}")
            return 1
        print("PASS  review gate output is valid and contains no rewrite")
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
