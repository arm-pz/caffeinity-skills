# Source notes

Read on 25 Dec 2026.

## Where the idea comes from

- News from Google, "70 of our most helpful tips and prompts of 2026": https://x.com/NewsFromGoogle/status/2135763894199050439
  Item 31: "Improve coding agents' performance with Gemini Docs Model Context Protocol (MCP) and Agent Skills." It says agents can write outdated Gemini API code because of training cutoffs, that the Gemini Docs MCP server connects a coding agent to live Gemini API docs, and that Gemini Agent Skills add best-practice instructions for current SDK patterns. It reports that in Google's April 2026 evaluations, MCP and Skills together reached a 96.3% pass rate with 63% fewer tokens per correct answer than vanilla prompting.
- Trey Nguyen (Product Manager, Google DeepMind), "Improve coding agents' performance with Gemini API Docs MCP and Agent Skills", 1 Apr 2026: https://blog.google/innovation-and-ai/technology/developers-tools/gemini-api-docsmcp-agent-skills/
  Same two tools and the same evaluation numbers. Links setup to the coding-agents docs.

## Where the setup details come from

| Detail in this skill | Source |
| --- | --- |
| MCP URL `https://gemini-api-docs-mcp.dev`, tools `gemini_search_docs` and `gemini_get_doc`, name `geminiDocs` | https://aistudio.google.com/docs/coding-agents.md |
| `npx add-mcp "https://gemini-api-docs-mcp.dev"` | same, and https://aistudio.google.com/docs/agent-setup-prompt.md |
| Claude Code, Cursor, Codex, VS Code MCP config | same two pages |
| Antigravity plugin install (UI path and `agy plugin install ...`) | same two pages |
| Skill names and `npx skills add google-gemini/gemini-skills --skill ...` commands, Context7 command | coding-agents page, https://aistudio.google.com/learn/gemini-api-skills |
| `gemini-api-dev` also distributed as `gemini-interactions-api` | skills guide |
| Plugin routes for Claude Code, Cursor and Codex | https://github.com/google-gemini/gemini-skills (README) |
| SDK install commands, key check without printing, asking before editing rules, rules text | agent-setup-prompt page |
| Status checks, restart advice, global skill conflict fix, rules-in-root fix, MCP test prompt | coding-agents page, verify and troubleshoot |
| Skills test prompt and the legacy-import warning sign | skills guide, "Testing your agent" |
| Claude Code stores MCP config in `.mcp.json` and `~/.claude.json` (used by the checker only) | https://code.claude.com/docs/en/mcp |

## Gaps and caveats

- **Gemini CLI** is not listed on Google's coding-agent setup pages, so this skill gives no Gemini CLI config. The Gemini CLI docs (https://geminicli.com/docs/cli/skills/) say Gemini CLI was replaced by Antigravity CLI on 18 June 2026 for unpaid tier and Google One users.
- The evaluation numbers are Google's own, reported in April 2026. They were not re-run here.
- The checker reads files on disk. It cannot see a plugin-provided MCP server that is stored elsewhere, and it does not contact the MCP server.
- Commands and paths can change. If a documented command fails, check the live docs page before trying a variation.

This skill is unofficial and not affiliated with Google.
