# Live run 1: review of an open docs-only PR (2026-12-09)

The first live run of `economize-swarm` on a real request. The user asked, in Claude Code, to run
the skill on the single open pull request of one of their private repositories. The repository,
the PR and the business it describes are not named here.

## Input

- **Request:** "run this on the … open pr" (with `economize-swarm` as "this").
- **PR shape:** documentation only. 2 Markdown files, +105/−0 lines, 1 commit, no code, no config, no tests.

## Step 1: fan-out gate

| Condition | Score |
| :--- | :--- |
| Parallelism | Low. Both files cross-reference each other and the same repo docs |
| Blast radius | Low. Docs only, reversible, not release-gating |
| Check cost | Reviewing lens output would cost more than one direct read of a 105-line diff |

**Result:** Single agent. `0` EGM lenses and `0` Swarm workers were spawned, so steps 2–4
(seat pinning, shared packet, waves) were not needed.

## What the single agent did

- Read the PR diff once from the PR files API (not the whole branch history).
- Checked every cross-reference in the diff against the branch in one batched read: 12 links or
  claims across 6 files. All held.
- Found `0` blockers and `3` nits:
  1. A "piece to reuse" column listed planned components as if they were already built and tested.
  2. One step in the process table was left out of both the analysis and the hours table, while a
     question asked for hours on every step.
  3. The "cheapest first build" claim left out a messaging-platform setup that the doc itself
     mentioned elsewhere.
- At the user's request, fixed all three in one commit (+8/−6 lines) pushed to the PR branch.

## Record

```text
Tier:        Single
Seats:       lead only (session default model, not pinned; no children spawned)
Shared:      PR diff + one batched read of the 6 referenced files
Wave-1 gate: PASS (no lenses spawned)
Outcome:     GO (3 nits, fixed on the PR branch)
```

## What this shows and what it doesn't

- **Shows:** step 1 routed a small, low-risk PR to a single agent, which is the downgrade test
  case 5 describes. The review still found real problems.
- **Doesn't show:** seat pinning, the shared context packet, Wave-1 halts or served-model
  checks, because nothing was spawned. Those still have only `reviewed-only` evidence.
- **Not measured:** no `/usage` delta was captured before or after the run.
