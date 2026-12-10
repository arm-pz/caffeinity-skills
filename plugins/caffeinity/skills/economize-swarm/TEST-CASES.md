# Test cases for economize-swarm

Suite cases were evaluated by description read-through against `SKILL.md` (`reviewed-only`)
unless the Status column says `live`. From `0.2.0` the skill is standalone: requests it doesn't
cover are marked "none" rather than routed to another skill. Real runs are logged under
[Live runs](#live-runs).

## Trigger & Near-Miss Suite (12 cases)

| # | Message | Should trigger | Expected behaviour | Pass condition | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | "Run an EGM on this auth PR, but don't let the goldfish run on Opus." | `economize-swarm` | Slim EGM, goldfish pinned to `haiku` / `flash` at `low` | Every spawn sets model and effort; served model checked after Wave 1 | reviewed-only (pass) |
| 2 | "Set up a token-lean Swarm to refactor these four independent modules." | `economize-swarm` | Bounded Swarm, workers on `sonnet` at `medium`, disjoint files | Workers pinned, disjoint scopes, Wave-1 pilot before the rest | reviewed-only (pass) |
| 3 | "Stop my spawned Goldfish reviewers from inheriting xhigh effort and eating credits." | `economize-swarm` | Per-spawn model + effort, `/effort` fallback | Uses `references/model-tiers.md` for the runtime in use | reviewed-only (pass) |
| 4 | "Every time I spin up multi-agent reviews on a change, my quota vanishes before step two." | `economize-swarm` | Baseline usage, pinning, packet, Wave-1 stop | Captures usage before spawning and reports the delta | reviewed-only (pass) |
| 5 | "We have 7 reviewers about to scan the whole repo for this small config tweak. Make it cheap." | `economize-swarm` | Step 1 sizes it down to the elephant alone | `0` goldfish spawned for a small, low-risk change | live (pass), see Live runs |
| 6 | "My Antigravity swarm burned my whole quota in one run." | `economize-swarm` | Antigravity seat table, `flash_lite` / `flash`, no `inherit` model | Never leaves the child model as `inherit` under a frontier parent | reviewed-only (pass) |
| 7 | "Make every future goldfish use haiku, permanently." | `economize-swarm` | Offers the `goldfish` subagent file | Shows the file and waits for a go-ahead before writing config | reviewed-only (pass) |
| 8 | "Spawn four goldfish on this diff, haiku only, and tell me what it cost." | `economize-swarm` | Full run as asked, pinned, with usage report | Respects the user's choice of 4; reports usage before and after | reviewed-only (pass) |
| 9 | "Batch these 20 file reads in this single session so we use fewer tool calls." | none | Single agent, no subagents | `economize-swarm` does not claim it | reviewed-only (pass) |
| 10 | "Should I run Codex at High or Ultra for this single-agent migration?" | none | Single-task effort question | `economize-swarm` does not claim it | reviewed-only (pass) |
| 11 | "Here is my `/usage` paste from yesterday. Why did my window drain so fast?" | none | Post-mortem on past usage, no run planned | `economize-swarm` does not claim it, unless the drain came from an EGM or Swarm the user plans to run again | reviewed-only (pass) |
| 12 | "I delegated one bug fix to a subagent. Check its diff." | none | 1-to-1 diff check, no fan-out | `economize-swarm` does not claim it | reviewed-only (pass) |

## Live runs

| Date | Request | Gate result | Matches case | Outcome | Evidence |
| --- | --- | --- | --- | --- | --- |
| 2026-12-09 | Run the skill on an open docs-only PR (2 files, +105 lines) | Single agent, `0` lenses | 5 (single-agent downgrade) | Pass: `0` blockers, `3` nits found and fixed | [`evidence/2026-12-09-live-run-docs-pr.md`](evidence/2026-12-09-live-run-docs-pr.md) |
| 2026-12-09 | Slim EGM on the `0.2.0` draft of this skill, 2 goldfish | Slim EGM, `2` goldfish pinned to `haiku` @ `low` | 1, 3 (pinned goldfish) | Pass with caveat: `0` blockers, 6 of 8 findings applied; served model not visible in this harness | [`evidence/2026-12-09-live-run-2-pinned-egm.md`](evidence/2026-12-09-live-run-2-pinned-egm.md) |

## Boundary Pairs

| Message | Should trigger | Why |
| --- | --- | --- |
| "Keep our Swarm workers from burning tokens across these 5 files." | `economize-swarm` | Swarm run with spawned workers |
| "Make this single-agent grep and read loop use fewer calls." | none | No subagents |
| "Optimize EGM so Wave 1 runs on Flash before escalating." | `economize-swarm` | EGM seat pinning and waves |
| "Persistently lock my goldfish reviewers to haiku across sessions." | `economize-swarm` | The optional `goldfish` subagent file in `references/model-tiers.md` |
| "Lock my main session to Sonnet in settings.json." | none | Session config with no subagents involved |
| "Why did yesterday's agent run eat 60% of my quota? Here is `/usage`." | none | Post-mortem only, no run to conduct |
| "Size our Swarm run, and permanently save the worker model tiers." | `economize-swarm` | Run sizing plus the optional subagent files, with a go-ahead before writing |

## Summary

- **Total:** 12 suite cases + 7 boundary-pair rows. Cases 1, 3 and 5 have live evidence; the rest are `reviewed-only`.
- **Executed by tooling:** `check_skill.py` (structural validator).
