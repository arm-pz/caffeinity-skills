"""MCP Tasks (io.modelcontextprotocol/tasks).

Tools registered with `TasksExtension.task_tool` run in the background when the
calling client declares the tasks extension on its request: `tools/call` returns
a task handle at once (`resultType: "task"`), and the client polls `tasks/get`
until the task is completed, failed or cancelled. Clients that did not declare
the extension get the ordinary synchronous result from the same tool.

The store is in memory, which suits a local stdio server: tasks live as long as
the server process does.
"""

from __future__ import annotations

import asyncio
import inspect
import json
import time
import uuid
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from mcp.server.extension import Extension, MethodBinding
from mcp.shared.exceptions import MCPError
from mcp_types import CallToolRequestParams, RequestParams
from mcp_types.version import MODERN_PROTOCOL_VERSIONS

EXTENSION_ID = "io.modelcontextprotocol/tasks"
CLIENT_CAPS_META_KEY = "io.modelcontextprotocol/clientCapabilities"
INVALID_PARAMS = -32602
INTERNAL_ERROR = -32603
TERMINAL = {"completed", "failed", "cancelled"}

TaskFn = Callable[..., Awaitable[Any]]


class ToolInputError(ValueError):
    """Raised by a task tool for bad input: reported as a tool error, not a failed task."""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _tool_result(value: Any, is_error: bool = False) -> dict[str, Any]:
    text = value if isinstance(value, str) else json.dumps(value, indent=2)
    result: dict[str, Any] = {"content": [{"type": "text", "text": text}], "isError": is_error}
    if isinstance(value, dict):
        result["structuredContent"] = value
    return result


@dataclass
class TaskRecord:
    task_id: str
    ttl_ms: int | None
    poll_interval_ms: int
    status: str = "working"
    status_message: str | None = None
    created_at: str = field(default_factory=_now)
    last_updated_at: str = field(default_factory=_now)
    created_monotonic: float = field(default_factory=time.monotonic)
    result: dict[str, Any] | None = None
    error: dict[str, Any] | None = None
    runner: asyncio.Task[None] | None = None

    def update(self, status: str, message: str | None = None) -> None:
        if self.status in TERMINAL:
            return
        self.status = status
        self.status_message = message
        self.last_updated_at = _now()

    def expired(self) -> bool:
        return self.ttl_ms is not None and (time.monotonic() - self.created_monotonic) * 1000 > self.ttl_ms

    def wire(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "taskId": self.task_id,
            "status": self.status,
            "createdAt": self.created_at,
            "lastUpdatedAt": self.last_updated_at,
            "ttlMs": self.ttl_ms,
            "pollIntervalMs": self.poll_interval_ms,
        }
        if self.status_message:
            out["statusMessage"] = self.status_message
        if self.status == "completed":
            out["result"] = self.result
        if self.status == "failed":
            out["error"] = self.error
        return out


class TaskIdParams(RequestParams):
    task_id: str


class TaskUpdateParams(RequestParams):
    task_id: str
    input_responses: dict[str, Any] | None = None


def client_declared_tasks(ctx: Any) -> bool:
    """True when this request's client capabilities list the tasks extension."""
    meta = getattr(ctx, "meta", None) or {}
    caps = meta.get(CLIENT_CAPS_META_KEY) if isinstance(meta, dict) else None
    if isinstance(caps, dict) and EXTENSION_ID in (caps.get("extensions") or {}):
        return True
    session_caps = getattr(getattr(ctx, "session", None), "client_capabilities", None)
    extensions = getattr(session_caps, "extensions", None) or {}
    return EXTENSION_ID in extensions


class TasksExtension(Extension):
    identifier = EXTENSION_ID

    def __init__(self, ttl_ms: int | None = 60 * 60 * 1000, poll_interval_ms: int = 2000) -> None:
        self.ttl_ms = ttl_ms
        self.poll_interval_ms = poll_interval_ms
        self._tools: dict[str, TaskFn] = {}
        self._tasks: dict[str, TaskRecord] = {}

    def task_tool(self, name: str) -> Callable[[TaskFn], TaskFn]:
        """Mark an async tool function as one that may run as a background task."""

        def register(fn: TaskFn) -> TaskFn:
            self._tools[name] = fn
            return fn

        return register

    def methods(self) -> Sequence[MethodBinding]:
        return (
            MethodBinding("tasks/get", TaskIdParams, self._get),
            MethodBinding("tasks/update", TaskUpdateParams, self._update),
            MethodBinding("tasks/cancel", TaskIdParams, self._cancel),
        )

    async def intercept_tool_call(self, params: CallToolRequestParams, ctx: Any, call_next: Any) -> Any:
        fn = self._tools.get(params.name)
        if fn is None or ctx.protocol_version not in MODERN_PROTOCOL_VERSIONS or not client_declared_tasks(ctx):
            return await call_next(ctx)
        try:
            inspect.signature(fn).bind(**(params.arguments or {}), progress=None)
        except TypeError:
            # Bad arguments: let the ordinary tools/call path report the validation error.
            return await call_next(ctx)
        self._sweep()
        record = TaskRecord(uuid.uuid4().hex, self.ttl_ms, self.poll_interval_ms, status_message="Started.")
        # Stored before we answer, so tasks/get resolves as soon as the client has the id.
        self._tasks[record.task_id] = record
        record.runner = asyncio.create_task(self._run(record, fn, dict(params.arguments or {})))
        return {"resultType": "task", **record.wire()}

    async def _run(self, record: TaskRecord, fn: TaskFn, arguments: dict[str, Any]) -> None:
        def progress(message: str) -> None:
            record.update("working", message)

        try:
            value = await fn(**arguments, progress=progress)
        except asyncio.CancelledError:
            record.update("cancelled", "Cancelled by the client.")
            return
        except ToolInputError as exc:
            record.result = _tool_result(str(exc), is_error=True)
            record.update("completed", "Finished with a tool error.")
            return
        except Exception as exc:  # noqa: BLE001 - surfaced to the client as a failed task
            record.error = {"code": INTERNAL_ERROR, "message": f"{type(exc).__name__}: {exc}"}
            record.update("failed", "The tool raised an unexpected error.")
            return
        record.result = _tool_result(value)
        record.update("completed", "Done.")

    def _lookup(self, task_id: str) -> TaskRecord:
        self._sweep()
        record = self._tasks.get(task_id)
        if record is None:
            raise MCPError(INVALID_PARAMS, f"Unknown task: {task_id}")
        return record

    def _sweep(self) -> None:
        for task_id in [t for t, r in self._tasks.items() if r.expired()]:
            record = self._tasks.pop(task_id)
            if record.runner and not record.runner.done():
                record.runner.cancel()

    async def _get(self, ctx: Any, params: TaskIdParams) -> dict[str, Any]:
        return self._lookup(params.task_id).wire()

    async def _update(self, ctx: Any, params: TaskUpdateParams) -> dict[str, Any]:
        # No task here asks for input, so responses are acknowledged and ignored.
        self._lookup(params.task_id)
        return {}

    async def _cancel(self, ctx: Any, params: TaskIdParams) -> dict[str, Any]:
        record = self._lookup(params.task_id)
        if record.runner and not record.runner.done():
            record.runner.cancel()
        return {}
