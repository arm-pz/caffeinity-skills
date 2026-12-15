# Live run 3: Kiro Crew harness, slim EGM on this PR (2026-12-10)

Run from Kiro Crew with `harness: kiro`. The elephant (session model) built one line-numbered
packet file (diff + `SKILL.md` + `references/model-tiers.md`, ~19 KB) and called `spawn_run` once with two goldfish.

| Seat | Requested | Served | Effort | Time | Credits |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Goldfish 1: correctness & consistency | `claude-haiku-4.5` | `claude-haiku-4.5` (gateway receipt and self-report) | not settable on Haiku | 19 s | 0.12 |
| Goldfish 2: scope & triggering | `claude-haiku-4.5` | `claude-haiku-4.5` (gateway receipt and self-report) | not settable on Haiku | 15 s | 0.11 |

## Results

- Both returned `PASS` in the capped schema; `0` blockers.
- Found by the run itself: the gateway printed `reasoning_effort='low' dropped ... does not support effort configuration`. Fixed in `model-tiers.md` (effort omitted for Haiku).
- Served model: confirmed. The spawn receipt named `claude-haiku-4.5` for each child.
- Memory gate: spawns queued until host memory freed; they were not forced.
- Not measured: usage before/after for the elephant; no baseline was captured. Packet read as a file, so shared-prefix caching is still untested.

## Record

```text
Harness:     kiro
Run:         Slim EGM
Seats:       goldfish x2: claude-haiku-4.5 (served: claude-haiku-4.5) @ default; elephant: session model
Packet:      one line-numbered file; one lens per goldfish
Wave 1:      PASS (0 blockers)
Usage:       children 0.12 + 0.11 credits; elephant not captured
Outcome:     GO
```
