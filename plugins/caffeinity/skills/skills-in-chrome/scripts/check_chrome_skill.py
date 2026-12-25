#!/usr/bin/env python3
"""Check a drafted Skill for Chrome against Chrome's documented SKILL.md rules.

Usage:
    python3 check_chrome_skill.py <skill-folder-or-SKILL.md> [--json]

FAIL: breaks a rule Chrome documents (developer.chrome.com, "Build and import
agent skills in Gemini in Chrome", Nov 17, 2026), or the file cannot be read.
WARN: a writing problem that makes a Chrome skill less likely to work well.
Exit code 1 if any FAIL, otherwise 0. Standard library only.
"""
import json
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
MAX_NAME = 64
MAX_DESC = 1024
SUPPORTED_REF = {".html", ".htm", ".md", ".pdf", ".csv", ".txt", ".json", ".yaml", ".yml", ".xml"}
SCRIPT_EXT = {".js", ".mjs", ".cjs", ".ts", ".py", ".sh", ".bash", ".rb", ".pl", ".ps1", ".php", ".exe", ".bat"}
SKIP_DIRS = {".git", "__pycache__"}
PAGE_WORDS = re.compile(r"\b(page|tab|tabs|draft|document|article|recipe|listing|screen)\b", re.I)
ELSEWHERE = re.compile(r"\b(go to|navigate to|open the website|visit|search the web for|browse to)\b", re.I)
TRIGGER = re.compile(r"\b(use when|use whenever|use this when|use for|when the user)\b", re.I)


def split_frontmatter(text):
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.replace("\r\n", "\n").split("\n")
    if not lines or lines[0].strip() != "---":
        return None, text
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return lines[1:i], "\n".join(lines[i + 1:])
    return None, text


def unquote(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    return v


def parse_frontmatter(fm_lines):
    """Small YAML subset: top-level scalars, folded/literal blocks, one nested map."""
    data, errors = {}, []
    i = 0
    while i < len(fm_lines):
        line = fm_lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        if line[0] in " \t":
            errors.append(f"unexpected indented line: {line.strip()}")
            i += 1
            continue
        m = re.match(r"([A-Za-z0-9_-]+)\s*:(.*)$", line)
        if not m:
            errors.append(f"cannot parse line: {line.strip()}")
            i += 1
            continue
        key, rest = m.group(1), m.group(2).strip()
        i += 1
        if rest in (">", ">-", "|", "|-", ">+", "|+"):
            block = []
            while i < len(fm_lines) and (not fm_lines[i].strip() or fm_lines[i][0] in " \t"):
                block.append(fm_lines[i].strip())
                i += 1
            joiner = "\n" if rest[0] == "|" else " "
            data[key] = joiner.join(b for b in block if b).strip()
        elif rest == "":
            nested = {}
            is_map = True
            while i < len(fm_lines) and (not fm_lines[i].strip() or fm_lines[i][0] in " \t"):
                sub = fm_lines[i]
                i += 1
                if not sub.strip():
                    continue
                sm = re.match(r"\s+([A-Za-z0-9_.-]+)\s*:\s*(.*)$", sub)
                if not sm:
                    is_map = False
                    nested.setdefault("_items", []).append(sub.strip())
                    continue
                nested[sm.group(1)] = unquote(sm.group(2))
            data[key] = nested if is_map else nested.get("_items", [])
        else:
            data[key] = unquote(rest)
    return data, errors


def check(target):
    fails, warns, notes = [], [], []
    p = Path(target)
    if p.is_dir():
        skill_md, folder = p / "SKILL.md", p
    else:
        skill_md, folder = p, p.parent
    if not skill_md.is_file():
        return [f"no SKILL.md at {skill_md}"], [], [], {}
    text = skill_md.read_text(encoding="utf-8", errors="replace")
    fm, body = split_frontmatter(text)
    info = {}
    if fm is None:
        fails.append("SKILL.md has no YAML frontmatter between --- lines")
        data = {}
    else:
        data, errs = parse_frontmatter(fm)
        fails.extend(errs)

    name = data.get("name")
    if not name:
        fails.append("frontmatter has no name (required by Chrome)")
    elif not isinstance(name, str):
        fails.append("name must be text")
    else:
        info["name"] = name
        if len(name) > MAX_NAME:
            fails.append(f"name is {len(name)} characters; Chrome allows up to {MAX_NAME}")
        if not NAME_RE.fullmatch(name):
            fails.append(f"name '{name}' must be lowercase letters, numbers and hyphens, and cannot start or end with a hyphen")
        if p.is_dir() and folder.name != name:
            warns.append(f"folder '{folder.name}' differs from name '{name}'; keep them the same so the skill is easy to find")

    desc = data.get("description")
    if not desc:
        fails.append("frontmatter has no description (required by Chrome)")
    elif not isinstance(desc, str):
        fails.append("description must be text")
    else:
        desc = " ".join(desc.split())
        info["description_chars"] = len(desc)
        if len(desc) > MAX_DESC:
            fails.append(f"description is {len(desc)} characters; Chrome allows up to {MAX_DESC}")
        if not TRIGGER.search(desc):
            warns.append("description has no trigger such as 'Use when the user asks for...'; Gemini sees only the name and description when deciding to apply a skill automatically")

    meta = data.get("metadata")
    if meta is not None:
        if not isinstance(meta, dict):
            fails.append("metadata must be a map of string keys to string values")
        else:
            for k, v in meta.items():
                if k == "_items" or not isinstance(v, str) or v == "" or v.startswith("[") or v.startswith("{"):
                    fails.append(f"metadata value for '{k}' is not a plain string; Chrome expects string values")

    for k in sorted(data):
        if k not in ("name", "description", "metadata"):
            warns.append(f"field '{k}' is not supported by Chrome and is removed on import")

    if not body.strip():
        fails.append("SKILL.md has no instructions after the frontmatter")
    else:
        if ELSEWHERE.search(body) and not PAGE_WORDS.search(body):
            warns.append("instructions seem to send Gemini elsewhere; a Chrome skill works on the current page and shared tabs, so say what to look for there")
        elif not PAGE_WORDS.search(body):
            warns.append("instructions never mention the page, tab or draft; say what to read on the current page or shared tabs")
        body_lines = len(body.strip().splitlines())
        info["body_lines"] = body_lines
        if body_lines > 80:
            warns.append(f"instructions are {body_lines} lines; keep them short and move long material into a reference file")
        if name and re.search(r"\b(version|v)\s*\d+\.\d+", body, re.I):
            notes.append("instructions mention a specific version; check the skill is written for a type of task, not one task")

    if p.is_dir():
        files = []
        for f in sorted(folder.rglob("*")):
            if any(part in SKIP_DIRS for part in f.parts):
                continue
            if f.is_file() and f != skill_md:
                files.append(f)
        info["extra_files"] = len(files)
        for f in files:
            rel = f.relative_to(folder)
            ext = f.suffix.lower()
            if ext in SCRIPT_EXT:
                fails.append(f"{rel} is a script or code file; Chrome can't upload skills that contain them")
            elif ext not in SUPPORTED_REF:
                warns.append(f"{rel} is not a documented reference format (.html, .md, structured text, .pdf, .csv, .txt)")
    return fails, warns, notes, info


def main(argv):
    args = [a for a in argv if a != "--json"]
    as_json = "--json" in argv
    if len(args) != 1:
        print(__doc__.strip())
        return 2
    fails, warns, notes, info = check(args[0])
    if as_json:
        print(json.dumps({"fail": fails, "warn": warns, "note": notes, "info": info}, indent=2))
    else:
        for m in fails:
            print(f"FAIL  {m}")
        for m in warns:
            print(f"WARN  {m}")
        for m in notes:
            print(f"NOTE  {m}")
        if not fails and not warns:
            print("OK    no findings")
        print(f"\n{len(fails)} fail, {len(warns)} warn")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
