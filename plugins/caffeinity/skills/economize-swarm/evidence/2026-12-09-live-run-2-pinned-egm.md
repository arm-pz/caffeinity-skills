# Live run 2: slim EGM with pinned goldfish, on the skill itself (2026-12-09)

The first live test of seat pinning. The elephant (a Claude Code session on a frontier model)
ran a slim EGM on the `0.2.0` draft of this skill, with two goldfish pinned below its own model.

## Setup

- **Step 1 (size):** medium risk, two non-overlapping questions → slim EGM, `2` goldfish, no Wave 2.
- **Context packet:** `SKILL.md` and both reference files, line-numbered, written once to a single
  file (~12 KB). Each goldfish read only that file. (Deviation: the packet was a file each child
  read, not text pasted at the top of the prompt, so the shared-prefix caching in step 3 wasn't tested.)
- **Seats:**

| Seat | Requested | Effort | Subagent type | Tool calls | Tokens (harness count) | Time |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Elephant | session model (not spawned) | `medium` | — | — | — | — |
| Goldfish 1: correctness & consistency | `haiku` | `low` | general-purpose | 2 | 85,880 | 19 s |
| Goldfish 2: scope, triggering & standalone | `haiku` | `low` | general-purpose | 2 | 86,176 | 19 s |

## Results

- Both goldfish returned in the capped schema (`UNCERTAIN`, 3 and 5 `WARN` findings, `0` blockers).
- The elephant checked each finding against the files and applied 6 of the 8:
  - Codex reference said the lead uses `xhigh`; the skill table says `high` → aligned to `high`.
  - The reference told the agent to spawn a `worker` file that wasn't defined → defined it.
  - Step 4 had no Wave 2 gate (both goldfish found this) → added "only after `0` blockers, on a
    high-risk job, with only the lenses the user planned".
  - The sizing table said "then the rest" → "then only the lenses the user planned".
  - Wave-1 seat count disagreed between the skill (2) and the reference (2–3) → aligned on 2, plus a third for high risk.
  - `/effort` was stated without a version hedge → hedged.
- **Not applied:** "the description fires on any multi-agent review with no cost intent". The
  inheritance cost applies to every such run whether or not the user mentions cost, so the broad
  trigger is intended.
- `check_skill.py` after the fixes: `0 fail, 0 warn`.

## What the numbers show

- **Fixed overhead dominates.** Each goldfish counted about 86k tokens to review a packet of roughly
  3k tokens. Most of that is the general-purpose subagent's own prompt and tool definitions, which
  are the same size whichever model runs it. Pinning `haiku` makes those tokens cheaper; it doesn't
  remove them. This led to the `tools: Read` advice in `SKILL.md` step 2 and the `goldfish`
  subagent file. The saving from a read-only goldfish hasn't been measured yet.
- **Served model: not verified.** This harness reports each child's token count but not the model
  that served it, and the session's usage is a single total with no per-model split. The record
  says "requested `haiku`"; it can't say "served `haiku`". On a runtime with a per-model `/usage`
  breakdown, step 4.2 would settle this.
- **No usage baseline was captured** before the spawns, so there is no before/after cost delta.

## Record

```text
Run:         Slim EGM
Seats:       goldfish x2: haiku (served: not visible in this harness) @ low; elephant: session model
Packet:      one line-numbered file of SKILL.md + 2 references; one lens per goldfish
Wave 1:      PASS (0 blockers; 8 WARN, 6 applied)
Usage:       not captured (no per-model or before/after figure available); 85,880 + 86,176 child tokens
Outcome:     GO for 0.2.0, with the fixes applied
```
