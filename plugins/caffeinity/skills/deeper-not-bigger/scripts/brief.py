#!/usr/bin/env python3
"""Lock a task brief before the work, close it against an outside check after.

  brief.py lock  brief.md [--relock "reason"]
  brief.py close brief.md --evidence FILE --observed TEXT --verdict pass|fail|unproven

Exit 0 when accepted, 1 when rejected. Standard library only.
It checks form and order. It cannot tell whether a judge is a good one.
"""
import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

FIELDS = ["Ask", "Outcome", "Access", "Deliverables asked", "Deliverables now", "Unasked",
          "Raw material", "Methods", "Borrowed", "Judge", "Check", "Pass if", "Fail if"]
NO_JUDGE = re.compile(r"^none available\b", re.I)
# The judge is a person or model in the conversation, not a thing named after one ("AI Act text").
SELF = re.compile(
    r"^(me|myself|i|you|claude|chatgpt|gpt\S*|gemini|(the |an? |another |second )*"
    r"(user|model|assistant|agent|sub-?agent|llm|ai)( (review(er)?|judge))?)"
    r"(?=\s*($|[,.;:(]|(and|or|with|will|using|checks?|reads?|reviews?|rates?|says?|decides?|"
    r"judges?|confirms?|approves?|likes?|agrees?)\b))"
    r"|\bself[- ](review|check|assess\w*)\b", re.I)
# Something a stranger could observe: a number, a comparison, or a definite state.
OBSERVABLE = re.compile(
    r"\d|\b(zero|no|none|every|all|each|equals?|match(es)?|exits?|returns?|passes|fewer|"
    r"less than|more than|at least|at most|below|above)\b", re.I)
PLACEHOLDER = re.compile(r"^(<.*>|tbd|todo|n/?a|\?+|\.{3}|-)$", re.I)


def parse(text):
    out = {}
    for line in text.splitlines():
        for f in FIELDS:
            if line.lower().startswith(f.lower() + ":"):
                out[f] = line[len(f) + 1:].strip()
    return out


def items(value):
    return [re.sub(r"\s+", " ", v).strip().lower() for v in value.split(";") if v.strip()]


def lint(b):
    errs = [f"{f}: missing or placeholder" for f in FIELDS
            if not b.get(f) or PLACEHOLDER.match(b[f])]
    if errs:
        return errs
    added = [d for d in items(b["Deliverables now"]) if d not in items(b["Deliverables asked"])]
    if added:
        errs.append("Deliverables now: bigger, not deeper. Not in the ask: " + "; ".join(added))
    moves = [m for m in b["Borrowed"].split(";") if m.strip()]
    if not 2 <= len(moves) <= 3:
        errs.append(f"Borrowed: name 2 or 3 fields, found {len(moves)}")
    if any(not re.search(r"\S\s*->\s*\S", m) for m in moves):
        errs.append("Borrowed: write each as 'field -> what they do'")
    if re.search(r"\b(act as|pretend|you are an?|in the voice of)\b", b["Borrowed"], re.I):
        errs.append("Borrowed: that is a persona. Name the practice")
    if not NO_JUDGE.match(b["Judge"]):
        if SELF.search(b["Judge"]):
            errs.append("Judge: must be outside you, the user and other models, or 'none available'")
        if not OBSERVABLE.search(b["Pass if"]):
            errs.append("Pass if: nothing observable. Use a number, a match or a definite state")
    if b["Pass if"].lower() == b["Fail if"].lower():
        errs.append("Fail if: same as Pass if, so the check cannot fail")
    return errs


def digest(b):
    return hashlib.sha256(json.dumps(b, sort_keys=True).encode()).hexdigest()


def reject(errs):
    for e in errs:
        print("REJECT", e)
    return 1


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    lk = sub.add_parser("lock")
    lk.add_argument("brief", type=Path)
    lk.add_argument("--relock", metavar="REASON")
    cl = sub.add_parser("close")
    cl.add_argument("brief", type=Path)
    cl.add_argument("--evidence", type=Path)
    cl.add_argument("--observed", default="")
    cl.add_argument("--verdict", choices=["pass", "fail", "unproven"], required=True)
    a = p.parse_args(argv)

    if not a.brief.is_file():
        return reject([f"{a.brief}: no such file"])
    b = parse(a.brief.read_text(encoding="utf-8-sig"))
    lock = a.brief.with_suffix(".lock.json")
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    state = json.loads(lock.read_text(encoding="utf-8")) if lock.is_file() else None

    if a.cmd == "lock":
        errs = lint(b)
        if state and state["sha256"] != digest(b) and not (a.relock or "").strip():
            errs.append("already locked with different content. Use --relock with a reason")
        if errs:
            return reject(errs)
        history = state["history"] if state else []
        if state and state["sha256"] != digest(b):
            history.append({"at": now, "reason": a.relock, "was": state["brief"]})
        elif state:
            print("LOCKED already, unchanged")
            return 0
        lock.write_text(json.dumps({"locked_at": now, "sha256": digest(b), "brief": b,
                                    "history": history}, indent=2), encoding="utf-8")
        print(f"LOCKED {lock.name}  judge: {b['Judge']}")
        return 0

    if not state:
        return reject(["not locked. The check has to be fixed before the work"])
    errs = []
    if state["sha256"] != digest(b):
        errs.append("brief changed after locking. Restore it, or relock with a reason")
    if a.verdict != "unproven":
        if NO_JUDGE.match(state["brief"]["Judge"]):
            errs.append("no outside judge, so the verdict can only be unproven")
        if not a.evidence or not a.evidence.is_file() or not a.evidence.stat().st_size:
            errs.append("evidence file missing or empty")
        if not a.observed.strip():
            errs.append("--observed is empty")
    if errs:
        return reject(errs)
    state["closed"] = {"at": now, "verdict": a.verdict, "observed": a.observed,
                       "evidence": str(a.evidence) if a.evidence else None}
    lock.write_text(json.dumps(state, indent=2), encoding="utf-8")
    print(f"{a.verdict.upper()}  pass if: {state['brief']['Pass if']}  |  observed: {a.observed or 'nothing run'}")
    if state["history"]:
        print(f"NOTE brief was relocked {len(state['history'])} time(s). Tell the user why")
    return 0


if __name__ == "__main__":
    sys.exit(main())
