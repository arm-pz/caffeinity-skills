#!/usr/bin/env python3
"""Read-only check of a Gemini Docs MCP + Gemini Agent Skills setup.

Looks for the Gemini Docs MCP server (https://gemini-api-docs-mcp.dev) in the
MCP config files of common coding agents, for official Gemini skill folders,
and for Gemini guidelines in project rules files. Reports whether
GEMINI_API_KEY is set without printing its value. Never writes anything and
never uses the network.

Usage:
  python3 check_gemini_setup.py [project-dir] [--home DIR] [--json]

Exit codes: 0 = Docs MCP server and an official skill both found,
            1 = one or both missing, 2 = usage error.
"""
import json
import os
import re
import sys
from pathlib import Path

MCP_HOST = "gemini-api-docs-mcp.dev"
OFFICIAL_SKILLS = (
    "gemini-api-dev",
    "gemini-interactions-api",
    "gemini-api-cli",
    "gemini-live-api-dev",
    "gemini-omni-flash-api",
)
LEGACY = ("google-generativeai", "@google/generative-ai", "google.generativeai")

# (label, path relative to project or home, base)
MCP_FILES = [
    ("Claude Code (project)", ".mcp.json", "project"),
    ("Claude Code (user/local)", ".claude.json", "home"),
    ("Cursor (project)", ".cursor/mcp.json", "project"),
    ("Cursor (global)", ".cursor/mcp.json", "home"),
    ("VS Code (workspace)", ".vscode/mcp.json", "project"),
    ("VS Code (user)", ".config/Code/User/mcp.json", "home"),
    ("Codex (user)", ".codex/config.toml", "home"),
    ("Codex (project)", ".codex/config.toml", "project"),
    ("Antigravity / Gemini (user)", ".gemini/settings.json", "home"),
    ("Antigravity / Gemini (project)", ".gemini/settings.json", "project"),
]

SKILL_DIRS = [
    ".claude/skills", ".agents/skills", ".cursor/skills", ".codex/skills",
    ".gemini/skills", ".github/skills",
]

RULES_FILES = ["AGENTS.md", "CLAUDE.md", "GEMINI.md", ".cursorrules"]

MAX_BYTES = 2_000_000


def read_text(path):
    try:
        if not path.is_file() or path.stat().st_size > MAX_BYTES:
            return None
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def find_mcp(project, home):
    hits, seen = [], []
    for label, rel, base in MCP_FILES:
        path = (project if base == "project" else home) / rel
        text = read_text(path)
        if text is None:
            continue
        seen.append(str(path))
        if MCP_HOST in text:
            hits.append({"agent": label, "file": str(path)})
    return hits, seen


def skill_name_of(folder):
    """Return the skill's frontmatter name, or the folder name."""
    text = read_text(folder / "SKILL.md")
    if text:
        m = re.search(r"^name:\s*[\"']?([A-Za-z0-9._-]+)", text, re.M)
        if m:
            return m.group(1)
    return folder.name


def find_skills(project, home):
    found = []
    roots = []
    for rel in SKILL_DIRS:
        roots.append(project / rel)
        roots.append(home / rel)
    # Plugin caches: Claude Code and Codex keep installed plugin files under these.
    for plug in (home / ".claude" / "plugins", home / ".codex" / "plugins",
                 project / ".agents", home / ".gemini"):
        if plug.is_dir():
            roots.append(plug)
    checked = set()
    for root in roots:
        if not root.is_dir() or root in checked:
            continue
        checked.add(root)
        try:
            walker = os.walk(root)
            for dirpath, dirnames, filenames in walker:
                dirnames[:] = [d for d in dirnames if d not in (".git", "node_modules")]
                if "SKILL.md" not in filenames:
                    continue
                folder = Path(dirpath)
                name = skill_name_of(folder)
                if name in OFFICIAL_SKILLS or folder.name in OFFICIAL_SKILLS:
                    entry = {"skill": name if name in OFFICIAL_SKILLS else folder.name,
                             "path": str(folder)}
                    if entry not in found:
                        found.append(entry)
        except OSError:
            continue
    return found


def find_rules(project):
    out = []
    for name in RULES_FILES:
        text = read_text(project / name)
        if text is None:
            continue
        mentions = MCP_HOST in text or "gemini_search_docs" in text or "llms.txt" in text
        legacy = [w for w in LEGACY if w in text]
        out.append({"file": name, "gemini_guidelines": mentions,
                    "legacy_sdk_mentioned": legacy})
    return out


def key_status(project):
    if os.environ.get("GEMINI_API_KEY"):
        return "set (environment)"
    text = read_text(project / ".env")
    if text and re.search(r"^\s*(export\s+)?GEMINI_API_KEY\s*=\s*\S", text, re.M):
        return "set (.env, value not shown)"
    return "not set"


def check(project, home):
    mcp, mcp_seen = find_mcp(project, home)
    skills = find_skills(project, home)
    rules = find_rules(project)
    return {
        "project": str(project),
        "docs_mcp": {"found": bool(mcp), "locations": mcp, "config_files_read": mcp_seen},
        "skills": {"found": bool(skills), "installed": skills},
        "rules": rules,
        "gemini_api_key": key_status(project),
        "ok": bool(mcp) and bool(skills),
    }


def render(r):
    lines = [f"Project: {r['project']}"]
    if r["docs_mcp"]["found"]:
        lines.append("Docs MCP (geminiDocs): found")
        for h in r["docs_mcp"]["locations"]:
            lines.append(f"  - {h['agent']}: {h['file']}")
    else:
        lines.append("Docs MCP (geminiDocs): not found in the config files checked")
        if r["docs_mcp"]["config_files_read"]:
            lines.append("  checked: " + ", ".join(r["docs_mcp"]["config_files_read"]))
    if r["skills"]["found"]:
        lines.append("Official Gemini skills: found")
        for s in r["skills"]["installed"]:
            lines.append(f"  - {s['skill']}: {s['path']}")
    else:
        lines.append("Official Gemini skills: none found")
    if r["rules"]:
        for f in r["rules"]:
            note = "mentions Gemini docs lookup" if f["gemini_guidelines"] else "no Gemini docs guidance"
            if f["legacy_sdk_mentioned"]:
                note += "; mentions legacy SDK " + ", ".join(f["legacy_sdk_mentioned"])
            lines.append(f"Rules {f['file']}: {note}")
    else:
        lines.append("Rules: no AGENTS.md, CLAUDE.md, GEMINI.md or .cursorrules in the project root")
    lines.append(f"GEMINI_API_KEY: {r['gemini_api_key']}")
    lines.append("Result: " + ("MCP and skills both found" if r["ok"]
                               else "incomplete: connect the missing piece, then restart the agent"))
    lines.append("Note: plugin installs or agents that store config elsewhere may not show up. "
                 "Confirm with the agent's own status check.")
    return "\n".join(lines)


def main(argv):
    args = list(argv)
    as_json = "--json" in args
    if as_json:
        args.remove("--json")
    home = Path.home()
    if "--home" in args:
        i = args.index("--home")
        if i + 1 >= len(args):
            print("--home needs a directory", file=sys.stderr)
            return 2
        home = Path(args[i + 1]).expanduser()
        del args[i:i + 2]
    if len(args) > 1 or (args and args[0].startswith("-")):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    project = Path(args[0] if args else ".").expanduser()
    if not project.is_dir():
        print(f"not a directory: {project}", file=sys.stderr)
        return 2
    result = check(project.resolve(), home.resolve())
    print(json.dumps(result, indent=2) if as_json else render(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
