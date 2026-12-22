"""skillsmith MCP server: the caffeinity skills over MCP, plus a background harness inventory."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

from mcp.server.mcpserver import MCPServer

from .skills import Skill, SkillsExtension
from .tasks import TasksExtension, ToolInputError
from .workflows import Workflow, load_workflows, resolve

REPO_SKILLS = Path(__file__).resolve().parents[3] / "plugins" / "caffeinity" / "skills"

INSTRUCTIONS = """\
skillsmith serves agent skills from skillsmith.tech (github.com/arm-pz) over MCP.
Load a skill only when the task matches its description. If you are not sure which
skill fits, start with skill://workflow-router/SKILL.md, which routes a request to
the right skill or workflow. To audit an existing agent setup (CLAUDE.md, hooks, MCP
config, skills), load skill://harness-audit/SKILL.md and use the harness_inventory
tool for its inventory and session-mining steps; it runs as a background task when
the client supports tasks."""


async def _run_script(script: Path, args: list[str]) -> Any:
    # -E -s, not -I: -I also drops the script's own folder from sys.path, and the
    # harness-audit scripts import a sibling common.py. The cwd stays off the path either way.
    proc = await asyncio.create_subprocess_exec(
        sys.executable, "-E", "-s", str(script), *args,
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
    )
    try:
        out, err = await proc.communicate()
    except asyncio.CancelledError:
        proc.kill()
        await proc.wait()
        raise
    if proc.returncode != 0:
        raise RuntimeError(f"{script.name} exited {proc.returncode}: {err.decode(errors='replace')[-500:]}")
    return json.loads(out)


async def harness_inventory(
    skills_dir: Path,
    project_root: str,
    include_user: bool = False,
    mine_sessions: bool = True,
    progress: Callable[[str], None] | None = None,
) -> dict[str, Any]:
    report = progress or (lambda _msg: None)
    root = Path(project_root).expanduser()
    if not root.is_dir():
        raise ToolInputError(f"project_root is not a directory on this machine: {project_root}")
    scripts = skills_dir / "harness-audit" / "scripts"
    if not scripts.is_dir():
        raise ToolInputError("The harness-audit skill is not in this server's skills folder.")

    report("Listing the harness (instruction files, hooks, MCP servers, skills).")
    args = [str(root)] + ([] if include_user else ["--no-user"])
    result: dict[str, Any] = {"project_root": str(root.resolve()), "inventory": await _run_script(scripts / "inventory.py", args)}

    if mine_sessions:
        report("Mining past Claude Code sessions for repeated corrections.")
        result["sessions"] = await _run_script(scripts / "mine_sessions.py", [str(root)])
    else:
        result["sessions"] = None
        result["not_checked"] = ["session mining skipped (mine_sessions=false)"]
    result["next_step"] = "Apply the six checks in skill://harness-audit/references/checks.md and write the report."
    return result


def listing_tokens(skills: list[Skill]) -> int:
    """Rough tokens a host spends each session to list these skills (name + description, ~4 chars a token)."""
    return sum(len(s.frontmatter["name"]) + len(str(s.frontmatter["description"])) for s in skills) // 4


def workflow_instructions(flow: Workflow, served: set[str]) -> str:
    lines = [f"skillsmith {flow.label}: {flow.goal}.",
             "This server serves only this workflow's skills. Run the steps in order and load each",
             "step's skill when you reach it; each skill says when to stop.", ""]
    for i, (names, optional) in enumerate(flow.steps, 1):
        uris = [f"skill://{n}/SKILL.md" for n in names if n in served]
        if not uris:
            continue
        choice = " or ".join(uris)
        lines.append(f"{i}. {'(optional) ' if optional else ''}{choice}")
    extra = [n for n in flow.skills(served) if n not in flow.step_skills()]
    if extra:
        lines += ["", "Related skills the workflow mentions: " + ", ".join(f"skill://{n}/SKILL.md" for n in extra)]
    if "harness-audit" in served:
        lines += ["", "For harness-audit's inventory and session-mining steps, call the harness_inventory tool."]
    lines += ["", "For any other goal, the full catalog and the other workflows are at https://skillsmith.tech."]
    return "\n".join(lines)


def build_server(skills_dir: Path, workflow: str | None = None) -> MCPServer:
    if not any(skills_dir.glob("*/SKILL.md")):
        raise SystemExit(f"No skills found in {skills_dir}. Pass --skills-dir or set SKILLSMITH_SKILLS_DIR.")

    name, title, instructions = "skillsmith", "skillsmith", INSTRUCTIONS
    if workflow is None:
        skills = SkillsExtension(skills_dir)
    else:
        flow = resolve(load_workflows(skills_dir), workflow)
        available = {p.parent.name for p in skills_dir.glob("*/SKILL.md")}
        skills = SkillsExtension(skills_dir, only=flow.skills(available))
        served = {s.skill_path for s in skills.skills}
        name, title = f"skillsmith-{flow.slug}", f"skillsmith · {flow.label}"
        instructions = workflow_instructions(flow, served)

    has_harness = any(s.skill_path == "harness-audit" for s in skills.skills)
    tasks = TasksExtension()

    @tasks.task_tool("harness_inventory")
    async def _harness_task(project_root: str, include_user: bool = False, mine_sessions: bool = True,
                            progress: Callable[[str], None] | None = None) -> dict[str, Any]:
        return await harness_inventory(skills_dir, project_root, include_user, mine_sessions, progress)

    server = MCPServer(
        name=name,
        title=title,
        description="Agent skills and workflows from skillsmith.tech, served over MCP.",
        website_url="https://skillsmith.tech",
        instructions=instructions,
        version="0.2.0",
        extensions=[skills, tasks] if has_harness else [skills],
    )
    if not has_harness:
        return server

    @server.tool(
        name="harness_inventory",
        description=(
            "Inventory a coding-agent harness in a local project (instruction files, rules, hooks, MCP servers, "
            "skills, commands, agents) and mine its past Claude Code sessions for repeated corrections. "
            "Read-only. Feeds the harness-audit skill. Runs as a background task on clients that support tasks."
        ),
    )
    async def harness_inventory_tool(project_root: str, include_user: bool = False,
                                     mine_sessions: bool = True) -> dict[str, Any]:
        """project_root: absolute path of the project to audit. include_user: also read ~/.claude.
        mine_sessions: also read ~/.claude/projects session logs for this project."""
        try:
            return await harness_inventory(skills_dir, project_root, include_user, mine_sessions)
        except ToolInputError as exc:
            raise ValueError(str(exc)) from None

    return server


def print_workflows(skills_dir: Path) -> None:
    full = SkillsExtension(skills_dir).skills
    print(f"{'#':>3}  {'workflow':<24} {'skills':>6} {'~tokens':>8}")
    for flow in sorted(load_workflows(skills_dir).values(), key=lambda f: f.number):
        served = SkillsExtension(skills_dir, only=flow.skills({s.skill_path for s in full})).skills
        print(f"{flow.number:>3}  {flow.slug:<24} {len(served):>6} {listing_tokens(served):>8}")
    print(f"{'':>3}  {'(full catalog)':<24} {len(full):>6} {listing_tokens(full):>8}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="skillsmith-mcp", description=__doc__)
    parser.add_argument("--skills-dir", type=Path,
                        default=Path(os.environ.get("SKILLSMITH_SKILLS_DIR", REPO_SKILLS)),
                        help="folder of skills to serve (default: this repo's plugins/caffeinity/skills)")
    parser.add_argument("--workflow", default=os.environ.get("SKILLSMITH_WORKFLOW"),
                        help="serve one workflow's skills only, by slug or number (e.g. launch-safely or 3)")
    parser.add_argument("--list-workflows", action="store_true",
                        help="print each workflow, its skill count and listing cost, then exit")
    parser.add_argument("--transport", choices=["stdio", "streamable-http"], default="stdio")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    skills_dir = args.skills_dir.expanduser().resolve()
    if args.list_workflows:
        print_workflows(skills_dir)
        return
    server = build_server(skills_dir, args.workflow)
    if args.transport == "stdio":
        server.run("stdio")
    else:
        server.run("streamable-http", port=args.port)


if __name__ == "__main__":
    main()
