#!/usr/bin/env python3
"""Check that every number and date in a weekly update draft appears in the notes.

Usage:
    python check_update.py --notes NOTES.txt --draft DRAFT.txt
    python check_update.py --notes NOTES.txt --draft DRAFT.txt --json

What it does:
  - Pulls every number and date out of the notes and out of the draft.
  - CHANGED or ADDED: a number or date in the draft that is not in the notes.
    If a number from the notes is missing from the draft too, the two are paired
    as a likely change (for example 12 in the notes, 15 in the draft).
  - LEFT OUT: a number or date in the notes that is not in the draft. A short
    update may leave small details out on purpose, so this is a note to look at,
    not a failure.
  - A draft number on a line that carries the flag "[not in your notes" is
    listed as FLAGGED and does not fail, because the reader can see it.

Numbers are compared by value, so "1,200" and "1200" match, and "40%" matches "40".
Dates are compared by day and month, so "12 Dec", "Dec 12" and "12/12" match.
Times such as "3pm" count as numbers. List markers such as "1." at the start of a
line are ignored.

Exit codes: 0 pass, 1 a number or date in the draft is not in the notes, 2 bad input.
Standard library only. Python 3.8 or later.
"""
import argparse
import json
import re
import sys
from collections import Counter

MONTHS = {
    "jan": 1, "january": 1, "feb": 2, "february": 2, "mar": 3, "march": 3,
    "apr": 4, "april": 4, "may": 5, "jun": 6, "june": 6, "jul": 7, "july": 7,
    "aug": 8, "august": 8, "sep": 9, "sept": 9, "september": 9, "oct": 10,
    "october": 10, "nov": 11, "november": 11, "dec": 12, "december": 12,
}
MONTH_WORD = "|".join(sorted(MONTHS, key=len, reverse=True))
FLAG = "[not in your notes"

DATE_PATTERNS = [
    # 2026-12-12
    (re.compile(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b"), ("y", "m", "d")),
    # 12/12, 12/12/2026, 12-12-2026 (day first)
    (re.compile(r"\b(\d{1,2})[/-](\d{1,2})(?:[/-](\d{2,4}))?\b"), ("d", "m", "y")),
    # 12 Dec, 12th December, 12 Dec 2026
    (re.compile(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(" + MONTH_WORD + r")\b\.?(?:,?\s+(\d{4}))?", re.I), ("d", "mon", "y")),
    # Dec 12, December 12th, Dec 12, 2026
    (re.compile(r"\b(" + MONTH_WORD + r")\.?\s+(\d{1,2})(?:st|nd|rd|th)?\b(?:,?\s+(\d{4}))?", re.I), ("mon", "d", "y")),
]
NUMBER_RE = re.compile(r"(?<![\w.])\d+(?:,\d{3})*(?:\.\d+)?(?!(?!am\b|pm\b)\w)")
LIST_MARKER_RE = re.compile(r"^\s*\d+[.)]\s+")


def _month(token):
    return MONTHS[token.lower().rstrip(".")]


def extract(text):
    """Return a list of (kind, key, written, line_no, flagged) for numbers and dates."""
    found = []
    for line_no, line in enumerate(text.splitlines(), 1):
        flagged = FLAG in line.lower()
        marker = LIST_MARKER_RE.match(line)
        skip_until = marker.end() if marker else 0
        taken = []

        def overlaps(a, b):
            return any(a < e and s < b for s, e in taken)

        for pattern, order in DATE_PATTERNS:
            for m in pattern.finditer(line):
                if m.start() < skip_until or overlaps(m.start(), m.end()):
                    continue
                parts = dict(zip(order, m.groups()))
                try:
                    if "mon" in parts:
                        month = _month(parts["mon"])
                    else:
                        month = int(parts["m"])
                    day = int(parts["d"])
                except (KeyError, ValueError, TypeError):
                    continue
                if not (1 <= month <= 12 and 1 <= day <= 31):
                    continue
                taken.append((m.start(), m.end()))
                found.append(("date", (month, day), m.group(0).strip(), line_no, flagged))

        for m in NUMBER_RE.finditer(line):
            if m.start() < skip_until or overlaps(m.start(), m.end()):
                continue
            raw = m.group(0)
            value = raw.replace(",", "")
            if "." in value:
                value = value.rstrip("0").rstrip(".")
            value = value.lstrip("0") or "0"
            found.append(("number", value, raw, line_no, flagged))
    return found


def compare(notes_text, draft_text):
    notes = extract(notes_text)
    draft = extract(draft_text)
    notes_keys = Counter((k, key) for k, key, _, _, _ in notes)
    draft_keys = Counter((k, key) for k, key, _, _, _ in draft)

    not_in_notes, flagged = [], []
    for kind, key, written, line_no, is_flagged in draft:
        if notes_keys[(kind, key)] == 0:
            item = {"kind": kind, "written": written, "line": line_no}
            (flagged if is_flagged else not_in_notes).append(item)

    left_out = []
    seen = set()
    for kind, key, written, line_no, _ in notes:
        if draft_keys[(kind, key)] == 0 and (kind, key) not in seen:
            seen.add((kind, key))
            left_out.append({"kind": kind, "written": written, "line": line_no})

    # Pair a draft number that is not in the notes with a notes number that is
    # missing from the draft, when both are the same kind. That pairing is a likely change.
    pool = list(left_out)
    for item in not_in_notes:
        match = next((p for p in pool if p["kind"] == item["kind"]), None)
        if match:
            pool.remove(match)
            item["maybe_changed_from"] = match["written"]

    return {
        "verdict": "FAIL" if not_in_notes else "PASS",
        "not_in_notes": not_in_notes,
        "flagged": flagged,
        "left_out": left_out,
        "notes_count": len(notes),
        "draft_count": len(draft),
    }


def render(report):
    lines = [report["verdict"] + "  weekly update check"]
    if report["not_in_notes"]:
        lines.append("  CHANGED or ADDED (in the draft, not in the notes):")
        for i in report["not_in_notes"]:
            extra = ""
            if "maybe_changed_from" in i:
                extra = "  (the notes have " + i["maybe_changed_from"] + ", which is missing from the draft)"
            lines.append("    - " + i["written"] + " on draft line " + str(i["line"]) + extra)
    else:
        lines.append("  OK    every number and date in the draft is in the notes")
    if report["flagged"]:
        lines.append("  FLAGGED (marked [not in your notes], so the reader can see it):")
        for i in report["flagged"]:
            lines.append("    - " + i["written"] + " on draft line " + str(i["line"]))
    if report["left_out"]:
        lines.append("  LEFT OUT (in the notes, not in the draft; fine if you left it out on purpose):")
        for i in report["left_out"]:
            lines.append("    - " + i["written"] + " on notes line " + str(i["line"]))
    lines.append("  The check reads numbers and dates only. Read the names and the meaning yourself.")
    return "\n".join(lines)


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check a weekly update draft against the notes.")
    parser.add_argument("--notes", required=True, help="file with the weekly notes")
    parser.add_argument("--draft", required=True, help="file with the drafted update")
    parser.add_argument("--json", action="store_true", help="print a JSON report")
    args = parser.parse_args(argv)
    try:
        notes_text, draft_text = read(args.notes), read(args.draft)
    except (OSError, UnicodeDecodeError) as exc:
        print("ERROR  could not read input: " + str(exc), file=sys.stderr)
        return 2
    if not notes_text.strip():
        print("ERROR  the notes file is empty; there is nothing to check against", file=sys.stderr)
        return 2
    report = compare(notes_text, draft_text)
    print(json.dumps(report, indent=2) if args.json else render(report))
    return 1 if report["not_in_notes"] else 0


if __name__ == "__main__":
    sys.exit(main())
