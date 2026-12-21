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

## One server per workflow

Each skill a host lists costs context in every session, because the host loads every name and description up front, even before any skill is used. The full catalog is about 14,000 tokens of descriptions. A single workflow is between about 200 and 2,400. So each skillsmith.tech workflow is its own server, built from the same code:

```sh
skillsmith-mcp --list-workflows                # each workflow, its skills and listing cost
claude mcp add skillsmith-launch-safely -- skillsmith-mcp --workflow launch-safely
claude mcp add skillsmith-land-a-job -- skillsmith-mcp --workflow 5
```

| # | Workflow | Skills | ~Tokens listed per session |
| - | - | - | - |
| 1 | build-a-skill | 6 | 1,155 |
| 2 | get-found | 6 | 1,181 |
| 3 | launch-safely | 6 | 1,313 |
| 4 | grow-search-traffic | 13 | 2,357 |
| 5 | land-a-job | 4 | 959 |
| 6 | decision-memo | 5 | 1,030 |
| 7 | learn-any-topic | 3 | 588 |
| 8 | run-cold-outbound | 3 | 558 |
| 9 | launch-a-product | 6 | 1,188 |
| 10 | maintain-skills | 5 | 1,057 |
| 11 | audit-agent-skills | 1 | 221 |
| 12 | set-up-a-coding-agent | 7 | 1,255 |
| | full catalog (no `--workflow`) | 71 | 14,195 |

Token counts are estimated at about four characters per token.

The workflows come from workflow-router's `references/workflows.md` in the bundle, so a new workflow there gets its own server with no code change. A workflow server serves:

- the skills its steps name, in step order;
- the bundled skills its notes name;
- nothing else.

Its instructions list the steps as `skill://` URIs. `harness_inventory`, and with it the tasks extension, appears only on servers whose workflow includes harness-audit (set-up-a-coding-agent). You can also set `SKILLSMITH_WORKFLOW` instead of passing `--workflow`.

## harness_inventory

Arguments: `project_root` (required), `include_user` (default false, also reads `~/.claude`), `mine_sessions` (default true, reads this project's Claude Code session logs).

It runs the harness-audit skill's own `inventory.py` and `mine_sessions.py` and returns their JSON. The six checks and the report stay with the model, as the skill describes. The tool is read-only and reads only the machine the server runs on, so it is meant for local stdio use. A hosted copy of the server should leave it off or point it at nothing private.

## Test

```sh
pip install -e "./mcp[test]"
pytest mcp/tests
```

The tests run both the in-process client and the real stdio server. They cover every workflow server, discovery, digests against file bytes, frontmatter identity, pagination over the full bundle, task create/poll/complete, tool errors, cancellation, and a legacy client.

## Not yet

- `resources/directory/read` (the `directoryRead` setting). Hosts can list a skill's files from its manifest without it.
- Elicitation. The release-gate and spec-first sign-off steps are the obvious next uses.
- A hosted endpoint for this Python server. The stateless remote connector lives in [`../mcp-remote`](../mcp-remote) and is meant for `https://mcp.skillsmith.tech/mcp`.
