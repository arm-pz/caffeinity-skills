# Changelog

## 0.1.1 (2026-12-27)
- A step asked for on its own in a new chat now starts by asking for the inputs it needs, instead of guessing them or rerunning the whole workflow. New behaviour check 13. Not run in a live agent.

## 0.1.0 (2026-12-04)
- Initial release. Turns one worked example (a client-first X calendar for a solo agent-skills consultant) into a reusable skill: brief and confirm, verify the facts, read X's creator guidance, measure niche posts, design the cadence, draft, validate, deliver. Never posts or schedules.
- Includes `analyze_posts.py` and `check_posts.py` with a 19-check self-test.
- Tests: validator 0 fail, 0 warn. Script self-check 19 pass. 14 trigger cases: 11 pass, 2 fail on overlap, 1 reviewed only. Not run in a live agent.
