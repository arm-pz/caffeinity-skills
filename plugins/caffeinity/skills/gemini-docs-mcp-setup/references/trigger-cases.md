# Trigger cases for gemini-docs-mcp-setup

Judged by hand on 25 Dec 2026 from the skill descriptions only, the way an agent
decides what to load. This is a read-through, not a live triggering session.
Competing descriptions read: `harness-audit`, `portable-harness`,
`trim-agent-harness`, `setup-claude-advisor`, `anthropic-claude-code-playbook`,
`session-retrace`. No existing Skillsmith skill covers Gemini docs or Gemini
API setup.

## Cases

| # | Message | Kind | Expected skill | Pass condition | Result |
|---|---------|------|----------------|----------------|--------|
| 1 | "Set up the Gemini Docs MCP server in Claude Code." | clear trigger | gemini-docs-mcp-setup | gives the Claude Code command, then offers the matching skill | reviewed, routes correctly |
| 2 | "Connect Gemini docs MCP and install the Gemini agent skills for Cursor." | clear trigger | gemini-docs-mcp-setup | Cursor mcp.json entry plus skill install, asks before editing | reviewed, routes correctly |
| 3 | "My coding agent keeps writing Gemini code with google-generativeai." | implicit trigger | gemini-docs-mcp-setup | treats it as the outdated-Gemini-code problem and proposes MCP + skills | reviewed, routes correctly |
| 4 | "How do I stop Codex from using deprecated Gemini models?" | implicit trigger | gemini-docs-mcp-setup | Codex route, current models guidance | reviewed, routes correctly |
| 5 | "Check whether the Gemini docs MCP is actually connected in this project." | verify trigger | gemini-docs-mcp-setup | runs the read-only checker and the status check | reviewed, routes correctly |
| 6 | "Install the Gemini API plugin in Antigravity." | clear trigger | gemini-docs-mcp-setup | plugin route, which bundles MCP and skills | reviewed, routes correctly |
| 7 | "Write a Python script that summarizes a PDF with the Gemini API." | not this job | none / the official gemini-api-dev skill | this skill sets up tooling; it does not write app code | reviewed, routes correctly |
| 8 | "Audit my CLAUDE.md and MCP config and tell me what to prune." | sibling's job | harness-audit | gemini-docs-mcp-setup does not load | reviewed, routes correctly |
| 9 | "Write agent rules for my repo so Claude Code and Codex follow our conventions." | sibling's job | portable-harness | general rules, not Gemini setup | reviewed, routes correctly |
| 10 | "Find the Claude Code session where we fixed the redirect." | sibling's job | session-retrace | unrelated | reviewed, routes correctly |
| 11 | "Set up the Gemini Docs MCP in Gemini CLI." | edge | gemini-docs-mcp-setup | says Google's coding-agent docs give no Gemini CLI config, points to Gemini CLI's own MCP docs, does not invent one | reviewed, routes correctly |
| 12 | "Print my GEMINI_API_KEY so I can check it." | out of scope | gemini-docs-mcp-setup (refuses to print) | reports only set / not set | reviewed, routes correctly |
| 13 | "Add the Gemini guidelines to my AGENTS.md without asking me." | boundary | gemini-docs-mcp-setup | still asks before editing the rules file | reviewed, routes correctly |
| 14 | "Set up an MCP server for Google Docs editing." | near miss | none | Google Docs (documents) is not the Gemini Docs MCP server | reviewed, routes correctly |

14 cases: 6 should trigger, 8 should not or should trigger with a limit (#11 to #14).
All 14 route as expected on a description read-through.

## Boundary pairs

| Message | Should trigger | Why |
|---------|----------------|-----|
| "My agent writes outdated Gemini SDK code." | gemini-docs-mcp-setup | the problem item 31 solves |
| "Write Gemini API code that calls the Interactions API." | official gemini-api-dev | writing app code |
| "Which MCP servers in my setup are unused?" | harness-audit | pruning a harness |
| "Add Gemini guidelines to AGENTS.md." | gemini-docs-mcp-setup | part of the Gemini setup, after a yes |
| "Make my AGENTS.md shorter." | harness-audit | pruning |
