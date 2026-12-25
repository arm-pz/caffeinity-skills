# Setup by agent

Every command, path and key below is copied from Google's official pages, checked
on 25 Dec 2026:

- Coding agent setup & developer resources: https://aistudio.google.com/docs/coding-agents (Markdown: https://aistudio.google.com/docs/coding-agents.md)
- Setup instructions for coding agents: https://aistudio.google.com/docs/agent-setup-prompt.md
- Using Gemini API skills with coding agents: https://aistudio.google.com/learn/gemini-api-skills
- Gemini skills repository README: https://github.com/google-gemini/gemini-skills

Show the change and get a yes before running or editing anything. When a config
file already exists, merge the new entry into it.

## The pieces

| Piece | What it does |
| --- | --- |
| Gemini Docs MCP server, `https://gemini-api-docs-mcp.dev` | Live docs access. `gemini_search_docs` searches the Gemini API docs; `gemini_get_doc` reads one page in full Markdown. Registered under the name `geminiDocs`. |
| Gemini Agent Skills, `google-gemini/gemini-skills` | Current SDK patterns and model names, loaded only when a Gemini task comes up. Without the MCP server, the skill falls back to `https://aistudio.google.com/llms.txt`. |
| Gemini API plugin (Antigravity) | Bundles the Docs MCP server and the official skills in one install. |
| Machine-readable docs | `.md` on any docs URL, `Accept: text/markdown`, `https://aistudio.google.com/llms.txt`, `https://aistudio.google.com/llms-full.txt`. Useful when the MCP server is not available. |

## Quick setup (auto-detects agents)

```bash
npx add-mcp "https://gemini-api-docs-mcp.dev"
```

Run it in the terminal or the project root. It configures the coding agents it detects.

## Connect the Docs MCP server, by agent

**Claude Code**

```bash
claude mcp add --transport http geminiDocs https://gemini-api-docs-mcp.dev
```

**Cursor**: add to `~/.cursor/mcp.json` (global) or `.cursor/mcp.json` (project):

```json
{
  "mcpServers": {
    "geminiDocs": {
      "url": "https://gemini-api-docs-mcp.dev"
    }
  }
}
```

**OpenAI Codex**

```bash
codex mcp add geminiDocs --url https://gemini-api-docs-mcp.dev
```

Or add to `~/.codex/config.toml`:

```toml
[mcp_servers.geminiDocs]
url = "https://gemini-api-docs-mcp.dev"
```

**VS Code (Copilot)**: add to `.vscode/mcp.json` in the workspace:

```json
{
  "servers": {
    "geminiDocs": {
      "type": "http",
      "url": "https://gemini-api-docs-mcp.dev"
    }
  }
}
```

**Antigravity**: install the Gemini API plugin, which brings the MCP server and the skills together.

- UI: Settings > Customizations > Build with Google Plugins, then download Gemini API.
- CLI:

```bash
agy plugin install https://github.com/google-gemini/gemini-skills
```

The plugin bundles `gemini-api-dev`, `gemini-api-cli`, `gemini-live-api-dev`, `gemini-omni-flash-api` and `genie-4-live-world`.

**Gemini CLI and other agents**: Google's coding-agent pages do not give a Gemini CLI configuration for the Docs MCP server. Do not invent one. Point the user to Gemini CLI's own MCP docs (https://geminicli.com/docs/tools/mcp-server/), or use Antigravity, which Google's Gemini CLI docs say replaced Gemini CLI for unpaid tier and Google One users on 18 June 2026.

## Install the official skills

List what the repository offers:

```bash
npx skills add google-gemini/gemini-skills --list
```

Install one skill:

```bash
# global, every project
npx skills add google-gemini/gemini-skills --skill gemini-api-dev --global

# this project only (run in the project root)
npx skills add google-gemini/gemini-skills --skill gemini-api-dev
```

Context7 alternative:

```bash
npx ctx7 skills install /google-gemini/gemini-skills gemini-api-dev
```

| Skill | Use it for |
| --- | --- |
| `gemini-api-dev` | Default. Interactions API and the current SDKs (`google-genai` for Python, `@google/genai` for TypeScript): text, chat, streaming, structured output, function calling, images, TTS, multimodal input, migrating legacy `generateContent` or `google-generativeai` code. |
| `gemini-live-api-dev` | Real-time audio and video streaming with the Live API. |
| `gemini-omni-flash-api` | Video generation and editing with Gemini Omni Flash; ships helper scripts. |
| `gemini-api-cli` | Running the `gemini-api` CLI from local agents with shell access and CI. Not for AI Studio Build. Offline option: `gemini-api install-skill --agent antigravity --global`. |

The skills guide notes that `gemini-api-dev` is also distributed as `gemini-interactions-api`.

Plugin routes from the gemini-skills README, for agents that install skills as plugins:

```text
Claude Code:  /plugin marketplace add google-gemini/gemini-skills
              /plugin install gemini-skills@gemini-skills
Cursor:       /add-plugin google-gemini/gemini-skills
Codex:        codex plugin marketplace add https://github.com/google-gemini/gemini-skills
              codex plugin add gemini-skills@gemini-skills
```

Google AI Studio Build already has the SDK skills installed, so nothing is needed there.

Remote managed agents can mount the repository into their workspace (`environment.sources` with `"type": "repository"`, `"source": "https://github.com/google-gemini/gemini-skills"`, `"target": ".agents"`). See the skills guide for the full example.

## SDK and API key (from the setup prompt)

Only if the project needs the SDK installed:

```bash
pip install google-genai        # Python
npm install @google/genai       # TypeScript / JavaScript
```

Never install or import `google-generativeai` or `@google/generative-ai`.

Check the key without printing it:

```bash
if [ -n "$GEMINI_API_KEY" ]; then echo "GEMINI_API_KEY is set"; else echo "GEMINI_API_KEY is not set"; fi
```

If it is not set, ask the developer to create a key at https://aistudio.google.com/apikey and set it in their environment or a `.env` file. Do not set or paste it for them.

## Project rules (optional, ask first)

Ask: "Would you like me to add Gemini API coding guidelines to your AGENTS.md (or .cursorrules / CLAUDE.md) file?" Add only after a yes, in the project root, appended to existing content. Text from the setup prompt:

```markdown
# Gemini API Guidelines

- Before writing Gemini API code, check the `geminiDocs` MCP server (`gemini_search_docs` / `gemini_get_doc`).
- For direct documentation lookups, use https://aistudio.google.com/llms.txt as a documentation reference index, or append `.md` to any doc page URL (for example, https://aistudio.google.com/docs/models.md).
- Always use the current Google GenAI SDK (`google-genai` for Python, `@google/genai` for TypeScript/JavaScript). Never use legacy SDKs (`google-generativeai` or `@google/generative-ai`).
- Use the Interactions API (`client.interactions.create`) for new applications unless a specific feature requires `generateContent`.
- Use current recommended models (https://aistudio.google.com/docs/models.md) and avoid deprecated models.
```
