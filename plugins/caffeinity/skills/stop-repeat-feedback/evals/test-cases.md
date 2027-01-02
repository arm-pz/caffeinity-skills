# Trigger test cases

Status: **dry run 2026-12-28, by hand.** Each message was routed from the descriptions alone, against the siblings named in the boundary. Nothing was triggered live.

| # | Message | Expected skill | Picked by hand | Pass condition | Result |
| --- | --- | --- | --- | --- | --- |
| 1 | "I keep telling you the same thing about the header. Make it stick this time" | stop-repeat-feedback | same | a lesson with evidence is saved | pass |
| 2 | "You broke the export again. How do we stop this coming back?" | stop-repeat-feedback | same | the lesson has a check and a control | pass |
| 3 | "Don't call it done until another agent has checked it" | stop-repeat-feedback | same | reviewer differs from builder; gate run | pass |
| 4 | (implicit) "There's too much rework. I want the final result without babysitting" | stop-repeat-feedback | same | checks written before the work; STOP names a person | pass |
| 5 | (implicit) "We fixed this last month and it's back" | stop-repeat-feedback | same | loads lessons before editing | pass, close call: a debugging skill could also load |
| 6 | "Review PR 42" | consistent-code-review | consistent-code-review | this skill does not load | pass |
| 7 | "Does my always-write-tests rule in CLAUDE.md do anything?" | agent-rule-eval | agent-rule-eval | this skill does not load | pass |
| 8 | "Run my skill 10 times and tell me how often it passes" | skill-eval-suite | skill-eval-suite | this skill does not load | pass |
| 9 | "Can we launch the site today?" | release-gate-chair | release-gate-chair | this skill does not load | pass |

## Boundary pair

| Message | Should trigger | Why |
| --- | --- | --- |
| "Make sure you never do this again" | stop-repeat-feedback | saves the failure as something the next task must pass |
| "Test whether telling you never to do this works" | agent-rule-eval | measures one rule's effect |

## Checks that ran

- `check-skill-overlap`, all 8 sources ok: `new` for this SKILL.md, closest 0.19 (skill-eval-suite). A wider first wording scored 0.22 against skill-eval-suite and 0.21 against agent-rule-eval, so both have a "Not for" line.
- tune-skill `check_skill.py` (pinned afef3e4): 0 fail, 0 warn.
- `python -m unittest evals/test_feedback_gate.py`: 38 pass.
