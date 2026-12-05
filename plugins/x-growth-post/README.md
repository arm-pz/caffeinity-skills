# x-growth-post

Drafts an original X post for Abdul Rahman (@Abdulrahmanpz) promoting Skillsmith
(skillsmith.tech). Every draft is one package: a link-free main post (a pain,
a reframe, proof, a call to action) and a first reply that carries
https://github.com/arm-pz/caffeinity-skills so a reader can star or fork the
repo. No install command, no invented numbers, and nothing is posted. He
presses Post.

## Install

```
/plugin marketplace add arm-pz/caffeinity-skills
/plugin install x-growth-post@caffeinity-skills
```

Or, from this repo, because the skill does not have a repository of its own:

```
npx skills add arm-pz/caffeinity-skills --skill x-growth-post
```

That install line is for this plugin. The skill itself must not put an install
command in a post or a reply.

Confirm the skill appears in the agent's skill list after install.

## Try it

- "Draft one X post to get stars on the skills repo. Main post and first reply. I'll press Post."
- "Roast this concept, then draft the Skillsmith post for @Abdulrahmanpz."
- "The repo needs more stars. Give me something I can post on X tonight. Don't post it."

## Boundaries

- Handles: one original X package for Skillsmith, draft only.
- Does not handle: threads, calendars, and other platforms (`platform-content`); sales pages and ads (`sales-copy`); rewriting a post already written (`wordsmith`); README, About, and listing setup (`findable`); posting or mass-reply.

## Test results

- Version 0.1.0: 0 executed, 0 fail, 10 reviewed-only. The read-through is in `skills/x-growth-post/references/trigger-cases.md`. `scripts/run_evals.sh` was not run; it needs a Claude login and is not part of CI.
- `check_skill.py`: 0 fail, 0 warn (800 description characters).

## Version

See CHANGELOG.md.
