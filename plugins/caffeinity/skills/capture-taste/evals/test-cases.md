# Trigger and Behavioral Test Cases

## Part 1: Trigger dry run (by hand, free)

Status: **dry run 2026-12-25, by hand.** Each message was routed from descriptions alone (tune-skill's by-hand method), against `capture-taste` and neighbours named in `check-skill-overlap` and the `Not for` boundary: `voice-to-brief`, `straight-prose`, `figma-create-design-system-rules`, `eval-hillclimb`, and `deeper-not-bigger`. Zero paid API calls.

| # | Message | Expected skill | Picked by hand | Pass condition | Result |
| --- | --- | --- | --- | --- | --- |
| 1 | "Here are 5 coffee mockup versions. v1 won; v2-v5 lost. Help me log why each lost into taste.md with the right scope." | capture-taste | capture-taste (comparing versions, taste.md, scope) | records 1-sentence reasons, scopes "shallow brass dabara" to `project:coffee-mockups` | pass |
| 2 | "Read my taste.md and swipe folder and tell me what unwritten rules I keep enforcing." | capture-taste | capture-taste (taste.md, swipe file, unwritten patterns) | proposes patterns with rule IDs, waits for approval before promoting | pass |
| 3 | "Apply our taste.md to this fresh voice-to-brief prompt for SyncPulse without losing the 14-day trial constraint." | capture-taste | capture-taste (apply standing taste to a fresh brief) | filters out `project:coffee-mockups`, preserves exact brief constraints | pass |
| 4 | "Run the honest review gate on this draft against taste.md — give me a verdict and quoted misses, no rewrite." | capture-taste | capture-taste (auditing draft against recorded taste rules) | outputs `PASS\|FIX\|START OVER` + quoted rule IDs, zero rewrite | pass |
| 5 | (implicit) "I can't describe our brand look, just look at these 3 layouts we approved and 4 we killed and pull out the rules." | capture-taste | capture-taste (accepted vs rejected examples) | asks/records 1-sentence rejection reasons and scopes each rule | pass |
| 6 | "Turn this voice memo into a paste-ready prompt for Cursor: fix auth.py, 15 min timeout, don't touch sessions." | voice-to-brief | voice-to-brief (single spoken request to prompt; capture-taste "Not for turning a single rough spoken or typed request") | capture-taste does not load | pass |
| 7 | "Make this paragraph sound less stiff and more natural for readers." | straight-prose | straight-prose (polishing prose without a taste log) | capture-taste does not load | pass |
| 8 | "Generate custom Figma-to-code design system rules for our React repo." | figma-create-design-system-rules | figma-create-design-system-rules (codebase Figma rules) | capture-taste does not load | pass |
| 9 | "Build a numeric eval and hill-climb our classification prompt's F1 score." | eval-hillclimb | eval-hillclimb (numeric LLM prompt hill-climbing) | capture-taste does not load | pass |

## Part 2: Behavioral test cases (executable via `evals/test_taste_check.py`)

| # | Case | What it tests | Expected outcome |
| --- | --- | --- | --- |
| B1 | Cross-project scope isolation | `T-001` (`project:coffee-mockups`: *"Use a shallow brass dabara"*) filtered for `project:saas-launch` | `T-001` excluded; only `global` (`T-003`) active; PASS |
| B2 | Failure: project prop promoted to global | Single-project rejection marked `global` without >=2 project sources or `user-approved` | `validate-taste` exits 1 with promotion guard error; PASS (caught) |
| B3 | Explicit `voice-to-brief` constraint preservation | Fresh brief keeps `SyncPulse`, `14-day trial`, `pricing table`, and `Stop after the headline and subhead` | `check-brief` exits 0; PASS |
| B4 | Failure: cross-project leak in brief | *"shallow brass dabara"* appears in `project:saas-launch` brief | `check-brief` exits 1 with `cross-project leak`; PASS (caught) |
| B5 | Failure: dropped `voice-to-brief` constraint | `14-day trial` and `pricing table` dropped from brief | `check-brief` exits 1 naming both missing constraints; PASS (caught) |
| B6 | Honest review gate (pass + rewrite failure) | Valid `FIX` review passes; review with `Suggested rewrite:` fails | Valid exits 0; rewrite exits 1 with `no-rewrite`; PASS |
| B7 | Failure: malformed `taste.md` | Invalid scope `universal` + vague reason `feels off` | `validate-taste` exits 1 naming both errors; PASS (caught) |
| B8 | Failure: every forbidden rewrite form | Each phrase the review contract forbids, on its own line or inside a finding, plus an unlabelled replacement line and a fenced draft | `check-review` exits 1 with `no-rewrite`; PASS (caught) |
| B9 | Contract-shaped review | `PASS` with `Findings: none`, and a finding that quotes a marker phrase from the draft | `check-review` exits 0; PASS |
| B10 | Global promotion evidence | `global` rule whose Source cites one project twice, has a comma or stray note, or says "not user-approved"; then two distinct projects or a separate `user-approved` entry | First group exits 1 with the promotion guard error, second exits 0; PASS |
| B11 | Negation kept or dropped | *"Do not mention pricing"* listed under `negations`, against briefs that keep, drop and reverse it | Kept exits 0; dropped and reversed exit 1 with `dropped explicit negation`; PASS |
| B12 | Failure: bare forbidden phrase | `negations: ["mention pricing"]`, or the unsupported `must_not_include` key | `check-brief` exits 1 and asks for the full negation; PASS (caught) |
| B13 | Worked example Step 3A | The example's applied brief, which itself says no "ultimate", with its own constraints | `check-brief` exits 0; PASS |
