#!/usr/bin/env python3
"""Check that a prompt has the five lines and a number in Shape.

Looks for lines that start with Job:, Material:, Reader:, Shape: and Don'ts:.
Exit 0 = all five present and Shape has a number (or a [fill in]).
Exit 1 = a line is missing, empty, or Shape has no number.
Exit 2 = the file could not be read.
Standard library only.
"""
import argparse
import json
import re
import sys

LABELS = ["Job", "Material", "Reader", "Shape", "Don'ts"]
LABEL_RE = re.compile(
    r"^\s*(?:[-*]\s*)?(?:\*\*)?\s*(?:\d+[.)]\s*)?"
    r"(job|material|reader|shape|don['\u2019]?ts|donts)"
    r"\s*(?:\*\*)?\s*:\s*(?:\*\*)?\s*(.*)$",
    re.IGNORECASE,
)
NUMBER_WORDS = (
    "one two three four five six seven eight nine ten eleven twelve fifteen "
    "twenty thirty forty fifty sixty hundred thousand"
).split()
NUMBER_RE = re.compile(r"\d|\b(?:" + "|".join(NUMBER_WORDS) + r")\b", re.IGNORECASE)
FILL_RE = re.compile(r"\[fill in[^\]]*\]", re.IGNORECASE)


def canon(label):
    low = label.lower()
    if low.startswith("don"):
        return "Don'ts"
    return low.capitalize()


def parse(text):
    found = {}
    for raw in text.splitlines():
        m = LABEL_RE.match(raw)
        if not m:
            continue
        key = canon(m.group(1))
        value = m.group(2).strip().strip("*").strip()
        found.setdefault(key, []).append(value)
    return found


def check(text):
    found = parse(text)
    problems = []
    notes = []
    lines = {}
    for label in LABELS:
        values = found.get(label, [])
        if not values:
            problems.append("missing line: " + label)
            lines[label] = None
            continue
        if len(values) > 1:
            notes.append(label + " appears " + str(len(values)) + " times; using the first")
        value = values[0]
        lines[label] = value
        if not value:
            problems.append("empty line: " + label)
        elif FILL_RE.search(value):
            notes.append(label + " still says [fill in]")
    shape = lines.get("Shape")
    if shape:
        if not NUMBER_RE.search(shape) and not FILL_RE.search(shape):
            problems.append("Shape has no number (for example: 3 bullet points, under 100 words)")
    return {"ok": not problems, "lines": lines, "problems": problems, "notes": notes}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check a prompt for the five lines and a number in Shape.")
    ap.add_argument("file", nargs="?", help="prompt file; reads stdin if omitted or '-'")
    ap.add_argument("--json", action="store_true", help="print a JSON report")
    args = ap.parse_args(argv)
    try:
        if args.file and args.file != "-":
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read()
        else:
            text = sys.stdin.read()
    except (OSError, UnicodeDecodeError) as exc:
        print("ERROR  could not read input: " + str(exc), file=sys.stderr)
        return 2
    result = check(text)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print("PASS" if result["ok"] else "FAIL")
        for label in LABELS:
            value = result["lines"][label]
            print(("  OK    " if value else "  MISS  ") + label + (": " + value if value else ""))
        for p in result["problems"]:
            print("  - " + p)
        for n in result["notes"]:
            print("  note: " + n)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
