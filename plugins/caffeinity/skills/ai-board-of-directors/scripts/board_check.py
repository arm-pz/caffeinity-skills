#!/usr/bin/env python3
"""Read-only checks for an AI Board of Directors session.

Usage:
    python3 board_check.py resolution <report.md> [--json]
    python3 board_check.py brief <brief.md-or-.txt> [--json]
    python3 board_check.py <file> [--json]      # picks the mode from the content

resolution: checks a Board Resolution report for the five seats in Round 1 and
Round 2, a by-name challenge from every seat in Round 2, the Chair's sections
(Final Vote Tally, Winning Plan, Three Biggest Failure Modes, Dissenting
Opinions, Assumptions Requiring Grounding, Single Next Action), an independence
label, the simulated-persona label, and flattery or hype wording.

brief: checks a session brief for leading wording that feeds the board a
preferred answer.

FAIL means a charter rule is broken. WARN needs judgement. Exit code 1 if any
FAIL, 2 on a usage or read error, otherwise 0. Never writes or edits files.
Standard library only.
"""
import json
import re
import sys
from pathlib import Path

SEATS = {
    "Risk": r"\brisk\b|\bmunger\b",
    "Math & Offers": r"\bmath\b|\bhormozi\b",
    "Attention": r"\battention\b|\bmr\.?\s?beast\b",
    "Speed": r"\bspeed\b|\bmusk\b",
    "Taste & Simplicity": r"\btaste\b|\bjobs\b",
}

RESOLUTION_SECTIONS = [
    "Final Vote Tally",
    "Winning Plan",
    "Three Biggest Failure Modes",
    "Dissenting Opinions",
    "Assumptions Requiring Grounding",
    "Single Next Action",
]

FLATTERY = [
    r"great idea", r"brilliant", r"thoughtful angle", r"love (this|it|your)",
    r"amazing", r"fantastic", r"excellent (idea|plan|choice)", r"genius",
    r"you'?re (absolutely )?right", r"incredible", r"game[- ]changer",
    r"can'?t go wrong", r"sure thing", r"slam dunk", r"no[- ]brainer",
]

LEADING = [
    r"tell me why i should", r"why should i\b", r"convince me", r"confirm that",
    r"agree that", r"validate (my|this)", r"isn'?t (this|it) (a )?(good|great|smart|obvious)",
    r"prove (that )?(i|this|it)('m| is| am)? ?(right|good)", r"back me up",
    r"don'?t you think", r"you agree", r"obviously", r"clearly the best",
    r"give me reasons to", r"help me justify",
]


def seat_of(heading):
    low = heading.lower()
    for seat, pat in SEATS.items():
        if re.search(pat, low):
            return seat
    return None


def split_sections(text, level):
    """Return [(heading, body)] for headings of exactly the given level."""
    pat = re.compile(r"^" + "#" * level + r"\s+(.+?)\s*$", re.M)
    out = []
    for m in pat.finditer(text):
        nxt = re.search(r"^#{1," + str(level) + r"}\s+", text[m.end():], re.M)
        end = m.end() + nxt.start() if nxt else len(text)
        out.append((m.group(1).strip(), text[m.end():end]))
    return out


def find_section(sections, name):
    for h, b in sections:
        if name.lower() in h.lower():
            return h, b
    return None


def mentions_other_seat(body, own):
    low = body.lower()
    for seat, pat in SEATS.items():
        if seat != own and re.search(pat, low):
            return True
    # swapped-in seats: "challenges <Name>" still counts when a challenge verb names someone
    own_pat = SEATS.get(own, r"(?!)")
    for m in re.finditer(r"challeng\w*\s+(?:the\s+)?([A-Z][\w&]+(?:\s+[A-Z][\w&]+)?)", body):
        if not re.search(own_pat, m.group(1).lower()):
            return True
    return False


def check_resolution(text):
    fails, warns = [], []
    top = split_sections(text, 2)

    if not re.search(r"^#\s+Board Resolution\s*$", text, re.M):
        warns.append("missing '# Board Resolution' title")

    m = re.search(r"\*\*Independence:\*\*\s*(.+)", text)
    if not m:
        fails.append("missing Independence label (parallel subagents or single-thread simulation)")
    elif not re.search(r"parallel|subagent|sub-agent|separate bots|single-thread|single thread|shared context", m.group(1), re.I):
        fails.append("Independence label does not say parallel subagents or single-thread simulation")

    if "simulated" not in text.lower():
        warns.append("seats are not labelled as simulated personas")

    rounds = {}
    for label in ("Round 1", "Round 2"):
        sec = find_section(top, label)
        if not sec:
            fails.append("missing '## " + label + "' section")
            continue
        found = {}
        for h, b in split_sections(sec[1], 3):
            s = seat_of(h)
            if s and s not in found:
                found[s] = b
        rounds[label] = found
        for seat in SEATS:
            if seat not in found:
                fails.append(label + ": " + seat + " seat is missing")
            elif len(re.findall(r"[^.!?]+[.!?]", found[seat])) > 7:
                warns.append(label + ": " + seat + " turn looks longer than 3 to 5 sentences")

    for seat, body in rounds.get("Round 2", {}).items():
        if not mentions_other_seat(body, seat):
            fails.append("Round 2: " + seat + " does not challenge another seat by name")

    chair = find_section(top, "Chair's Board Resolution")
    chair_body = chair[1] if chair else ""
    if not chair:
        fails.append("missing '## Chair's Board Resolution' section")
    subs = split_sections(chair_body, 3)
    bodies = {}
    for name in RESOLUTION_SECTIONS:
        sec = find_section(subs, name)
        if not sec:
            fails.append("Chair's Board Resolution: missing '" + name + "'")
        elif not sec[1].strip():
            fails.append("Chair's Board Resolution: '" + name + "' is empty")
        else:
            bodies[name] = sec[1]

    tally = bodies.get("Final Vote Tally", "")
    if tally:
        voted = {seat_of(line) for line in tally.splitlines() if line.strip()} - {None}
        if len(voted) < 5 and not re.search(r"\b\d\s*[-:]\s*\d", tally):
            warns.append("Final Vote Tally does not show all five seats or a numeric split")

    fm = bodies.get("Three Biggest Failure Modes", "")
    if fm:
        items = re.findall(r"^\s*(?:\d+[.)]|[-*])\s+\S", fm, re.M)
        if len(items) != 3:
            fails.append("Three Biggest Failure Modes lists %d items, expected exactly 3" % len(items))

    nxt = bodies.get("Single Next Action", "")
    if nxt:
        items = re.findall(r"^\s*(?:\d+[.)]|[-*])\s+\S", nxt, re.M)
        if len(items) > 1:
            fails.append("Single Next Action lists %d actions, expected one" % len(items))

    dis = bodies.get("Dissenting Opinions", "")
    if dis and tally and re.search(r"\bnone\b", dis, re.I):
        counts = [int(x) for x in re.findall(r"\b(\d)\b", tally)]
        if counts and max(counts) < 5 and sum(counts) >= 5:
            warns.append("Dissenting Opinions says none, but the tally is not unanimous")

    for pat in FLATTERY:
        for hit in re.finditer(pat, text, re.I):
            warns.append("flattery or hype wording: '" + hit.group(0) + "'")
    return fails, warns


def check_brief(text):
    fails, warns = [], []
    for pat in LEADING:
        for hit in re.finditer(pat, text, re.I):
            fails.append("leading wording feeds the board a preferred answer: '" + hit.group(0) + "'")
    for pat in FLATTERY:
        for hit in re.finditer(pat, text, re.I):
            warns.append("hype wording in the brief: '" + hit.group(0) + "'")
    if not re.search(r"\boption [a-c1-3]\b|\bvs\.?\b|\bversus\b|\bor\b", text, re.I):
        warns.append("brief names no concrete options; fine for a premortem or innovation lab")
    if not re.search(r"\d", text):
        warns.append("brief contains no numbers; ask for real figures if the decision depends on them")
    return fails, warns


def main(argv):
    args = [a for a in argv if a != "--json"]
    as_json = "--json" in argv
    if not args or len(args) > 2 or (len(args) == 2 and args[0] not in ("resolution", "brief")):
        print("usage: board_check.py [resolution|brief] <file> [--json]")
        return 2
    mode, path = (args[0], args[1]) if len(args) == 2 else (None, args[0])
    try:
        text = Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print("ERROR cannot read %s: %s" % (path, exc))
        return 2
    if mode is None:
        mode = "resolution" if re.search(r"^##\s+Round 1|Chair's Board Resolution", text, re.M) else "brief"
    fails, warns = check_resolution(text) if mode == "resolution" else check_brief(text)
    if as_json:
        print(json.dumps({"mode": mode, "fail": fails, "warn": warns}, indent=2))
    else:
        for f in fails:
            print("FAIL  " + f)
        for w in warns:
            print("WARN  " + w)
        print("%s: %d fail, %d warn" % (mode, len(fails), len(warns)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
