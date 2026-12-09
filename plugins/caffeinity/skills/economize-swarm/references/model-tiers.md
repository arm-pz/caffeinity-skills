# Model and Effort Tiers by Runtime

Open this file at Step 2 of `economize-swarm` when pinning explicit models and effort for Swarm
workers or EGM reviewers.

## 1. Antigravity (`invoke_subagent` and `swarm`)

| Role | `invoke_subagent` (`Model`) | `swarm` (`model` / `workspace`) | Notes |
| :--- | :--- | :--- | :--- |
| **Scout / Wave-1 Lens** | `flash_lite` or `flash` | Fast/light model, `workspace: "inherit"` | Read-only; never spawn with `inherit` when parent is frontier |
| **Scoped Editor / Worker** | `flash` or mid-tier | Mid-tier model, `workspace: "share"` | Require disjoint file lists before adding parallel writers |
| **Coordinator / Arbiter** | Parent session | Coordinator (frontier only for synthesis) | Writes shared context packet once; performs final Go/No-Go |

## 2. Claude Code

- **Stop effort inheritance:** Subagents inherit the session's effort level by default. Lower the
  parent session with `/effort medium` or `/effort low` before spawning a Swarm or Wave-1 EGM
  pass, then check `/usage` after Wave 1.
- **Persistent overrides:** If the same subagent roles repeatedly run on the wrong tier across
  sessions, hand off to `setup-claude-advisor` to lock `model:` in `~/.claude/agents/*.md` and
  `settings.json` after previewing a diff.

## 3. Codex (CLI / App)

- **Bounded orchestration:** Reserve **Ultra** or `xhigh` reasoning for single-agent or
  high-stakes synthesis. Pin lighter models or lower `/reasoning` (`low` / `medium`) for scouts
  and Wave-1 review subagents.
- **Verification:** Use `/subagents` and `/status` or `/usage` after Wave 1 to confirm no child
  agent ran at an unintended reasoning tier.

## 4. Cross-Provider Credit Conservation (Claude Pro / Codex / Kiro)

- Route **bulk read/search/Wave-1 linting** to the lowest-cost fast tier available in the active
  harness first.
- Never run duplicate parallel waves across providers on the same question; escalate across
  providers only when Wave 1 returns `UNCERTAIN` on a high-blast-radius decision.
