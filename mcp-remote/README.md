# Skillsmith remote MCP connector

Stateless, read-only Streamable HTTP MCP server for Skillsmith by Caffeinity. It sits next to the local Python server in [`../mcp`](../mcp) and is meant to run at `https://mcp.skillsmith.tech/mcp`.

The local `mcp/` server speaks the MCP Skills extension over stdio. This Worker publishes a plain tool surface that Claude and ChatGPT can call with no authentication.

## What it serves

| Route | Purpose |
| --- | --- |
| `POST /mcp` | MCP Streamable HTTP (`initialize`, `tools/list`, `tools/call`) |
| `GET /` | Human-readable server info, with links to docs, privacy, terms, and support |
| `GET /.well-known/openai-apps-challenge` | Plain-text OpenAI domain challenge from `OPENAI_APPS_CHALLENGE`. Returns 404 when unset |

Tools: `search_skills`, `get_skill`, `read_skill`, `list_workflows`, `get_workflow`, `get_install_command`, `list_mods`. Every tool is read-only. There is no `harness_inventory` tool and no open URL fetcher.

Catalog data comes from a bundled snapshot in `src/catalog.generated.json`, refreshed at the edge from:

- `https://skillsmith.tech/.well-known/agent-skills/index.json`
- `https://skillsmith.tech/llms.txt`

If those fetches fail, the Worker keeps answering from the snapshot. `read_skill` fetches `https://skillsmith.tech/raw/<skill>/<file>` only, after rejecting path traversal and other hosts.

Workflows are parsed from `plugins/workflow-router/skills/workflow-router/references/workflows.md` with the same heading and table rules as the Python server.

## Setup

```sh
cd mcp-remote
npm install
npm run build:catalog   # refresh the bundled snapshot
npm test
npm run typecheck
npx wrangler deploy --dry-run
```

Local server:

```sh
npx wrangler dev
```

Then point an MCP client at `http://localhost:8787/mcp`.

## Deploy

Do not deploy from this pull request. When you are ready:

1. Confirm the `skillsmith.tech` zone is on the Cloudflare account that will own the Worker.
2. From `mcp-remote/`, run `npx wrangler deploy`.
3. Wrangler attaches the custom domain `mcp.skillsmith.tech` from `wrangler.jsonc`.
4. Check `https://mcp.skillsmith.tech/` and `https://mcp.skillsmith.tech/mcp`.

`createMcpHandler` is configured with `allowedHostnames` for `mcp.skillsmith.tech`, plus localhost for `wrangler dev`.

Optional OpenAI challenge token, with no code change:

```sh
npx wrangler secret put OPENAI_APPS_CHALLENGE
```

## OpenAI plugin ZIP

See [`openai-plugin/README.md`](openai-plugin/README.md). `mcp.json` declares Streamable HTTP, the public URL, and `"auth": { "type": "none" }`.

## Privacy

The Worker does not store user queries or request bodies. It does not require sign-in.
