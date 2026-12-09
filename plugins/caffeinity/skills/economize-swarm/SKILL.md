---
name: economize-swarm
version: 0.1.0
description: >-
  Cuts token and quota burn in EGM (multi-lens Goldfish) reviews and multi-agent Swarm runs
  before and during execution. Gates whether to fan out at all, pins lighter models and effort
  per worker or lens instead of inheriting the lead model, replaces repeated repo reads with one
  shared context packet and capped bullet returns, and runs fail-fast Wave-1 checkpoints. Use
  whenever the user asks to run EGM or a Swarm on a tight quota, stop subagents or Goldfish
  reviewers from eating credits or inheriting xhigh effort, or optimize multi-agent token usage.
  Not for single-agent tool batching (use economize-calls), 1-to-1 delegation and diff checks
  (use opus-playbook), single-task effort levels (use choose-effort), persistent config file
  edits (use setup-claude-advisor), post-run usage drain audits (use diagnose-usage), or running
  a 4-seat debate (use crash-test).
---

# economize-swarm

Keep multi-agent reviews and Swarms from burning quota on redundant reads, inherited `xhigh`
effort, and unnecessary workers. Every run passes four sequential gates; stop at the first gate
that says single-agent or halt.

## Ground rules

- **Break inheritance before spawning.** Never let mechanical workers or Wave-1 lenses inherit a
  frontier lead model or `xhigh` effort. Pin explicit per-seat overrides, or drop the parent
  session effort first if the runtime forces inheritance.
- **Read once, slice for everyone.** The lead extracts exact `file:line` snippets or diffs once
  into a static shared prefix. Workers do not explore outside assigned slices.
- **Fail fast in waves.** Run Wave 1 with the minimum seats needed to catch blockers. Halt
  remaining lenses or workers on the first blocking defect or unexpected quota spike.
- **Cap return prose.** Require structured bullets only (`status | file:line | blocker? | fix`);
  reject restatements of the prompt or unchanged code.
- **Respect sibling owners.** Leave persistent config writes to `setup-claude-advisor`, 1-to-1 diff
  verification to `opus-playbook`, and post-run `/usage` forensics to `diagnose-usage`.

## Workflow

Run these four steps in order before scaling any EGM or Swarm job:

### 1. Gate fan-out before spawning

Score three conditions before creating any worker or review lens:
- **Parallelism:** Tasks target disjoint files or genuinely independent questions.
- **Blast radius:** Change is irreversible, security-sensitive, cross-module, or release-gating.
- **Check cost:** Reviewing a worker's output is faster than doing the work once yourself.

| Score | Execution tier | Fan-out cap |
| :--- | :--- | :--- |
| Low blast radius OR shared files | Single agent (`low`/`medium`) | `0` Swarm workers, `0` EGM lenses |
| Medium blast radius, independent | Slim EGM or Bounded Swarm | `2–3` Wave-1 lenses, or `<= 3` workers |
| High blast radius, truly parallel | Progressive Full EGM / Swarm | Wave 1 (`2` lenses or pilot workers) before Wave 2 |

If the score lands on single agent, stop here and execute directly (applying `economize-calls` for
batched reads).

### 2. Pin models and effort per role

Assign explicit model and effort tiers by seat instead of inheriting defaults. Open
`references/model-tiers.md` when mapping roles to Antigravity (`swarm` / `invoke_subagent`),
Claude Code, or Codex controls.

| Seat | Tier | Effort | Allowed work |
| :--- | :--- | :--- | :--- |
| **Scouts / Readers / Wave-1 EGM Lenses** | Fast / light (`flash`, `flash_lite`, `haiku`, `mini`) | `low` | Read shared packet, find defects, list `file:line` hits |
| **Scoped Swarm Workers** | Mid-tier (`sonnet`, standard worker) | `medium` | Edit disjoint assigned files, run targeted tests |
| **Lead Conductor / Final Arbiter** | Frontier (`pro`, `opus`) | `high` | Build shared packet, resolve conflicts, call Go/No-Go |

If the runtime forces subagents to inherit session effort (for example, default Claude Code
subagent inheritance), drop the parent session to `medium` or `low` before spawning, and raise
it back only for final synthesis if needed.

### 3. Send one shared packet and capped brief

Build one static **Context Packet** first (exact `file:line` slices, git diff, invariants, and test
commands) and place it at the top of every worker/lens prompt so shared prefixes stay cacheable.

Wrap each spawn in a bounded brief (`Goal`, `Context Packet`, `Done When`, `Disjoint Boundaries`,
`Stop Rule`, `Return Schema`). Open `references/egm-lens-tiers.md` when setting up EGM/Goldfish
waves, early-exit triggers, and the compact bullet-only return schema.

- Require disjoint file ownership for any parallel editors (`workspace: "share"` or isolated
  worktrees when editing concurrently).
- Set a hard output cap per seat (150–250 tokens max, bullets only, zero prompt restatement).

### 4. Execute in waves and checkpoint usage

1. **Run Wave 1 first:** Launch only the 2 highest-signal EGM lenses (Correctness/Tests and
   Security/Blast-Radius) or 1–2 pilot Swarm workers (~20% scope).
2. **Apply the circuit breaker:** If Wave 1 hits a `NO-GO` blocker, **halt Wave 2 immediately** and
   fix the flaw before paying for additional lenses or workers.
3. **Verify served models and burn:** Confirm each finished Wave-1 child actually ran on its
   pinned light/mid model (not a silent frontier fallback) and check `/usage` or credit delta
   before releasing Wave 2.
4. **Enforce the 2-return cap:** If a worker misses `Done When` twice, stop retrying—have the lead
   take over or re-scope.

## Record

Include this 5-line audit summary whenever an EGM or Swarm run finishes or halts early:

```text
Tier:        Single | Slim EGM | Bounded Swarm | Progressive Full
Seats:       <role: requested_model (served_model) @ effort>
Shared:      <packet source / disjoint scopes>
Wave-1 gate: PASS | HALT (<blocker or quota spike>)
Outcome:     GO | NO-GO | Escalated (<handoff>)
```

## Hand off

Offer the matching sibling in one line with the exact artifact it needs; never run it uninvited:
- **Single-task 1-to-1 delegation or diff verification** → `opus-playbook` (pass brief + base commit).
- **Single-agent effort level or Ultra decision** → `choose-effort` (pass task scope + stakes).
- **Persistent `~/.claude` or `.codex` model tiering** → `setup-claude-advisor` (pass served-vs-requested drift).
- **Post-run quota forensics** → `diagnose-usage` (pass `/usage` paste + Wave-1 record).
- **Single-agent tool batching & prefix caching** → `economize-calls` (pass single-agent task).
- **Fixed 4-seat architecture debate** → `crash-test` (pass decision brief).
