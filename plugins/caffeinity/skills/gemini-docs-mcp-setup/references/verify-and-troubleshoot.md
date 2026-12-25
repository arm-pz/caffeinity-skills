# Verify and troubleshoot

From https://aistudio.google.com/docs/coding-agents#verification-troubleshooting and
https://aistudio.google.com/learn/gemini-api-skills#testing-your-agent.

## 1. Read-only checker

```bash
python3 scripts/check_gemini_setup.py [project-dir]
python3 scripts/check_gemini_setup.py [project-dir] --json
```

It looks in the project and the home directory for the Docs MCP URL in the config
files Google documents (Cursor `mcp.json`, project `.mcp.json`, VS Code
`.vscode/mcp.json`, Codex `config.toml`, Claude Code `~/.claude.json`), for
official Gemini skill folders in the usual skills directories, and for Gemini
guidelines in `AGENTS.md`, `CLAUDE.md` or `.cursorrules`. It also says whether
`GEMINI_API_KEY` is set, never its value.

Exit codes: 0 when both the Docs MCP server and an official skill are found, 1
when either is missing, 2 on a usage error. A miss does not prove the setup is
broken: plugin installs and agents that store config elsewhere may not show up.
Confirm with the agent's own status check.

## 2. Restart

Most agents load MCP servers and skills only when they start. Restart the editor
(Cursor, VS Code) or the terminal session (Claude Code, Codex) after installing.

## 3. Status checks

| Agent | MCP server | Skills |
| --- | --- | --- |
| Claude Code | `/mcp` | `/skills` |
| Cursor | Settings > Features > MCP | Settings > Rules |
| OpenAI Codex | `codex mcp list` | `.codex/skills/` or `~/.codex/skills/` |
| Antigravity | Customizations > Connections | Customizations > Rules, or `/skills list` |
| VS Code (Copilot) | Extensions > MCP, or the Output panel | Select Tools in Copilot Chat |

## 4. Test prompts

MCP server connected? Ask the agent:

```text
Look up the request schema for the Gemini Interactions API in the documentation.
```

A configured agent uses `gemini_search_docs` on the `geminiDocs` server and writes code with `client.interactions.create` on `google-genai` or `@google/genai`.

Skill active? Ask the agent:

```text
Write a minimal starter script that uses the Interactions API.
```

With `gemini-api-dev` active, the agent imports the current SDK and calls `client.interactions.create()` with a current model. If it imports `google.generativeai` or calls `model.generate_content()` instead, the skill is probably not active.

## 5. Fixes

| Symptom | Fix |
| --- | --- |
| Skill or MCP server not detected | Restart the editor or terminal session. |
| Agent ignores a globally installed skill | Install it in the project root without `--global`: `npx skills add google-gemini/gemini-skills --skill gemini-api-dev` |
| Rules ignored | Make sure `AGENTS.md`, `.cursorrules` or `CLAUDE.md` is in the project root. |
| Agent still writes legacy SDK code after both are installed | Check the status table, re-run the checker, and offer the project rules so every session starts with the current-SDK guidance. |
| No MCP support in this agent | Use the machine-readable docs: `https://aistudio.google.com/llms.txt`, or add `.md` to a docs URL. The skill falls back to `llms.txt` on its own. |
