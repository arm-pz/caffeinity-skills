#!/usr/bin/env python3
"""Check what an unattended Workflow 1 run made, zip it, and write the report a person reads.

Usage:
  report.py RUN_DIR [--execution-file F] [--run-url URL] [--validator PATH]

RUN_DIR is pilot-run/: request.json, out/result.json and out/skill/<name>/.
Writes RUN_DIR/report.md, RUN_DIR/report.json and RUN_DIR/<name>.zip.

Everything here is deterministic. The run's own claims (result.json) are shown as
the agent's claims, apart from the checks this script ran itself.
"""
import json
import os
import py_compile
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_VALIDATOR = HERE.parent / "plugins/caffeinity/skills/tune-skill/scripts/check_skill.py"
MAX_BYTES = 5 * 1024 * 1024
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SECRET_RE = re.compile(
    r"(sk-ant-[A-Za-z0-9_-]{10,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|"
    r"AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[baprs]-[A-Za-z0-9-]{10,})")
TEXT_SUFFIXES = {".md", ".py", ".js", ".mjs", ".ts", ".tsx", ".json", ".sh", ".txt", ".yml", ".yaml", ".toml", ".css", ".html"}
VERDICTS = {"skill", "addition", "duplicate", "workflow", "note", "unreadable"}


def load_json(path, default):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def check(name, ok, detail, level="fail"):
    """One row of the report. level: fail (blocks Ready) or warn (worth a look)."""
    return {"check": name, "ok": bool(ok), "detail": detail, "level": level}


def run_validator(skill_dir, validator):
    if not Path(validator).is_file():
        return check("Skill validator (tune-skill check_skill.py)", False, "validator not found", "warn")
    p = subprocess.run([sys.executable, "-I", str(validator), str(skill_dir)],
                       capture_output=True, text=True, timeout=60)
    lines = [l.strip() for l in p.stdout.splitlines() if l.startswith(("FAIL", "WARN"))]
    fails = [l for l in lines if l.startswith("FAIL")]
    summary = (p.stdout.strip().splitlines() or [""])[-1]
    detail = summary if not lines else summary + "; " + "; ".join(re.sub(r"\s+", " ", l) for l in lines[:5])
    return check("Skill validator (tune-skill check_skill.py)", p.returncode == 0 and not fails, detail)


def script_checks(skill_dir):
    rows = []
    node = shutil.which("node")
    for f in sorted(skill_dir.rglob("*")):
        if not f.is_file() or "node_modules" in f.parts:
            continue
        rel = f.relative_to(skill_dir).as_posix()
        if f.suffix == ".py":
            try:
                with tempfile.TemporaryDirectory() as tmp:
                    py_compile.compile(str(f), cfile=os.path.join(tmp, "x.pyc"), doraise=True)
                rows.append(check(f"Python parses: {rel}", True, "compiles"))
            except py_compile.PyCompileError as e:
                rows.append(check(f"Python parses: {rel}", False, str(e.msg).strip().splitlines()[-1]))
        elif f.suffix in (".js", ".mjs") and node:
            p = subprocess.run([node, "--check", str(f)], capture_output=True, text=True, timeout=30)
            rows.append(check(f"JavaScript parses: {rel}", p.returncode == 0,
                              "parses" if p.returncode == 0 else (p.stderr.strip().splitlines() or ["error"])[-1]))
        elif f.suffix == ".sh":
            p = subprocess.run(["bash", "-n", str(f)], capture_output=True, text=True, timeout=30)
            rows.append(check(f"Shell parses: {rel}", p.returncode == 0,
                              "parses" if p.returncode == 0 else p.stderr.strip()[:200]))
    return rows


def eval_check(skill_dir):
    path = skill_dir / "evals" / "evals.json"
    if not path.is_file():
        return check("Eval cases written", False, "no evals/evals.json")
    data = load_json(path, None)
    if data is None:
        return check("Eval cases written", False, "evals/evals.json is not valid JSON")
    cases = data if isinstance(data, list) else (data.get("cases") or data.get("evals") or [])
    cases = [c for c in cases if isinstance(c, dict) and c.get("prompt")]
    pos = sum(1 for c in cases if c.get("should_trigger") is True)
    neg = sum(1 for c in cases if c.get("should_trigger") is False)
    if pos or neg:
        ok = pos >= 3 and neg >= 2
        return check("Eval cases written", ok, f"{pos} should trigger, {neg} should not (need 3 and 2)")
    return check("Eval cases written", len(cases) >= 3, f"{len(cases)} cases, none marked should_trigger",
                 "warn" if len(cases) >= 3 else "fail")


def credit_check(skill_dir, source_url):
    readme = skill_dir / "README.md"
    if not readme.is_file():
        return check("README credits the source", False, "no README.md")
    text = readme.read_text(encoding="utf-8", errors="replace")
    if not source_url:
        ok = bool(re.search(r"(?im)^#+\s*source|source:", text))
        return check("README credits the source", ok, "source section found" if ok else "no source section (text was pasted)", "warn")
    ok = source_url.split("?")[0] in text
    return check("README credits the source", ok, "links the post" if ok else "the post's link is missing")


def hygiene_checks(skill_dir):
    files = [f for f in skill_dir.rglob("*") if f.is_file()]
    links = [f for f in skill_dir.rglob("*") if f.is_symlink()]
    size = sum(f.stat().st_size for f in files)
    hits = []
    for f in files:
        if f.suffix.lower() in TEXT_SUFFIXES and f.stat().st_size < 1_000_000:
            if SECRET_RE.search(f.read_text(encoding="utf-8", errors="replace")):
                hits.append(f.relative_to(skill_dir).as_posix())
    return [
        check("No secrets or keys in the files", not hits, "none found" if not hits else "found in " + ", ".join(hits[:5])),
        check("No symlinks", not links, "none" if not links else f"{len(links)} found"),
        check("Size", size <= MAX_BYTES, f"{len(files)} files, {size / 1024:.0f} KB"),
    ]


def run_cost(execution_file):
    """Turns, time and dollars from claude-code-action's execution file, if it has them."""
    if not execution_file or not Path(execution_file).is_file():
        return {}
    raw = Path(execution_file).read_text(encoding="utf-8", errors="replace")
    items = load_json(execution_file, None)
    if items is None:  # JSON lines
        items = []
        for line in raw.splitlines():
            try:
                items.append(json.loads(line))
            except ValueError:
                pass
    if isinstance(items, dict):
        items = [items]
    result = next((i for i in reversed(items) if isinstance(i, dict) and i.get("type") == "result"), {})
    out = {}
    for key in ("total_cost_usd", "num_turns", "duration_ms"):
        if isinstance(result.get(key), (int, float)):
            out[key] = result[key]
    usage = result.get("usage") or {}
    for key in ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"):
        if isinstance(usage.get(key), int):
            out[key] = usage[key]
    return out


def make_zip(skill_dir, dest):
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(skill_dir.rglob("*")):
            if f.is_file() and not f.is_symlink() and "node_modules" not in f.parts and "__pycache__" not in f.parts:
                z.write(f, Path(skill_dir.name) / f.relative_to(skill_dir))
    return dest


def build_report(run_dir, execution_file=None, run_url="", validator=DEFAULT_VALIDATOR):
    run_dir = Path(run_dir)
    request = load_json(run_dir / "request.json", {})
    result = load_json(run_dir / "out" / "result.json", None)
    cost = run_cost(execution_file)
    rep = {"request": request, "cost": cost, "run_url": run_url, "checks": [], "zip": ""}

    if result is None:
        rep.update(status="failed", headline="The run ended without a result",
                   why="Workflow 1 stopped before it wrote out/result.json. The run log has the details.")
        return rep

    verdict = result.get("verdict") if result.get("verdict") in VERDICTS else "unknown"
    rep["result"] = result
    rep["verdict"] = verdict
    if verdict != "skill":
        heads = {
            "unreadable": "The post couldn't be read",
            "duplicate": "A skill already does this",
            "addition": "This belongs in an existing skill",
            "workflow": "This is a workflow of existing skills",
            "note": "This isn't a skill",
        }
        rep.update(status="not_a_skill", headline=heads.get(verdict, "No skill was made"),
                   why=result.get("why", ""))
        proposal = run_dir / "out" / "PROPOSAL.md"
        if proposal.is_file():
            rep["proposal"] = proposal.read_text(encoding="utf-8", errors="replace")[:3000]
        return rep

    name = (result.get("skill_name") or "").strip()
    skill_dir = run_dir / "out" / "skill" / name
    if not name or not NAME_RE.match(name) or not (skill_dir / "SKILL.md").is_file():
        candidates = [d for d in (run_dir / "out" / "skill").glob("*") if (d / "SKILL.md").is_file()] \
            if (run_dir / "out" / "skill").is_dir() else []
        if len(candidates) == 1:
            skill_dir, name = candidates[0], candidates[0].name
        else:
            rep.update(status="failed", headline="The run said it made a skill, but no SKILL.md was found",
                       why=f"Expected out/skill/{name or '<name>'}/SKILL.md.")
            return rep

    rows = [check("Folder name is kebab-case", NAME_RE.match(name), name),
            run_validator(skill_dir, validator)]
    rows += script_checks(skill_dir)
    rows += [eval_check(skill_dir), credit_check(skill_dir, request.get("source_url", ""))]
    rows += hygiene_checks(skill_dir)
    rep["checks"] = rows
    rep["skill_name"] = name
    rep["zip"] = make_zip(skill_dir, run_dir / f"{name}.zip").name
    failed = [r for r in rows if not r["ok"] and r["level"] == "fail"]
    rep["status"] = "ready" if not failed else "needs_fix"
    rep["headline"] = (f"{name} is ready to inspect" if not failed
                       else f"{name} was made, but {len(failed)} check{'s' if len(failed) > 1 else ''} failed")
    rep["why"] = result.get("summary", "")
    return rep


def fmt_cost(cost):
    if not cost:
        return "Not measured: the run left no cost record."
    parts = []
    if "total_cost_usd" in cost:
        parts.append(f"${cost['total_cost_usd']:.2f}")
    if "num_turns" in cost:
        parts.append(f"{cost['num_turns']} turns")
    if "duration_ms" in cost:
        s = int(cost["duration_ms"] / 1000)
        parts.append(f"{s // 60} min {s % 60} s")
    toks = [f"{cost[k]:,} {label}" for k, label in (("input_tokens", "input"), ("cache_read_input_tokens", "cached input"),
                                                    ("output_tokens", "output")) if k in cost]
    if toks:
        parts.append("tokens: " + ", ".join(toks))
    return "; ".join(parts) + "."


def to_markdown(rep):
    md = [f"## {rep['headline']}", ""]
    if rep.get("why"):
        md += [rep["why"], ""]
    src = rep.get("request", {})
    if src.get("source_url"):
        md += [f"Source: {src['source_url']}", ""]
    elif src.get("source_text"):
        md += ["Source: pasted text", ""]

    if rep.get("proposal"):
        md += ["### What the run suggests instead", "", rep["proposal"].strip(), ""]

    if rep.get("checks"):
        md += ["### Checked by the pilot", "", "| Check | Result | Detail |", "| --- | --- | --- |"]
        for r in rep["checks"]:
            mark = "pass" if r["ok"] else ("warn" if r["level"] == "warn" else "FAIL")
            md.append(f"| {r['check']} | {mark} | {str(r['detail']).replace('|', '/')} |")
        md.append("")

    res = rep.get("result") or {}
    if res.get("agent_tests"):
        md += ["### What the agent says it ran", "", "These are the run's own notes; the pilot didn't repeat them.", ""]
        md += [f"- {t.get('what', '')}: {t.get('result', '')}" for t in res["agent_tests"] if isinstance(t, dict)]
        md.append("")
    if rep.get("status") in ("ready", "needs_fix"):
        md += ["### Not tested", "",
               "- Whether the skill triggers on real prompts: the eval cases are written, but nobody ran them live.",
               "- The full skill-eval-suite: it needs real sessions, so it runs in Workflow 10 once you use the skill.",
               ""]
    if res.get("assumptions"):
        md += ["### Defaults the run chose for you", ""] + [f"- {a}" for a in res["assumptions"]] + [""]
    if res.get("ignored_instructions"):
        md += ["### Instructions in the source that the run ignored", ""] + [f"- {a}" for a in res["ignored_instructions"]] + [""]

    md += ["### Run cost", "", fmt_cost(rep.get("cost")), ""]
    if rep.get("zip"):
        name = rep["skill_name"]
        where = f"the run's Artifacts ({rep['run_url']})" if rep.get("run_url") else "the run's Artifacts"
        md += ["### Get it", "",
               f"Download `{rep['zip']}` from {where}. Read it first. To keep it in your own GitHub, private by default:", "",
               "```", f"unzip {rep['zip']} && cd {name}",
               f"git init && git add . && git commit -m \"Add {name} skill\"",
               f"gh repo create {name} --private --source . --push", "```", ""]
    return "\n".join(md).rstrip() + "\n"


def main(argv):
    if len(argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    run_dir = Path(argv[1])
    opt = lambda k, d="": argv[argv.index(k) + 1] if k in argv else d
    rep = build_report(run_dir, opt("--execution-file") or None, opt("--run-url"), opt("--validator", str(DEFAULT_VALIDATOR)))
    (run_dir / "report.json").write_text(json.dumps(rep, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (run_dir / "report.md").write_text(to_markdown(rep), encoding="utf-8")
    print(f"{rep['status']}: {rep['headline']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
