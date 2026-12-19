#!/usr/bin/env python3
"""Check pairwise overlap between planned trial reel variants.

Input JSON: {"variants": {"A": [[0,5],[10,20]], "B": [[0,5],[22,30]]}}
Segments are [start, end] seconds in the source video.
Exit 1 if any pair exceeds the budget.
"""
import json, sys

def seconds(segs):
    out=set()
    for a,b in segs:
        out.update(range(int(a), int(b)))
    return out

def main(path, max_pct=30.0, max_shared=9):
    data=json.load(open(path))
    variants={k: seconds(v) for k,v in data["variants"].items()}
    names=list(variants); failed=False
    for i in range(len(names)):
        for j in range(i+1, len(names)):
            a,b=variants[names[i]], variants[names[j]]
            shared=len(a & b)
            pct=100*shared/max(1,min(len(a),len(b)))
            ok = pct <= max_pct and shared <= max_shared
            print(f"{names[i]} vs {names[j]}: shared={shared}s overlap={pct:.1f}% {'PASS' if ok else 'FAIL'}")
            failed = failed or not ok
    return 1 if failed else 0

if __name__=="__main__":
    sys.exit(main(sys.argv[1]))
