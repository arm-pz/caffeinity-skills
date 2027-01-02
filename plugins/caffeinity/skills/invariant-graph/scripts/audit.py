"""Report declared static Python dependency boundaries at a Git commit."""
import argparse
import ast
import fnmatch
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import tokenize


def git(repo, *args):
    return subprocess.run(
        ["git", "-C", repo, *args], check=True, capture_output=True, timeout=30
    ).stdout


def observation_path(history, sha, checker, signature):
    return history / sha / checker / (signature + ".json")


def persist(path, row):
    """Publish a complete observation without ever replacing an existing one."""
    payload = (json.dumps(row, sort_keys=True, indent=2) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    pending = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
            pending = Path(temp.name)
            temp.write(payload)
            temp.flush()
            os.fsync(temp.fileno())
        try:
            os.link(pending, path)
        except FileExistsError:
            if path.read_bytes() != payload:
                raise ValueError(f"conflicting immutable observation: {path}") from None
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)


def attribute(repo, history, row):
    sha, checker, signature = (row[k] for k in ("commit", "checker", "signature"))
    candidate = sha
    earliest = sha
    introduced = None
    for ancestor in git(repo, "rev-list", "--first-parent", sha).decode().splitlines()[1:]:
        try:
            path = observation_path(history, ancestor, checker, signature)
            prior = json.loads(path.read_text(encoding="utf-8"))
            if (prior["commit"], prior["checker"], prior["signature"], prior["id"]) != (
                ancestor, checker, signature, row["id"]
            ):
                break
            last = prior["verdict"]
        except (OSError, UnicodeError, ValueError, TypeError, KeyError):
            break
        if last == "PASS":
            introduced = candidate
            break
        if last != "FAIL":
            break
        candidate = earliest = ancestor
    return introduced, earliest


def audit(repo, ref, manifest, history):
    sha = git(repo, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode().strip()
    parent = git(repo, "rev-list", "--parents", "-n", "1", sha).decode().split()[1:2]
    tree = {}
    for record in git(repo, "ls-tree", "-rz", sha).split(b"\0"):
        if record:
            meta, path = record.split(b"\t", 1)
            mode, _, oid = meta.decode().split()
            tree[os.fsdecode(path)] = (mode, oid)
    rules = json.loads(Path(manifest).read_text(encoding="utf-8"))["invariants"]
    ids = set()
    rows = []
    version = hashlib.sha256(Path(__file__).read_bytes() + b"\0" + sys.version.encode()).hexdigest()
    for rule in rules:
        rid = rule["id"]
        if not isinstance(rid, str) or not rid or rid in ids:
            raise ValueError("invariant IDs must be unique nonempty strings")
        if not rule["owner"] or rule["severity"] not in {"low", "medium", "high", "critical"} or not rule["rule"]:
            raise ValueError(f"{rid}: missing owner, rule, or valid severity")
        ids.add(rid)
        signature = hashlib.sha256(
            json.dumps(rule, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
        patterns = rule.get("paths")
        if not isinstance(patterns, list) or not patterns or not all(
            isinstance(p, str) and p.strip() and not p.startswith("/")
            and ".." not in p.split("/") for p in patterns
        ):
            raise ValueError(f"{rid}: expected a nonempty list of repository-relative selectors")
        matched = {g: {p for p in tree if fnmatch.fnmatchcase(p, g)} for g in patterns}
        paths = sorted(set().union(*matched.values()))
        issues = []
        gaps = [f"unmatched required selector: {g}" for g, selected in matched.items() if not selected]
        check = rule.get("check") or {}
        if check.get("type") != "python-deny-import":
            gaps.append("unsupported or prose-only rule")
        else:
            denied = check["modules"]
            if not isinstance(denied, list) or not denied or not all(isinstance(x, str) and x for x in denied):
                raise ValueError(f"{rid}: expected nonempty modules list")
            for p in paths:
                mode, oid = tree[p]
                if mode not in {"100644", "100755"} or not p.endswith(".py"):
                    gaps.append(f"{p}: not a regular Python file")
                    continue
                try:
                    raw = git(repo, "cat-file", "blob", oid)
                    encoding = tokenize.detect_encoding(io.BytesIO(raw).readline)[0]
                    parsed = ast.parse(raw.decode(encoding), filename=p)
                except (OSError, subprocess.SubprocessError, SyntaxError, UnicodeError, LookupError) as exc:
                    gaps.append(f"{p}: {type(exc).__name__}")
                    continue
                for node in ast.walk(parsed):
                    if isinstance(node, ast.Import):
                        names = [a.name for a in node.names]
                    elif isinstance(node, ast.ImportFrom):
                        prefix = node.module or ""
                        names = ([prefix] if prefix else []) + [
                            f"{prefix}.{a.name}" if prefix else a.name for a in node.names
                        ]
                    else:
                        continue
                    for name in sorted(set(names)):
                        if any(name == x or name.startswith(x + ".") for x in denied):
                            issues.append({"file": p, "line": node.lineno, "module": name})
        result = "FAIL" if issues else "UNKNOWN" if gaps else "PASS"
        row = dict(id=rid, rule=rule["rule"], owner=rule["owner"], severity=rule["severity"],
                   verdict=result, signature=signature, evidence=issues, gaps=gaps,
                   commit=sha, checker=version)
        rows.append(row)
    for row in rows:
        # A retry may repair missing coverage, even after a proven partial FAIL.
        # Do not reserve an immutable history slot for an incomplete observation.
        if not row["gaps"] and row["verdict"] in {"PASS", "FAIL"}:
            persist(observation_path(history, sha, version, row["signature"]), row)
    results = []
    for row in rows:
        blame, observed = attribute(repo, history, row) if row["verdict"] == "FAIL" else (None, None)
        results.append(dict(row, offending_commit=blame, earliest_observed_fail=observed))
    return dict(schema=2, commit=sha, first_parent=parent[0] if parent else None, checker=version, results=results)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", required=True)
    p.add_argument("--ref", required=True)
    p.add_argument("--manifest", required=True)
    p.add_argument("--history", type=Path, required=True)
    a = p.parse_args()
    card = audit(a.repo, a.ref, a.manifest, a.history)
    print(json.dumps(card, indent=2))


if __name__ == "__main__":
    main()
