#!/usr/bin/env python3
"""Mechanical checks for post hooks.

Usage:
  python3 scripts/hook_check.py check "hook text" ["another hook" ...]
  python3 scripts/hook_check.py check hooks.txt        # one hook per line
  python3 scripts/hook_check.py check - < hooks.txt     # from stdin
  python3 scripts/hook_check.py check hooks.txt --json

For each hook it reports:
  words          word count
  chars          character count
  grade          rough Flesch-Kincaid grade from estimated syllables
  long_words     words of 3+ syllables (candidates to swap for shorter ones)
  round_numbers  round figures (multiples of 10, or hedged with about/around/over)
  sharp_numbers  other figures, which read as counted
  flags          breath, grade, long-word and round-number warnings

It cannot judge whether a hook mirrors the reader, leaves a half-guess or holds
one surprise. Those three checks are printed as questions for the writer.
Standard library only, Python 3.9+.
"""
import json
import re
import sys

BREATH_WORDS = 25      # longer than this rarely fits in one breath
LONG_HOOK_WORDS = 35   # clearly too long for a hook
GRADE_TARGET = 6.0
LONG_WORD_SYLLABLES = 3

WORD_RE = re.compile(r"[A-Za-z][A-Za-z'\u2019\-]*|\d[\d,.]*%?")
NUM_RE = re.compile(r"(?<![\w.:])(\d[\d,]*(?:\.\d+)?)(?![\d:]|[.,]\d)(?:(-|\s*)(%|minutes?|mins?|hours?|hrs?|days?|weeks?|years?|k|m|x)(?![A-Za-z]))?", re.I)
HEDGE_RE = re.compile(r"\b(about|around|roughly|nearly|almost|over|more than|approximately|~)\s*$", re.I)

JUDGE = [
    "Mirror: does it show who the reader is or a moment from their life?",
    "Half-guess: can a reader guess the direction but not the answer?",
    "Surprise: is there exactly one detail the reader would not predict?",
]




def _syll_part(w):
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|[^laeiouy]e)$", "", w)  # silent e
    w = re.sub(r"^y", "", w)
    n = len(re.findall(r"[aeiouy]+", w))
    if re.search(r"[^aeiouy]ed$", w) and not re.search(r"[td]ed$", w):
        n -= 1  # "opened", "planned": -ed is silent
    return max(1, n)


def syllables(word):
    parts = [re.sub(r"[^a-z]", "", p.lower()) for p in re.split(r"['\u2019]", word)]
    parts = [p for p in parts if p]
    if len(parts) > 1 and parts[-1] in ("s", "t", "d", "ll", "ve", "re", "m"):
        parts = parts[:-1]  # contractions: here's, don't, you've, I'll
    if not parts:
        return 0
    return sum(_syll_part(p) for p in parts)


def numbers(text):
    rnd, sharp = [], []
    for m in NUM_RE.finditer(text):
        raw = m.group(1).replace(",", "")
        token = m.group(0).strip()
        try:
            val = float(raw)
        except ValueError:
            continue
        before = text[:m.start()]
        hedged = bool(HEDGE_RE.search(before))
        is_round = "." not in raw and val >= 10 and val % 10 == 0
        if is_round or hedged:
            rnd.append(token + (" (hedged)" if hedged and not is_round else ""))
        else:
            sharp.append(token)
    return rnd, sharp


def analyse(text):
    text = text.strip()
    words = [w for w in WORD_RE.findall(text)]
    alpha = [w for w in words if re.match(r"[A-Za-z]", w)]
    sentences = max(1, len([s for s in re.split(r"[.!?]+(?:\s|$)", text) if s.strip()]))
    syl = sum(syllables(w) for w in alpha)
    n = max(1, len(alpha))
    grade = 0.39 * (n / sentences) + 11.8 * (syl / n) - 15.59 if alpha else 0.0
    grade = round(max(0.0, grade), 1)
    long_words = sorted({w for w in alpha if syllables(w) >= LONG_WORD_SYLLABLES}, key=str.lower)
    rnd, sharp = numbers(text)
    flags = []
    if len(words) > LONG_HOOK_WORDS:
        flags.append(f"too long: {len(words)} words")
    elif len(words) > BREATH_WORDS:
        flags.append(f"may not fit one breath: {len(words)} words")
    if grade > GRADE_TARGET:
        flags.append(f"grade {grade} above {GRADE_TARGET:g} (estimate)")
    if long_words:
        flags.append("long words: " + ", ".join(long_words))
    if rnd:
        flags.append("round numbers: " + ", ".join(rnd) + " (use the real exact figure if you have one)")
    return {
        "hook": text,
        "words": len(words),
        "chars": len(text),
        "grade": grade,
        "long_words": long_words,
        "round_numbers": rnd,
        "sharp_numbers": sharp,
        "flags": flags,
        "judge": JUDGE,
    }


def load(args):
    hooks = []
    if args == ["-"]:
        return [l.strip() for l in sys.stdin.read().splitlines() if l.strip()]
    for a in args:
        try:
            with open(a, encoding="utf-8") as f:
                hooks += [l.strip() for l in f.read().splitlines() if l.strip()]
            continue
        except (OSError, ValueError):
            pass
        hooks.append(a)
    return hooks


def main(argv):
    if len(argv) < 3 or argv[1] != "check" or argv[2] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if "-h" in argv or "--help" in argv else 2
    as_json = "--json" in argv
    args = [a for a in argv[2:] if a != "--json"]
    hooks = load(args)
    if not hooks:
        print("no hooks given")
        return 2
    results = [analyse(h) for h in hooks]
    if as_json:
        print(json.dumps(results, indent=2))
        return 0
    for i, r in enumerate(results, 1):
        print(f"#{i} {r['hook']}")
        print(f"   words {r['words']} | chars {r['chars']} | grade {r['grade']} (estimate)")
        if r["sharp_numbers"]:
            print("   sharp numbers: " + ", ".join(r["sharp_numbers"]))
        for f in r["flags"]:
            print("   FLAG " + f)
        if not r["flags"]:
            print("   no mechanical flags")
    print()
    print("Judge by hand:")
    for q in JUDGE:
        print("  - " + q)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
