"""End-to-end tests: an in-process client talks to the server over the 2026-07-28 protocol."""

from __future__ import annotations

import asyncio
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import pytest
from mcp import Client
from mcp.client import advertise
from mcp.shared.exceptions import MCPError
from mcp_types import Request
from pydantic import TypeAdapter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from skillsmith_mcp.server import REPO_SKILLS, build_server  # noqa: E402
from skillsmith_mcp.skills import parse_frontmatter  # noqa: E402

pytestmark = pytest.mark.anyio
RAW = TypeAdapter(dict[str, Any])
TASKS = "io.modelcontextprotocol/tasks"


class RawRequest(Request[dict[str, Any] | None, str]):
    pass


class TaskRequest(Request[dict[str, Any], str]):
    name_param = "taskId"


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture
def skills_dir(tmp_path: Path) -> Path:
    """A small skills folder: two skills, one nested, plus the real harness-audit."""
    root = tmp_path / "skills"
    (root / "hello" / "references").mkdir(parents=True)
    (root / "hello" / "SKILL.md").write_text("---\nname: hello\ndescription: Say hello.\nlicense: MIT\n---\n\n# hello\n")
    (root / "hello" / "references" / "notes.md").write_text("notes\n")
    (root / "team" / "greet").mkdir(parents=True)
    (root / "team" / "greet" / "SKILL.md").write_text("---\nname: greet\ndescription: Greet a team.\n---\nbody\n")
    (root / "bad").mkdir()
    (root / "bad" / "SKILL.md").write_text("---\nname: not-bad\ndescription: Wrong folder name.\n---\n")
    import shutil
    shutil.copytree(REPO_SKILLS / "harness-audit", root / "harness-audit")
    return root


async def raw(client: Client, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    cls = TaskRequest if method.startswith("tasks/") else RawRequest
    return await client.session.send_request(cls(method=method, params=params or {}), RAW)


async def test_discover_declares_both_extensions(skills_dir: Path) -> None:
    async with Client(build_server(skills_dir)) as client:
        extensions = client.server_capabilities.extensions or {}
        assert "io.modelcontextprotocol/skills" in extensions
        assert TASKS in extensions
        assert client.server_capabilities.resources is not None


async def test_skills_list_entries_match_files(skills_dir: Path) -> None:
    async with Client(build_server(skills_dir)) as client:
        result = await raw(client, "skills/list")
        by_uri = {s["uri"]: s for s in result["skills"]}
        assert set(by_uri) == {"skill://hello/SKILL.md", "skill://team/greet/SKILL.md",
                               "skill://harness-audit/SKILL.md"}  # bad/ is skipped
        hello = by_uri["skill://hello/SKILL.md"]
        assert hello["frontmatter"] == {"name": "hello", "description": "Say hello.", "license": "MIT"}
        files = {r["uri"]: r for r in hello["resources"]}
        assert set(files) == {"skill://hello/SKILL.md", "skill://hello/references/notes.md"}
        for uri, entry in files.items():
            data = (skills_dir / uri.removeprefix("skill://")).read_bytes()
            assert entry["size"] == len(data)
            assert entry["digest"] == "sha256:" + hashlib.sha256(data).hexdigest()


async def test_read_matches_digest_and_frontmatter(skills_dir: Path) -> None:
    async with Client(build_server(skills_dir)) as client:
        entry = (await raw(client, "skills/get", {"uri": "skill://team/greet/SKILL.md"}))["skill"]
        read = await client.read_resource("skill://team/greet/SKILL.md")
        text = read.contents[0].text
        assert read.contents[0].mime_type == "text/markdown"
        assert "sha256:" + hashlib.sha256(text.encode()).hexdigest() == entry["resources"][0]["digest"]
        assert parse_frontmatter(text) == entry["frontmatter"]


async def test_skills_get_unknown_is_invalid_params(skills_dir: Path) -> None:
    async with Client(build_server(skills_dir)) as client:
        with pytest.raises(MCPError) as err:
            await raw(client, "skills/get", {"uri": "skill://nope/SKILL.md"})
        assert err.value.error.code == -32602


async def test_skills_list_paginates() -> None:
    async with Client(build_server(REPO_SKILLS)) as client:
        seen, cursor = [], None
        while True:
            page = await raw(client, "skills/list", {"cursor": cursor} if cursor else {})
            seen += [s["uri"] for s in page["skills"]]
            cursor = page.get("nextCursor")
            if not cursor:
                break
        assert len(seen) == len(set(seen)) == len(list(REPO_SKILLS.rglob("SKILL.md")))
        for uri in seen:
            assert uri.rsplit("/", 2)[-2] == (await raw(client, "skills/get", {"uri": uri}))["skill"]["frontmatter"]["name"]


async def test_harness_inventory_runs_synchronously_without_tasks(skills_dir: Path, tmp_path: Path) -> None:
    project = tmp_path / "proj"
    project.mkdir()
    (project / "CLAUDE.md").write_text("# Rules\n- be brief\n")
    async with Client(build_server(skills_dir)) as client:
        result = await client.call_tool("harness_inventory", {"project_root": str(project), "mine_sessions": False})
        assert not result.is_error
        payload = json.loads(result.content[0].text)
        assert payload["project_root"] == str(project.resolve())
        assert "CLAUDE.md" in json.dumps(payload["inventory"])


async def test_harness_inventory_runs_as_task(skills_dir: Path, tmp_path: Path) -> None:
    project = tmp_path / "proj"
    project.mkdir()
    (project / "AGENTS.md").write_text("Use tabs.\n")
    async with Client(build_server(skills_dir), extensions=[advertise(TASKS)]) as client:
        created = await raw(client, "tools/call", {"name": "harness_inventory",
                                                   "arguments": {"project_root": str(project)}})
        assert created["resultType"] == "task"
        assert created["status"] == "working"
        task_id = created["taskId"]
        for _ in range(100):
            task = await raw(client, "tasks/get", {"taskId": task_id})
            if task["status"] != "working":
                break
            await asyncio.sleep(0.05)
        assert task["status"] == "completed", task
        assert task["resultType"] == "complete"
        assert task["result"]["isError"] is False
        structured = task["result"]["structuredContent"]
        assert "AGENTS.md" in json.dumps(structured["inventory"])
        assert "sessions" in structured


async def test_task_tool_error_and_unknown_task(skills_dir: Path) -> None:
    async with Client(build_server(skills_dir), extensions=[advertise(TASKS)]) as client:
        created = await raw(client, "tools/call", {"name": "harness_inventory",
                                                   "arguments": {"project_root": "/no/such/dir"}})
        for _ in range(50):
            task = await raw(client, "tasks/get", {"taskId": created["taskId"]})
            if task["status"] != "working":
                break
            await asyncio.sleep(0.02)
        assert task["status"] == "completed"
        assert task["result"]["isError"] is True
        with pytest.raises(MCPError) as err:
            await raw(client, "tasks/get", {"taskId": "missing"})
        assert err.value.error.code == -32602


async def test_cancel_acknowledges(skills_dir: Path, tmp_path: Path) -> None:
    async with Client(build_server(skills_dir), extensions=[advertise(TASKS)]) as client:
        created = await raw(client, "tools/call", {"name": "harness_inventory",
                                                   "arguments": {"project_root": str(tmp_path)}})
        ack = await raw(client, "tasks/cancel", {"taskId": created["taskId"]})
        assert ack.get("resultType") == "complete"
        # Cancellation is eventually consistent: poll until the task settles.
        for _ in range(50):
            task = await raw(client, "tasks/get", {"taskId": created["taskId"]})
            if task["status"] != "working":
                break
            await asyncio.sleep(0.02)
        assert task["status"] in {"cancelled", "completed"}


async def test_stdio_wire_and_legacy_client(tmp_path: Path) -> None:
    """Spawn the real server over stdio; a legacy (initialize) client still gets skills and a sync tool result."""
    from mcp import StdioServerParameters

    params = StdioServerParameters(command=sys.executable, args=["-m", "skillsmith_mcp"],
                                   env={"PYTHONPATH": str(ROOT / "src")}, cwd=str(ROOT))
    async with Client(params, extensions=[advertise(TASKS)]) as client:
        listed = await raw(client, "skills/list")
        assert len(listed["skills"]) == 50 and listed["nextCursor"]
        assert (await raw(client, "skills/get", {"uri": "skill://workflow-router/SKILL.md"}))["skill"]
        created = await raw(client, "tools/call", {"name": "harness_inventory",
                                                   "arguments": {"project_root": str(tmp_path), "mine_sessions": False}})
        assert created["resultType"] == "task"
    async with Client(params, mode="legacy") as client:
        assert (await raw(client, "skills/get", {"uri": "skill://harness-audit/SKILL.md"}))["skill"]
        result = await client.call_tool("harness_inventory", {"project_root": str(tmp_path), "mine_sessions": False})
        assert not result.is_error


async def test_workflow_server_serves_only_its_skills() -> None:
    from skillsmith_mcp.workflows import load_workflows

    flow = load_workflows(REPO_SKILLS)["launch-safely"]
    async with Client(build_server(REPO_SKILLS, "launch-safely")) as client:
        assert client.server_info.name == "skillsmith-launch-safely"
        listed = await raw(client, "skills/list")
        names = [s["frontmatter"]["name"] for s in listed["skills"]]
        assert "nextCursor" not in listed
        assert names[: len(flow.step_skills())] == flow.step_skills()  # steps first, in order
        assert "draft-skill" not in names
        with pytest.raises(MCPError):
            await raw(client, "skills/get", {"uri": "skill://draft-skill/SKILL.md"})
        assert "1. skill://web-preflight/SKILL.md" in client.instructions
        assert "io.modelcontextprotocol/tasks" not in (client.server_capabilities.extensions or {})
        assert (await client.list_tools()).tools == []


async def test_every_workflow_builds_and_is_smaller_than_the_catalog() -> None:
    from skillsmith_mcp.server import listing_tokens
    from skillsmith_mcp.skills import SkillsExtension
    from skillsmith_mcp.workflows import load_workflows

    flows = load_workflows(REPO_SKILLS)
    assert len(flows) >= 12
    full = listing_tokens(SkillsExtension(REPO_SKILLS).skills)
    for flow in flows.values():
        server = build_server(REPO_SKILLS, str(flow.number))
        async with Client(server) as client:
            served = (await raw(client, "skills/list"))["skills"]
            assert served, flow.slug
            # every step names at least one skill the server actually serves
            names = {s["frontmatter"]["name"] for s in served}
            for step, _ in flow.steps:
                assert names & set(step), (flow.slug, step)
        assert listing_tokens(SkillsExtension(REPO_SKILLS, only=sorted(names)).skills) < full / 4


async def test_coding_agent_workflow_keeps_the_harness_task(tmp_path: Path) -> None:
    async with Client(build_server(REPO_SKILLS, "set-up-a-coding-agent"), extensions=[advertise(TASKS)]) as client:
        assert TASKS in (client.server_capabilities.extensions or {})
        created = await raw(client, "tools/call", {"name": "harness_inventory",
                                                   "arguments": {"project_root": str(tmp_path), "mine_sessions": False}})
        assert created["resultType"] == "task"


def test_unknown_workflow_names_the_known_ones() -> None:
    with pytest.raises(SystemExit) as err:
        build_server(REPO_SKILLS, "no-such-flow")
    assert "launch-safely" in str(err.value)
