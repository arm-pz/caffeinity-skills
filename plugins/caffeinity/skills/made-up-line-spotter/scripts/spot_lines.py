#!/usr/bin/env python3
"""Rough claim splitter and word-overlap matcher for made-up-line-spotter.

Splits an AI answer into rough claims and, for each claim, lists the note
lines that share the most words. Everything it prints is a HINT, NOT A
VERDICT: shared words do not prove a note supports a claim, and no shared
words do not prove the notes leave it out. A person or agent decides each
mark by reading.

Standard library only. Python 3.8+.

Exit codes: 0 ran fine, 2 a file could not be read or was empty.
"""
import argparse
import json
import re
import sys

STOPWORDS = set("""
a an the and or but if then so of to in on at by for from with without into onto
about as is are was were be been being am do does did done have has had having
it its this that these those there here i you he she we they me him her us them
my your his our their mine yours ours theirs not no yes can could will would
shall should may might must also just very really too than more most much many
some any all each every both either neither up down out over under again once
only own same such which who whom whose what when where why how s t don didn
isn aren wasn weren won wouldn ll re ve d m o y
""".split())

BULLET_RE = re.compile(r"^\s*(?:[-*+\u2022]|\d+[.)])\s+")
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])[\"\u201d')\]]?\s+(?=[\"\u201c'(\[A-Z0-9])")
WORD_RE = re.compile(r"[a-z0-9]+(?:[.,:/-][a-z0-9]+)*")
NUMBER_RE = re.compile(r"\d+(?:[.,]\d+)*")

NUMBER_WORDS = {
    "zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
    "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10",
    "eleven": "11", "twelve": "12", "twenty": "20", "thirty": "30",
    "hundred": "100",
}

HINT_LABEL = "HINT, NOT A VERDICT"


def _clean(line):
    return BULLET_RE.sub("", line).strip()


def split_claims(text):
    """Split an answer into rough claims: bullets and lines first, then sentences."""
    claims = []
    for raw in text.splitlines():
        line = _clean(raw)
        if not line:
            continue
        if line.endswith(":") and len(line.split()) <= 8:
            continue  # a short lead-in such as "Here's your update:"
        for part in SENTENCE_SPLIT_RE.split(line):
            part = part.strip()
            if part:
                claims.append(part)
    return claims


def split_notes(text):
    """Split notes into lines; long lines are split into sentences too."""
    notes = []
    for raw in text.splitlines():
        line = _clean(raw)
        if not line:
            continue
        for part in SENTENCE_SPLIT_RE.split(line):
            part = part.strip()
            if part:
                notes.append(part)
    return notes


def _stem(word):
    for suffix in ("ing", "ed", "es", "s"):
        if len(word) > len(suffix) + 2 and word.endswith(suffix):
            return word[: -len(suffix)]
    return word


def content_words(text):
    words = set()
    for w in WORD_RE.findall(text.lower()):
        if w in STOPWORDS:
            continue
        words.add(_stem(w))
    return words


def numbers(text):
    found = set(n.replace(",", "") for n in NUMBER_RE.findall(text))
    for w in re.findall(r"[a-z]+", text.lower()):
        if w in NUMBER_WORDS:
            found.add(NUMBER_WORDS[w])
    return found


def match_claim(claim, notes, top=3, min_score=0.2):
    """Return candidate note lines for one claim, best first."""
    cw = content_words(claim)
    scored = []
    for idx, note in enumerate(notes):
        nw = content_words(note)
        shared = cw & nw
        if not shared or not cw:
            continue
        score = len(shared) / len(cw)
        scored.append((score, len(shared), idx, sorted(shared)))
    scored.sort(key=lambda t: (-t[0], -t[1], t[2]))
    candidates = []
    for score, _, idx, shared in scored[:top]:
        if score < min_score:
            continue
        candidates.append({
            "note_line": idx + 1,
            "note": notes[idx],
            "shared_words": shared,
            "word_overlap": round(score, 2),
        })
    claim_numbers = numbers(claim)
    hints = []
    if not candidates:
        hints.append("no note line shares words with this claim; look through the notes yourself before marking it")
    elif claim_numbers:
        cand_numbers = set()
        for c in candidates:
            cand_numbers |= numbers(c["note"])
        missing = sorted(claim_numbers - cand_numbers)
        if missing:
            hints.append("number(s) " + ", ".join(missing) + " in the claim are not in the candidate note lines; check for a different number")
    return {"claim": claim, "candidates": candidates, "hints": hints}


def analyse(answer_text, notes_text, top=3):
    notes = split_notes(notes_text)
    claims = split_claims(answer_text)
    results = []
    for i, claim in enumerate(claims, 1):
        item = match_claim(claim, notes, top=top)
        item = {"claim_number": i, **item}
        results.append(item)
    return {"label": HINT_LABEL, "note_lines": len(notes), "claims": results}


def format_text(report):
    out = [HINT_LABEL + ": word overlap only. Read the notes and decide each mark yourself.", ""]
    if not report["claims"]:
        out.append("No claims found in the answer.")
        return "\n".join(out)
    for item in report["claims"]:
        out.append(f"Claim {item['claim_number']}: {item['claim']}")
        if item["candidates"]:
            out.append("  candidate note lines:")
            for c in item["candidates"]:
                out.append(f"  - note {c['note_line']} (overlap {c['word_overlap']:.2f}): {c['note']}")
        else:
            out.append("  candidate note lines: none found")
        for h in item["hints"]:
            out.append("  hint: " + h)
        out.append("")
    out.append(f"{len(report['claims'])} rough claims, {report['note_lines']} note lines. No marks given: this is a hint, not a verdict.")
    return "\n".join(out)


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Suggest candidate note lines for each claim in an AI answer. Hints only, not verdicts.")
    parser.add_argument("--answer", required=True, help="text file with the AI answer")
    parser.add_argument("--notes", required=True, help="text file with the user's notes or sources")
    parser.add_argument("--top", type=int, default=3, help="candidate note lines per claim (default 3)")
    parser.add_argument("--json", action="store_true", help="print JSON instead of text")
    args = parser.parse_args(argv)
    try:
        answer = _read(args.answer)
        notes = _read(args.notes)
    except (OSError, UnicodeDecodeError) as e:
        print(f"Could not read input: {e}", file=sys.stderr)
        return 2
    if not answer.strip() or not notes.strip():
        print("The answer file and the notes file must both have text.", file=sys.stderr)
        return 2
    if args.top < 1:
        print("--top must be 1 or more.", file=sys.stderr)
        return 2
    report = analyse(answer, notes, top=args.top)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(format_text(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
