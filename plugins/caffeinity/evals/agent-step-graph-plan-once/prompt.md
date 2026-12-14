---
max_turns: 3
timeout_seconds: 180
allowed_tools: [Skill, Read, Glob, Grep]
tags: [trigger, positive, negative]
---

My agent calls the model after every step of our release job (bump version, build, run tests, lint, tag) even though the next step is always the same. Plan it once and just run the steps.
