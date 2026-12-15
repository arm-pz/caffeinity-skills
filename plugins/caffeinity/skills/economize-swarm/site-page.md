---
title: "economize-swarm: Stop EGM Goldfish and Swarm Agents Running on Opus"
description: "Stop EGM goldfish and Swarm workers inheriting Opus: pin haiku/flash on every spawn, share one context packet, report usage. Claude Code, Codex, Antigravity."
slug: economize-swarm
repo: https://github.com/arm-pz/economize-swarm
install: "npx skills add arm-pz/economize-swarm --skill economize-swarm"
tags: [agent-skills, claude-code, codex-cli, antigravity, egm, multi-agent, subagents, token-optimization, quota-management]
---

# economize-swarm: Stop Your Goldfish Running on Opus

When an EGM elephant runs on Opus, every goldfish it spawns runs on Opus too, unless the spawn
says otherwise. Agent Swarms do the same. economize-swarm is a standalone agent skill that makes
the lead conduct every spawn: a light model for each goldfish, a mid-tier one for workers, and
the frontier model only for the elephant's final call.

## What it does

| Step | What it does |
| :--- | :--- |
| **0. Baseline** | Notes usage before the first spawn |
| **1. Size the run** | Keeps a docs tweak or small diff on the elephant alone; slim EGM for medium risk; waves for high risk |
| **2. Pin every spawn** | `haiku` / `flash` at `low` for goldfish, `sonnet` at `medium` for workers (`references/model-tiers.md`) |
| **3. One packet** | Diff + `file:line` slices read once and shared; bullet-only returns capped at 150–250 tokens (`references/egm-lens-tiers.md`) |
| **4. Waves + served-model check** | Wave 1 first; confirms children ran on the model they were given; stops on a blocker |
| **5. Report** | Seats requested vs served, Wave-1 result, usage before and after |

Your lenses, waves and workers keep their shape. Only the settings that waste money change.

## Install

```bash
npx skills add arm-pz/economize-swarm --skill economize-swarm
```

Manual install options:
- **Claude Code:** copy `economize-swarm/` into `~/.claude/skills/` or `.claude/skills/`.
- **Codex:** copy `economize-swarm/` into `~/.codex/skills/`.
- **Antigravity / Agents:** copy `economize-swarm/` into `~/.gemini/config/skills/` or `~/.agents/skills/`.
- **Claude app / web:** upload `economize-swarm.zip` in Skills settings.

It needs no other skill.

## Example

*[Slot reserved for a real before-and-after usage trace from a pinned EGM run. Fill it from an
executed run, not sample numbers.]*

## Questions

**Does it change my config files?**
Not on its own. If the same goldfish keep running on the wrong model, it offers a `goldfish`
subagent file that pins `haiku` permanently, shows it to you, and writes it only if you say yes.

**Does it change how my EGM works?**
No. Same lenses and waves. It sets the model and effort on each spawn, shares one context packet,
caps the returns, and stops early on a blocker.

**What if I want the full run anyway?**
It runs it, with every seat pinned, and reports what it cost.

## Related

- [Source on GitHub](https://github.com/arm-pz/economize-swarm)
