"""Reconstruct a handoff from normalized, already reviewed evidence. Offline only."""
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

KINDS = {"fact", "decision", "instruction", "receipt", "proposal"}
AUTHORITIES = {"owner", "verified", "report", "external"}
REQUIRED = ("id", "project", "key", "kind", "value", "at", "source", "authority", "reason")


def stamp(value):
    if not isinstance(value, str):
        raise ValueError("timestamp must be an ISO 8601 string")
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError("timestamp needs timezone")
    return dt


def eligible(r):
    return (r["kind"] in {"decision", "instruction"} and r["authority"] == "owner") or (
        r["kind"] in {"fact", "receipt"} and r["authority"] == "verified"
    )


def group(r):
    # A fact and a receipt both say what was observed, so they can contradict or correct each other.
    kind = "observed" if r["kind"] in {"fact", "receipt"} else r["kind"]
    return r["project"], kind, r["key"]


def reconstruct(records, project, as_of):
    if not isinstance(records, list) or not records:
        raise ValueError("ledger must be a nonempty array")
    by_id = {}
    times = {}
    expiry = {}
    for r in records:
        if not isinstance(r, dict) or any(not isinstance(r.get(k), str) or not r[k].strip() for k in REQUIRED):
            raise ValueError("record lacks required nonempty text field")
        rid = r["id"]
        if rid in by_id or r["kind"] not in KINDS or r["authority"] not in AUTHORITIES:
            raise ValueError("duplicate id or invalid kind/authority: " + rid)
        times[rid] = stamp(r["at"])
        if r["kind"] == "instruction" and not r.get("expires_at"):
            raise ValueError("instruction requires expiry: " + rid)
        if "expires_at" in r:
            expiry[rid] = stamp(r["expires_at"])
            if expiry[rid] <= times[rid]:
                raise ValueError("expiry must follow event: " + rid)
        supersedes = r.get("supersedes", [])
        if not isinstance(supersedes, list) or any(not isinstance(x, str) for x in supersedes):
            raise ValueError("supersedes must contain record ids")
        by_id[rid] = r
    chosen = [r for r in records if r["project"] == project]
    if not chosen:
        raise ValueError("unknown project")
    superseded = set()
    for r in records:
        for old_id in r.get("supersedes", []):
            old = by_id.get(old_id)
            if (not old or not eligible(r) or not eligible(old) or group(r) != group(old)
                    or times[old_id] >= times[r["id"]]):
                raise ValueError("invalid explicit supersession: " + r["id"])
            if times[r["id"]] <= as_of:
                superseded.add(old_id)
    result = dict(project=project, as_of=as_of.isoformat(), current=[], conflicts=[],
                  expired=[], superseded=[], unconfirmed=[], future=[],
                  action_authorized=False,
                  notice="Historical evidence only; reconcile current status and authority before any action.")
    groups = {}
    for r in sorted(chosen, key=lambda r: (times[r["id"]], r["id"])):
        rid = r["id"]
        if times[rid] > as_of:
            result["future"].append(r)
        elif rid in superseded:
            result["superseded"].append(r)
        elif rid in expiry and expiry[rid] <= as_of:
            result["expired"].append(r)
        elif not eligible(r):
            result["unconfirmed"].append(r)
        else:
            groups.setdefault(group(r), []).append(r)
    for (_, kind, key), entries in sorted(groups.items()):
        if len({r["value"] for r in entries}) > 1:
            result["conflicts"].append(dict(kind=kind, key=key, records=entries))
        else:
            result["current"].extend(entries)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ledger", type=Path)
    p.add_argument("--project", required=True)
    p.add_argument("--as-of", required=True)
    args = p.parse_args()
    try:
        output = reconstruct(json.loads(args.ledger.read_text(encoding="utf-8")), args.project, stamp(args.as_of))
    except (ValueError, OSError, TypeError, KeyError) as exc:
        print(json.dumps({"error": str(exc), "action_authorized": False}))
        return 2
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # a legacy Windows code page cannot print every value
    print(json.dumps(output, indent=2, ensure_ascii=False))
    return 10 if output["conflicts"] else 0


if __name__ == "__main__":
    sys.exit(main())
