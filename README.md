# caffeinity-skills

Agent skills for Claude Code, Codex, Cursor and any agent that reads a `SKILL.md`, by Abdul Rahman P Z:
skills for writing, SEO, release checks, skill authoring, careers, decisions, learning and
outbound, plus twelve workflow agents that hand work from one skill to the next. The current
list and count live at [skillsmith.tech](https://skillsmith.tech/skills/), generated from one
manifest, so this README does not repeat a number that would go stale.

## Install everything at once

**Claude Code** — the `caffeinity` plugin bundles every skill and the twelve agents:

```
/plugin marketplace add arm-pz/caffeinity-skills
/plugin install caffeinity@caffeinity-skills
```

**Codex** — the same plugin, from this repo's Codex marketplace (`.agents/plugins/marketplace.json`):

```
codex plugin marketplace add arm-pz/caffeinity-skills
```

then install **caffeinity** from the Plugins directory.

**Any other agent** (Cursor, Qoder, Gemini CLI, …) — one skill at a time with the `skills` installer:

```
npx skills add arm-pz/<skill>
```

Install either the bundle or individual skill plugins, not both, or the same skill loads twice.

## The agents

Each agent runs one workflow and preloads the skills it needs. In Claude Code, ask for it by name
(`@caffeinity:seo-lead`) or let Claude delegate when a request fits its description.

| Agent | Workflow | Skills, in order |
| --- | --- | --- |
| `skill-builder` | Workflow 1 · build-a-skill: Build a skill and make it installable | draft-skill or prompts-to-skill → tune-skill → prompts-to-skill-release → skill-to-mod |
| `discovery-lead` | Workflow 2 · get-found: Get a repo, skill or plugin found | findable → publish-pipeline → upstream-check → get-indexed |
| `release-gatekeeper` | Workflow 3 · launch-safely: Decide whether a site is safe to launch | web-preflight → pre-ship-security-red-team → pre-ship-performance-audit → release-gate-chair |
| `seo-lead` | Workflow 4 · grow-search-traffic: Grow organic search traffic | seo-crawl → keyword-guard → wordsmith → pre-ship-performance-audit / platform-content / get-indexed |
| `job-search-coach` | Workflow 5 · land-a-job: Land a job | recruiter-lens → applicant-kit → application-pilot → career-track |
| `decision-analyst` | Workflow 6 · decision-memo: Make a decision | research-brief → data-readout → crash-test or do-better → strategy-memo |
| `learning-coach` | Workflow 7 · learn-any-topic: Learn any topic | topic-primer → study-system → course-builder |
| `outbound-lead` | Workflow 8 · run-cold-outbound: Run cold outbound | cold-email-list-gate → cold-email-ops → sales-copy |
| `solo-launcher` | Workflow 9 · launch-a-product: Launch a one-person product | solo-income-blueprint → site-prompt → production-code → paper-trail → release-gate-chair → platform-content |
| `skill-maintainer` | Workflow 10 · maintain-skills: Maintain the skill family | tune-skill → prompts-to-skill-release → upstream-check |
| `estate-lead` | Workflow 11 · audit-agent-skills: Stand up or audit a set of agent skills | skill-estate |
| `harness-lead` | Workflow 12 · set-up-a-coding-agent: Set up a coding agent for a repo | portable-harness or harness-audit → setup-claude-advisor → diagnose-usage → choose-effort |

These twelve are Claude Code subagent files. Current Codex releases also have subagents (on by
default; see the [Codex subagent docs](https://learn.chatgpt.com/docs/agent-configuration/subagents.md)),
but this plugin does not ship Codex agent definitions yet, so in Codex the `workflow-router` skill
does this job: describe the outcome and it names the workflow and the next skill.

The bundle is generated, not edited: `scripts/build_plugin.py` renders the agents from
`plugins/caffeinity/agents.json` and workflow-router's `workflows.md`, and copies each skill
from its source repo (`plugins/caffeinity/SOURCES.md` records the commits). Most skills have their
own repo; `course-builder`, `paper-trail`, `skill-estate`, `tune-and-ship` and `workflow-router`
live here, under `plugins/`. The `build plugin`
workflow reruns it hourly and bumps the version only when something changed.

## Trigger tests

`evals/triggers.json` holds one or more real user messages per skill, with the skill that must load
and the ones that must not. `scripts/build_evals.py` turns it into a `claude plugin eval` suite under
`plugins/caffeinity/evals/` (CI checks it is current and that every bundled skill has a case), and

```
bash scripts/run_evals.sh
```

runs it on your own Claude login: about $0.10 a case, $5 for the suite, never in CI. Each case checks
which skill the Skill tool actually loaded. `evals/last-run.json` records the result per case; a rerun
prints NEWLY FAILING and NOW PASSING so a description edit that breaks triggering is caught by name.
Single runs vary, so treat a case as a real miss when it fails twice.

## Install one skill as a Claude Code plugin

```
/plugin marketplace add arm-pz/caffeinity-skills
/plugin install wordsmith@caffeinity-skills
```

Replace `wordsmith` with any of: `workflow-router`, `recruiter-lens`, `applicant-kit`, `topic-primer`, `application-pilot`, `do-better`, `keyword-guard`, `seo-crawl`, `web-preflight`, `findable`, `crash-test`, `pre-ship-performance-audit`, `pre-ship-security-red-team`, `release-gate`, `publish-release-gate`, `upstream-check`, `tune-skill`, `draft-skill`, `prompts-to-skill`, `prompts-to-skill-release`, `publish-pipeline`, `cold-email-ops`, `cold-email-list-gate`, `paper-trail`, `course-builder`, `agent-audit`, `skill-estate`, `tune-and-ship`, `skills-to-dynamic-workflow`, `x-growth-post`.

Most of those plugins live in their own repository; `workflow-router`, `paper-trail`, `course-builder`,
`agent-audit`, `skill-estate`, `tune-and-ship` and `skills-to-dynamic-workflow` live in this one, under
`plugins/`. `.claude-plugin/marketplace.json` lists every source. The `release-gate` plugin is built
from [arm-pz/release-gate-chair](https://github.com/arm-pz/release-gate-chair). `x-growth-post` lives in
[arm-pz/x-growth-post](https://github.com/arm-pz/x-growth-post); install it with `npx skills add arm-pz/x-growth-post`.

## Where each plugin works

| Plugin | Claude Code | Codex |
| --- | --- | --- |
| `caffeinity` (the bundle) | yes, skills and twelve agents | yes, skills; agents not yet (see above) |
| Single-skill plugins listed above | yes, one at a time | through the `caffeinity` bundle (`release-gate` ships there as `release-gate-chair`; `publish-release-gate` is not bundled) |
| `agent-audit`, `skills-to-dynamic-workflow`, `x-growth-post` | yes, standalone only | no: not in the bundle or the Codex marketplace |
| Mods (`*-mod`) | yes | no |

## About

Skillsmith by Caffeinity ([skillsmith.tech](https://skillsmith.tech/)) is made by Abdul Rahman P Z
at [Caffeinity](https://caffeinity.com/). Every skill, workflow and check here is free under MIT and
nothing is for sale; for custom skills, write to hello@caffeinity.com. Not connected to
skillsmith.app, skillsmith.com, skillsmith.dev, ChristopherKahler/skillsmith, Songmu/skillsmith or
any other product named SkillSmith.
