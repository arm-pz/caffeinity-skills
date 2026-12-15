# Model and effort per seat, by runtime

Open this file at step 2 of `economize-swarm`, when setting the model and effort on each spawn.

## 1. Claude Code

**Set it on the spawn.** The subagent (Agent / Task) tool takes a `model` (`haiku`, `sonnet`,
`opus`) and, in versions that offer it, an `effort`. Leave either out and the child inherits the
session's value, so an Opus session spawns Opus goldfish.

| Seat | `model` | `effort` |
| :--- | :--- | :--- |
| Goldfish reviewer, scout, reader | `haiku` (`sonnet` for a hard lens such as security) | `low` |
| Swarm worker that edits files | `sonnet` | `medium` |
| Elephant / final call | not a spawn: stays on the session model | session (`high`) |

**If effort can't be set per spawn,** lower the session before spawning (with `/effort low` or
`/effort medium`, if your version has it) and raise it again for the elephant's final synthesis.

**Make it permanent (optional).** A subagent file pins the model for every future spawn of that
role, so the pinning doesn't depend on the prompt. Show it to the user and write it only with
their go-ahead:

```markdown
<!-- .claude/agents/goldfish.md (project) or ~/.claude/agents/goldfish.md (all projects) -->
---
name: goldfish
description: Fresh-context reviewer for EGM runs. Reads only the context packet it is given and returns capped bullets.
model: haiku
tools: Read
---

Review only the context packet in your prompt. Don't read files outside it.
Return the schema from the brief: a verdict, at most 5 findings with file:line, and anything left unverified.
```

`tools: Read` matters as much as the model: a general-purpose subagent carries every tool's
definition in its prompt, which can cost more than the review itself (see
`evidence/2026-12-09-live-run-2-pinned-egm.md`). Then spawn with `subagent_type: goldfish`. For Swarm editors, make a second file the same way:
`.claude/agents/worker.md` with `name: worker`, `model: sonnet`, and a body that limits it to
the files named in its brief.

**Check what served:** the per-model breakdown in `/usage` (or `/cost`) after Wave 1 should show
the children's tokens under `haiku` or `sonnet`, not under the lead's model.

## 2. Codex (CLI / app)

- The lead keeps `high` reasoning for its own synthesis; use `xhigh` or Ultra only if the user
  asks. Give review and scout subagents the lightest model available and `low` or `medium`
  reasoning.
- After Wave 1, check `/subagents` and `/status` or `/usage` to confirm no child ran at an
  unintended model or reasoning level.

## 3. Antigravity (`invoke_subagent` and `swarm`)

| Seat | `invoke_subagent` (`Model`) | `swarm` (`model` / `workspace`) | Notes |
| :--- | :--- | :--- | :--- |
| **Goldfish / scout** | `flash_lite` or `flash` | fast, light model, `workspace: "inherit"` | Read-only. Never leave the model as `inherit` when the parent is frontier. |
| **Worker that edits** | `flash` or mid-tier | mid-tier model, `workspace: "share"` | Disjoint file lists before adding parallel writers. |
| **Elephant / coordinator** | parent session | coordinator | Writes the context packet once and makes the final call. |

## 4. Kiro Crew (`spawn_run`)

Set `harness: kiro` in the run flags (see `SKILL.md` step 0). Kiro Crew spawns children with the
`spawn_run` tool. A child inherits the session's model unless `model` is set, so set it on every
call. Model ids are listed by `kiro-cli chat --list-models --format json`.

| Seat | `spawn_run` arguments |
| :--- | :--- |
| Goldfish reviewer, scout, reader | `model: claude-haiku-4.5` (Haiku takes no effort setting, so leave `reasoning_effort` out; the gateway drops it), `light: true`, `include_memory: false`, `include_lessons: false`, `include_project: false` |
| Swarm worker that edits files | `model: claude-sonnet-4.5`, `reasoning_effort: medium`, `isolate: worktree` when workers share a repo |
| Elephant / final call | not a spawn: stays on the session model |

- Send all Wave-1 goldfish in one `spawn_run(tasks=[...])` call, then end the turn. Results arrive
  as completion events; do not poll.
- Withholding memory, lessons and project context (`include_*: false`) is the Kiro equivalent of
  `tools: Read`: it removes the context a child would otherwise carry. The brief must then hold
  everything the child needs, so put the context packet in the task text or a file under
  `$KIROCREW_SCRATCH` that the child can read.
- Setting `model` starts a separate process per child (about 0.55 GB each).
  Check `resource_status` first and keep Wave 1 at 2 children when memory is `tight`.
- Cap the return in the brief (verdict plus at most 5 bullets with `file:line`).

**Check what served:** run `spawn_status` on each child after Wave 1 and read the model named in
its transcript header. If it is not the model you set, stop. If the header names no model, record
`served: not visible` in the report, the same as any harness that hides it.

## 5. Across providers

- Send bulk reading, searching and Wave-1 review to the cheapest fast tier in the active runtime.
- Don't run the same wave on two providers for the same question. Escalate to another provider
  only when Wave 1 returns `UNCERTAIN` on a high-risk decision.
