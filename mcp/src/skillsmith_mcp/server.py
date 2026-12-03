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

from .skills import SkillsExtension
from .tasks import TasksExtension, ToolInputError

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
    proc = await asyncio.create_subprocess_exec(
        sys.executable, "-I", str(script), *args,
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


def build_server(skills_dir: Path) -> MCPServer:
    if not (skills_dir / "workflow-router" / "SKILL.md").is_file() and not any(skills_dir.glob("*/SKILL.md")):
        raise SystemExit(f"No skills found in {skills_dir}. Pass --skills-dir or set SKILLSMITH_SKILLS_DIR.")

    skills = SkillsExtension(skills_dir)
    tasks = TasksExtension()

    @tasks.task_tool("harness_inventory")
    async def _harness_task(project_root: str, include_user: bool = False, mine_sessions: bool = True,
                            progress: Callable[[str], None] | None = None) -> dict[str, Any]:
        return await harness_inventory(skills_dir, project_root, include_user, mine_sessions, progress)

    server = MCPServer(
        name="skillsmith",
        title="skillsmith",
        description="Agent skills and workflows from skillsmith.tech, served over MCP.",
        website_url="https://skillsmith.tech",
        instructions=INSTRUCTIONS,
        version="0.1.0",
        extensions=[skills, tasks],
    )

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


def main() -> None:
    parser = argparse.ArgumentParser(prog="skillsmith-mcp", description=__doc__)
    parser.add_argument("--skills-dir", type=Path,
                        default=Path(os.environ.get("SKILLSMITH_SKILLS_DIR", REPO_SKILLS)),
                        help="folder of skills to serve (default: this repo's plugins/caffeinity/skills)")
    parser.add_argument("--transport", choices=["stdio", "streamable-http"], default="stdio")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    server = build_server(args.skills_dir.expanduser().resolve())
    if args.transport == "stdio":
        server.run("stdio")
    else:
        server.run("streamable-http", port=args.port)


if __name__ == "__main__":
    main()
