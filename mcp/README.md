# skillsmith MCP server

This server publishes the skillsmith.tech skills over MCP. Any client that supports the MCP Skills extension can find and load them without cloning a repo. It also runs one workflow step in the background: the harness-audit inventory.

It serves every skill in `../plugins/caffeinity/skills`, the same bundle the `caffeinity` plugin ships. When the bundle changes, the server changes with it.

## What it implements

| Spec | What the server does |
| - | - |
| Skills extension (`io.modelcontextprotocol/skills`, SEP-2640) | Exposes each skill file as a `skill://<skill>/<file>` resource. Implements `skills/list` (paginated, 50 per page) and `skills/get`. Every entry includes the verbatim frontmatter and a complete `{uri, digest, size}` manifest, so hosts can verify what they load. |
| Tasks extension (`io.modelcontextprotocol/tasks`) | `harness_inventory` returns a task handle when the calling client declares tasks. The client then polls `tasks/get`. `tasks/cancel` stops the work. Clients that don't declare tasks get an ordinary synchronous result from the same tool. |
| Server instructions | Point the model at `skill://workflow-router/SKILL.md` for routing and at `skill://harness-audit/SKILL.md` for setup audits. |

The server skips skills whose `name` doesn't match their folder, or that go over the spec's limits (512 files or 16 MiB), and logs a warning for each.

## Run it

Python 3.11+.

```sh
pip install -e ./mcp            # editable, so the server reads this repo's skills folder
skillsmith-mcp                  # stdio
skillsmith-mcp --transport streamable-http --port 8000
```

Add it to Claude Code:

```sh
claude mcp add skillsmith -- skillsmith-mcp
```

To serve a different folder, use `--skills-dir PATH` or set `SKILLSMITH_SKILLS_DIR`.

## harness_inventory

Arguments: `project_root` (required), `include_user` (default false, also reads `~/.claude`), `mine_sessions` (default true, reads this project's Claude Code session logs).

It runs the harness-audit skill's own `inventory.py` and `mine_sessions.py` and returns their JSON. The six checks and the report stay with the model, as the skill describes. The tool is read-only and reads only the machine the server runs on, so it is meant for local stdio use. A hosted copy of the server should leave it off or point it at nothing private.

## Test

```sh
pip install -e "./mcp[test]"
pytest mcp/tests
```

The tests run both the in-process client and the real stdio server. They cover discovery, digests against file bytes, frontmatter identity, pagination over the full bundle, task create/poll/complete, tool errors, cancellation, and a legacy client.

## Not yet

- `resources/directory/read` (the `directoryRead` setting). Hosts can list a skill's files from its manifest without it.
- Elicitation. The release-gate and spec-first sign-off steps are the obvious next uses.
- A hosted endpoint, so the server can be added as a connector in Claude on the web and mobile.
