---
title: "economize-swarm: Cut Swarm & EGM Token Burn (Claude, Codex)"
description: "Gate Swarm and EGM fan-out, pin lighter worker models, share one context packet, and stop Wave 2 on blockers across Claude Code, Codex, and Antigravity."
slug: economize-swarm
repo: https://github.com/arm-pz/economize-swarm
install: "npx skills add arm-pz/economize-swarm --skill economize-swarm"
tags: [agent-skills, claude-code, codex-cli, antigravity, multi-agent, subagents, token-optimization, quota-management]
---

# economize-swarm: Cut Multi-Agent & EGM Token Burn

An agent skill for Claude Code, Codex, and Antigravity that stops multi-agent swarms and multi-lens EGM (Goldfish) reviews from burning through your quota. Instead of letting spawned reviewers inherit frontier models and `xhigh` effort or re-read the entire repository independently, it enforces a four-step gate before and during every fan-out.

## What you can ask it

| Step / Mode | What it does |
| :--- | :--- |
| **1. Fan-out gate** | Scores parallelism, blast radius, and check cost; keeps low-stakes or shared-file work on a single agent (`0` spawns) |
| **2. Per-seat tiering** | Pins fast/light models and `low`/`medium` effort to scouts, workers, and Wave-1 lenses; reserves frontier models for synthesis (`references/model-tiers.md`) |
| **3. Shared packet + brief** | Extracts `file:line` slices once into a static prefix packet and enforces a bullet-only return schema (`references/egm-lens-tiers.md`) |
| **4. Wave-1 circuit breaker** | Runs 2–3 core lenses or pilot workers first, verifies served models and `/usage` delta, halts Wave 2 on blockers, and caps retries at 2 |

## Install

```bash
npx skills add arm-pz/economize-swarm --skill economize-swarm
```

Manual install options:
- **Claude Code:** Copy `economize-swarm/` into `~/.claude/skills/` or `.claude/skills/`.
- **Codex:** Copy `economize-swarm/` into `~/.codex/skills/`.
- **Antigravity / Agents:** Copy `economize-swarm/` into `~/.gemini/config/skills/` or `~/.agents/skills/`.
- **Claude app / web:** Upload `economize-swarm.zip` in Skills settings.

## Example

*[Slot reserved for a real before-and-after `/usage` trace from a live Swarm or EGM run; wait for an executed run rather than inventing sample numbers.]*

## Questions

**Does this edit my `~/.claude` or `.codex` configuration files?**
No. `economize-swarm` governs live Swarm and EGM runs. Persistent config file diffs belong to `setup-claude-advisor`.

**How is this different from `economize-calls`?**
`economize-calls` optimizes single-agent tool calls and prompt caching. `economize-swarm` governs multi-agent fan-out, worker model inheritance, shared context packets, and Wave-1 early stopping.

**Does it run a fixed 4-seat debate?**
No. Fixed 4-seat architecture debates belong to `crash-test`.

## Related

- `choose-effort` — recommends single-task effort levels and Codex Ultra mode
- `setup-claude-advisor` — configures persistent subagent and advisor model tiers
- `opus-playbook` — verifies 1-to-1 worker delegation diffs and calls Go/No-Go
- `diagnose-usage` — audits past `/usage` drains
- `economize-calls` — batches single-agent tool calls
- [Source on GitHub](https://github.com/arm-pz/economize-swarm)
