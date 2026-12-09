# Test cases for economize-swarm

All cases below were evaluated by description read-through against `SKILL.md` and installed
sibling skills (`economize-calls`, `opus-playbook`, `choose-effort`, `setup-claude-advisor`,
`diagnose-usage`, `crash-test`). No live skill-triggering harness was executed (`reviewed-only`).

## Trigger & Near-Miss Suite (10 cases)

| # | Message | Expected skill | Expected mode or command | Pass condition | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | "Run an EGM Goldfish review on this auth PR without burning my Claude Pro window." | `economize-swarm` | Wave-1 slim EGM (`2–3` lenses) + light tier | Gates fan-out first, sends one shared context packet, and stops before Wave 2 on a blocker | reviewed-only (pass) |
| 2 | "Set up a token-lean Swarm to refactor these four independent modules." | `economize-swarm` | Bounded Swarm (`workspace: "share"`) | Pins fast/mid models per worker, enforces disjoint file scopes, runs Wave-1 checkpoint | reviewed-only (pass) |
| 3 | "Stop my spawned Goldfish reviewers from inheriting xhigh effort and eating credits." | `economize-swarm` | Anti-inheritance tiering | Drops parent effort or sets per-child overrides using `references/model-tiers.md` | reviewed-only (pass) |
| 4 | "Every time I spin up multi-agent reviews on a change, my quota vanishes before step two." | `economize-swarm` | Pre-spawn gate + Wave-1 circuit breaker | Diagnoses inherited effort + duplicate reads and applies the 4-step gate before next run | reviewed-only (pass) |
| 5 | "We have 7 reviewers about to scan the whole repo for this small config tweak—make it cheap." | `economize-swarm` | Step 1 single-agent downgrade | Blocks 7-lens EGM fan-out and keeps execution on 1 agent | reviewed-only (pass) |
| 6 | "Batch these 20 file reads in this single session so we use fewer tool calls." | `economize-calls` | Single-agent tool batching | `economize-swarm` does not claim it; routes to `economize-calls` | reviewed-only (pass) |
| 7 | "I just delegated a bug fix to Opus—check the diff and give me a Go/No-Go." | `opus-playbook` | 1-to-1 verification ladder | `economize-swarm` does not claim it; `opus-playbook` handles `worker_diff.py` & Go/No-Go | reviewed-only (pass) |
| 8 | "Edit my `~/.claude/settings.json` and agent files permanently so Haiku reads and Sonnet edits." | `setup-claude-advisor` | Config diff preview before write | `economize-swarm` hands off persistent file edits to `setup-claude-advisor` | reviewed-only (pass) |
| 9 | "Here is my `/usage` paste from yesterday—why did my Claude Code window drain so fast?" | `diagnose-usage` | Post-run `/usage` audit | `economize-swarm` does not claim past drain forensics; routes to `diagnose-usage` | reviewed-only (pass) |
| 10 | "Should I run Codex at High or Ultra for this single-agent migration?" | `choose-effort` | Single-task effort recommendation | `economize-swarm` defers single-task effort selection to `choose-effort` | reviewed-only (pass) |

## Boundary Pairs

| Message | Should trigger | Why |
| --- | --- | --- |
| "Keep our Swarm workers from burning tokens across these 5 files." | `economize-swarm` | Multi-agent Swarm fan-out gating, per-seat tiering, and Wave-1 checkpoints |
| "Make this single-agent grep and read loop use fewer calls." | `economize-calls` | Single-agent tool batching with no Swarm or EGM fan-out |
| "Optimize EGM so Wave 1 runs on Flash before escalating." | `economize-swarm` | Controls live Swarm/EGM execution and per-run model/effort pinning |
| "Persistently lock my `~/.claude/agents/` model tiers across sessions." | `setup-claude-advisor` | Audits and edits persistent Claude Code / Codex config files |
| "Run a 4-seat Pragmatist/Skeptic/Specialist/Contrarian council on this architecture." | `crash-test` | Runs a fixed 4-seat debate rather than gating/economizing Swarm/EGM |
| "Why did yesterday's agent run eat 60% of my quota? Here is `/usage`." | `diagnose-usage` | Post-mortem `/usage` analysis for work that already finished |
| "Gate our Swarm run, and permanently save the worker model tiers to `~/.claude`." | `economize-swarm` → `setup-claude-advisor` | Starts by gating/scoping the Swarm run, then hands off persistent config edits |

## Summary

- **Total cases:** 10 suite cases + 7 boundary-pair rows (all `reviewed-only`).
- **Executed by tooling:** `check_skill.py` (Gate A structural validator).
