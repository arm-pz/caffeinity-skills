---
name: economize-swarm
version: 0.2.0
description: >-
  Conductor for EGM (Elephant Goldfish Model) reviews and agent Swarms that stops every spawned
  goldfish, reviewer or worker from inheriting the lead's frontier model and effort. Pins a
  lighter model and effort on each spawn, checks which model actually served it, shares one
  context packet instead of repeated repo reads, caps returns to short bullets, stops on the
  first blocker, and reports usage before and after. Use whenever the user runs or plans an EGM,
  Goldfish review, Swarm, multi-agent review or parallel subagents in Claude Code, Codex or
  Antigravity or Kiro Crew, says spawned agents run on Opus or burn quota, or asks to make a multi-agent run
  cheaper. Not for a single agent working alone with no subagents.
---

# economize-swarm

When the elephant (the lead session, often on a frontier model such as Opus) spawns goldfish
(fresh-context reviewers) or Swarm workers, each child runs on the lead's model and effort
unless the spawn says otherwise. That inheritance is most of the cost of an EGM or Swarm run.
This skill makes the lead conduct every spawn: pick the seat, set its model and effort
explicitly, and check what actually ran.

The run keeps its shape. Lenses, waves and workers stay as the user planned them; only the
settings that waste money change.

## Ground rules

- **Set the model on every spawn.** A child with no model or effort set inherits the lead's.
  This skill is the explicit instruction to set both, so do it on every spawn, not only the first.
- **The elephant stays on the frontier model.** It builds the context packet, resolves
  conflicts and makes the final call. Children do the narrow work.
- **Read once.** The lead pulls the diff and the exact `file:line` slices once and gives every
  child the same packet, so no child re-reads the repo.
- **Stop early.** A confirmed blocker, or a child that ran on the wrong model, ends the wave.
- **Say what was saved.** Every run ends with usage before and after.

## Workflow

### 0. Set the harness flag and capture a usage baseline

Name the runtime in a run flag so the right spawn parameters are used: `harness: claude-code`,
`codex`, `antigravity` or `kiro`. If the user doesn't say, infer it from the tools you have
(`spawn_run` means `kiro`). Then, before the first spawn, note the current usage (`/usage` in
Claude Code, `/status` in Codex, the credit meter in Antigravity, `resource_status` and the
dashboard usage view in Kiro Crew). Without it there is no way to show what the run cost.

### 1. Size the run

A small or low-risk job doesn't need goldfish at all: one agent reading a short diff is cheaper
than briefing several. Size the run before spawning:

| Job | Run | Children |
| :--- | :--- | :--- |
| Docs, config or a small diff; or every task touches the same files | Elephant alone | `0` |
| Medium risk, questions or files that don't overlap | Slim EGM or bounded Swarm | `2–3` goldfish, or `≤ 3` workers |
| Security, data, release-gating or cross-module, truly parallel | Full EGM or Swarm, in waves | Wave 1 of `2–3`, then only the lenses the user planned |

If the user explicitly wants the full run anyway, run it, with the seat pinning below.

### 2. Pin a model and effort on every spawn

| Seat | Claude Code | Codex | Antigravity | Kiro Crew | Effort |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Goldfish reviewer, scout, reader** | `haiku` (`sonnet` for a hard lens) | lightest available model | `flash_lite` or `flash` | `claude-haiku-4.5` | `low` |
| **Swarm worker that edits files** | `sonnet` | mid-tier model | `flash` or mid-tier | `claude-sonnet-4.5` | `medium` |
| **Elephant / final call** | stays on the session model | stays | stays | stays | `high` |

Open `references/model-tiers.md` for the exact parameter on each runtime, the fallback when a
runtime forces inheritance, and a subagent file that makes the pinning permanent.

Give goldfish the fewest tools they need (reading only, where the runtime allows it): a
general-purpose subagent carries every tool's definition in its prompt, and that fixed overhead
can cost more than the review. Name a model above the lead's only if the user asks for it.

### 3. Send one packet and a capped brief

Build the **Context Packet** once: the diff, the exact `file:line` slices, the invariants and
the test commands. Put it first in every child's prompt, unchanged, so the shared prefix can be
cached.

Each brief then adds: `Goal`, `Done When`, `Boundaries` (the files or question this child owns),
`Stop Rule` and the return schema in `references/egm-lens-tiers.md`. Cap each child at 150–250
tokens of bullets. Give parallel editors disjoint files, or separate worktrees.

### 4. Run in waves, and check what served

1. **Wave 1:** the two highest-signal goldfish (Correctness, and Security or Blast Radius; add
   Tests as a third for high risk), or one or two pilot workers covering about 20% of the scope.
2. **Check the served model.** When the first child returns, confirm it ran on the model it was
   given, not a silent fallback to the lead's model. Use whatever the runtime shows: the per-model
   breakdown in `/usage`, `/subagents` in Codex, `spawn_status` in Kiro Crew, or the child's run
   details. If it fell back,
   stop and fix the spawn before paying for more.
3. **Stop on a blocker.** If Wave 1 finds a confirmed blocker with a `file:line` or a failing
   command, skip Wave 2 and fix it first.
4. **Wave 2 only if it's earned.** Run it only when Wave 1 found `0` blockers and the job is
   high-risk, and only with the lenses or workers the user planned. Never add seats on your own.
5. **Two misses, then take over.** If a child misses `Done When` twice, the elephant does that
   part itself or re-scopes it.

Don't add review steps between waves beyond these checks: a reviewer on every step costs more
than it catches.

### 5. Report

End every run, finished or stopped early, with:

```text
Harness:     claude-code | codex | antigravity | kiro
Run:         Elephant alone | Slim EGM | Bounded Swarm | Full, in waves
Seats:       <role: requested model (served model) @ effort>, or "elephant only"
Packet:      <what was shared / who owned which files>
Wave 1:      PASS | STOPPED (<blocker or wrong model>) | n/a (no children)
Usage:       <before> -> <after> (<delta>)
Outcome:     GO | NO-GO | <what is left>
```

If the same seats keep running on the wrong model across sessions, offer (don't apply) the
permanent subagent file in `references/model-tiers.md`, and show it before writing anything to
the user's config.
