---
name: gemini-docs-mcp-setup
description: >-
  Use when someone wants a coding agent to stop writing outdated Gemini API code,
  or asks to set up, connect, install, verify or fix the Gemini Docs MCP server
  (geminiDocs, gemini-api-docs-mcp.dev) or the official Gemini Agent Skills
  (gemini-api-dev, gemini-live-api-dev, gemini-omni-flash-api, gemini-api-cli)
  in Claude Code, Cursor, Codex, VS Code Copilot or Antigravity: "my agent keeps
  using google-generativeai", "connect the Gemini docs MCP", "set up Gemini
  skills for Cursor". Detects the agent, connects the Docs MCP server and the
  matching official skill with the documented commands, offers short project
  rules, then verifies with a read-only checker and the docs' own test prompt.
  Asks before changing config. Never prints API keys. Not for writing the
  Gemini app code itself, auditing a whole agent harness (use harness-audit),
  or writing general AGENTS.md rules (use portable-harness).
version: 0.1.0
---

# gemini-docs-mcp-setup

Coding agents learn from training data with a cutoff date, so they often reach
for retired models or the old Gemini SDKs (`google-generativeai`,
`@google/generative-ai`). Google's fix, from item 31 of News from Google's
"70 of our most helpful tips and prompts of 2026", is to give the agent two
things together: the Gemini Docs MCP server, which lets it search and read the
live Gemini API docs, and the official Gemini Agent Skills, which load current
SDK patterns only when a Gemini task comes up. Google reports that in its April
2026 evaluations the combination reached a 96.3% pass rate and used 63% fewer
tokens per correct answer than plain prompting.

This skill walks through that setup for the agent in front of you, using only
the commands and config keys in Google's docs, and then checks that it worked.

Sources: News from Google ([post](https://x.com/NewsFromGoogle/status/2135763894199050439)),
Trey Nguyen's [Google blog post](https://blog.google/innovation-and-ai/technology/developers-tools/gemini-api-docsmcp-agent-skills/),
and the Gemini API docs pages [Coding agent setup](https://aistudio.google.com/docs/coding-agents)
and [Setup instructions for coding agents](https://aistudio.google.com/docs/agent-setup-prompt).
Restated in our own words. Unofficial; not affiliated with Google.

Helper: `python3 scripts/check_gemini_setup.py [project-dir]` (Python 3.9+,
standard library only). It reads config files and reports what is connected. It
never writes, never goes online, and never prints key values.

Open `references/setup-by-agent.md` for the exact command or config block for
each agent, and for the plugin install routes. Open
`references/verify-and-troubleshoot.md` for the status checks, the test prompts
and the fixes. Open `references/source-notes.md` only if someone asks where a
detail comes from or how current it is.

## Ground rules

- **Only documented steps.** Use the commands, file paths and keys in the references. If the user's agent is not covered by Google's coding-agent docs (Gemini CLI, for example), say so and point to that agent's own MCP and skills docs. Do not guess a config.
- **Ask before changing anything.** Show the exact command or the config diff first. Run an install or edit a config or rules file only after the user agrees. Reading and checking need no approval.
- **Keep existing config.** When adding to `mcp.json`, `config.toml`, `AGENTS.md` or similar, merge into what is there. Never replace a file that already has other servers or rules.
- **Never reveal keys.** Check whether `GEMINI_API_KEY` is set without printing it. Never echo, cat or log a key or a `.env` file. If no key exists, tell the user where to create one and let them set it.
- **Both pieces, unless the user wants one.** The MCP server gives live docs; the skill gives current patterns. Set up both by default, and say which one is missing if the user only wants one.
- **Current SDK.** The goal is code on `google-genai` (Python) or `@google/genai` (TypeScript/JavaScript), with the Interactions API for new apps unless a feature needs `generateContent`.

## Inputs

1. **Which agent**: Claude Code, Cursor, OpenAI Codex, VS Code (Copilot), Antigravity, or something else. If not said, look for clues (`.claude/`, `.cursor/`, `.codex/`, `.vscode/`, or which CLI is on PATH) and confirm.
2. **Scope**: this project only, or global for every project. Default to the project when the agent supports project config, and say so.
3. **What the project builds**: general Gemini API work (`gemini-api-dev`), real-time voice or video (`gemini-live-api-dev`), video generation (`gemini-omni-flash-api`), or shell and CI use of the `gemini-api` CLI (`gemini-api-cli`). Default to `gemini-api-dev`.

## Procedure

1. **See what is already there.** Run `python3 scripts/check_gemini_setup.py <project-dir>`. Note whether the Docs MCP server and an official skill are already connected, and skip steps that are done.
2. **Pick the route for the agent.**
   - Antigravity: the Gemini API plugin installs the MCP server and the official skills together (`agy plugin install https://github.com/google-gemini/gemini-skills`, or Settings > Customizations > Build with Google Plugins > Gemini API).
   - Claude Code, Cursor, Codex, VS Code: connect the MCP server with that agent's documented command or config file, then install the skill with `npx skills add google-gemini/gemini-skills --skill <skill-name>`. Add `--global` for a global install.
   - Anything else: the quick setup `npx add-mcp "https://gemini-api-docs-mcp.dev"` configures detected agents automatically. If that does not fit, stop and point to the agent's own docs.
   Exact commands and config blocks: `references/setup-by-agent.md`.
3. **Show the plan and ask.** List each command or file change, say whether it is project or global, and wait for a yes.
4. **Connect the Docs MCP server** (`https://gemini-api-docs-mcp.dev`, registered as `geminiDocs`). Merge with existing servers.
5. **Install the official skill** chosen in Inputs. If the agent ignores a global skill later, install it in the project root without `--global`.
6. **Offer project rules.** Ask whether to add the short Gemini API guidelines to `AGENTS.md` (or `.cursorrules` / `CLAUDE.md`) in the project root. Add them only after a yes, appended to any existing content. The text is in `references/setup-by-agent.md`.
7. **Check the key, quietly.** Report only "GEMINI_API_KEY is set" or "not set". If not set, point to https://aistudio.google.com/apikey and let the user set it.
8. **Verify.** Re-run the checker. Then ask the user to restart the editor or terminal session, because most agents load MCP servers and skills only at start. Give them the status check for their agent and the docs' test prompt (`references/verify-and-troubleshoot.md`). A working setup calls `gemini_search_docs` and writes code with `client.interactions.create` on the current SDK.
9. **Troubleshoot** anything that failed with the fixes in `references/verify-and-troubleshoot.md`, then check again.
10. **Report** in the shape below.

## Output shape

```
Agent: <agent> (<project | global>)
Already in place: <what the first check found>
Plan: <commands / file changes, approved: yes/no>
Docs MCP (geminiDocs): <connected | not connected | skipped>
Skill: <skill name and where installed | skipped>
Project rules: <added | declined | not asked>
GEMINI_API_KEY: <set | not set>   (value never shown)
Verify: <checker result> + <what to run after restart>
Next: <restart, test prompt, or fix>
```

## Checklist before finishing

- Every command and config key came from the references, or the gap was stated.
- The user approved each change, and existing config was merged, not replaced.
- No key value or `.env` content was printed.
- The checker ran before and after, and the user was told to restart and run the test prompt.
- Anything unverified (an agent Google's docs do not cover) is named as unverified.
