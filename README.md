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

## Install a single skill with `npx skills add`

Every skill below installs on its own, for Claude Code, Codex, Cursor and any other agent the `skills` installer supports. Where a listing exists, the skill is also on [ClawHub](https://clawhub.ai/arm-pz).

| Skill | Install | ClawHub |
| --- | --- | --- |
| [`harness-audit`](https://skillsmith.tech/harness-audit/) | `npx skills add arm-pz/harness-audit` | [v1.0.0](https://clawhub.ai/arm-pz/skills/harness-audit) |
| [`seo-crawl`](https://skillsmith.tech/seo-crawl/) | `npx skills add arm-pz/seo-crawl` | [v1.0.2](https://clawhub.ai/arm-pz/skills/seo-crawl) |
| fix-skill-checks | `npx skills add arm-pz/caffeinity-skills --skill fix-skill-checks` | |
| [`tune-skill`](https://skillsmith.tech/tune-skill/) | `npx skills add arm-pz/tune-skill` | [v1.0.1](https://clawhub.ai/arm-pz/skills/tune-skill) |
| [`web-preflight`](https://skillsmith.tech/web-preflight/) | `npx skills add arm-pz/web-preflight` | [v1.0.0](https://clawhub.ai/arm-pz/skills/web-preflight) |
| [`wordsmith`](https://skillsmith.tech/wordsmith/) | `npx skills add arm-pz/wordsmith` | [v1.0.0](https://clawhub.ai/arm-pz/skills/wordsmith) |
| [`crash-test`](https://skillsmith.tech/crash-test/) | `npx skills add arm-pz/crash-test` | [v1.0.0](https://clawhub.ai/arm-pz/skills/crash-test) |
| [`do-better`](https://skillsmith.tech/do-better/) | `npx skills add arm-pz/do-better` | [v1.0.0](https://clawhub.ai/arm-pz/skills/do-better) |
| [`draft-skill`](https://skillsmith.tech/draft-skill/) | `npx skills add arm-pz/draft-skill` | [v1.0.0](https://clawhub.ai/arm-pz/skills/draft-skill) |
| [`pre-ship-security-red-team`](https://skillsmith.tech/pre-ship-security-red-team/) | `npx skills add arm-pz/pre-ship-security-red-team` |  |
| [`research-brief`](https://skillsmith.tech/research-brief/) | `npx skills add arm-pz/research-brief` |  |
| [`skill-eval-suite`](https://skillsmith.tech/skill-eval-suite/) | `npx skills add arm-pz/skill-eval-suite` | [v0.4.0](https://clawhub.ai/arm-pz/skills/skill-eval-suite) |
| [`straight-prose`](https://skillsmith.tech/straight-prose/) | `npx skills add arm-pz/straight-prose` |  |
| [`strategy-memo`](https://skillsmith.tech/strategy-memo/) | `npx skills add arm-pz/strategy-memo` |  |
| [`topic-primer`](https://skillsmith.tech/topic-primer/) | `npx skills add arm-pz/topic-primer` | [v1.0.0](https://clawhub.ai/arm-pz/skills/topic-primer) |
| [`address-findings`](https://skillsmith.tech/address-findings/) | `npx skills add arm-pz/address-findings` |  |
| [`ai-team-blueprint`](https://skillsmith.tech/ai-team-blueprint/) | `npx skills add arm-pz/ai-team-blueprint` | [v1.0.0](https://clawhub.ai/arm-pz/skills/ai-team-blueprint) |
| [`applicant-kit`](https://skillsmith.tech/applicant-kit/) | `npx skills add arm-pz/applicant-kit` |  |
| [`application-pilot`](https://skillsmith.tech/application-pilot/) | `npx skills add arm-pz/application-pilot` |  |
| [`career-track`](https://skillsmith.tech/career-track/) | `npx skills add arm-pz/career-track` |  |
| [`check-skill-visibility`](https://skillsmith.tech/check-skill-visibility/) | `npx skills add arm-pz/check-skill-visibility` |  |
| [`choose-effort`](https://skillsmith.tech/choose-effort/) | `npx skills add arm-pz/choose-effort` |  |
| [`cold-email-list-gate`](https://skillsmith.tech/cold-email-list-gate/) | `npx skills add arm-pz/cold-email-list-gate` |  |
| [`cold-email-ops`](https://skillsmith.tech/cold-email-ops/) | `npx skills add arm-pz/cold-email-ops` |  |
| [`consistent-code-review`](https://skillsmith.tech/consistent-code-review/) | `npx skills add arm-pz/consistent-code-review` | [v1.0.0](https://clawhub.ai/arm-pz/skills/consistent-code-review) |
| [`course-builder`](https://skillsmith.tech/course-builder/) | `npx skills add arm-pz/caffeinity-skills --skill course-builder` |  |
| [`data-readout`](https://skillsmith.tech/data-readout/) | `npx skills add arm-pz/data-readout` | [v1.0.0](https://clawhub.ai/arm-pz/skills/data-readout) |
| [`diagnose-search-visibility`](https://skillsmith.tech/diagnose-search-visibility/) | `npx skills add arm-pz/diagnose-search-visibility` |  |
| [`diagnose-usage`](https://skillsmith.tech/diagnose-usage/) | `npx skills add arm-pz/diagnose-usage` |  |
| [`find-partners`](https://skillsmith.tech/find-partners/) | `npx skills add arm-pz/find-partners` |  |
| [`findable`](https://skillsmith.tech/findable/) | `npx skills add arm-pz/findable` |  |
| [`findable-polish`](https://skillsmith.tech/findable-polish/) | `npx skills add arm-pz/findable-polish` |  |
| [`fix-skill-visibility`](https://skillsmith.tech/fix-skill-visibility/) | `npx skills add arm-pz/fix-skill-visibility` |  |
| [`get-indexed`](https://skillsmith.tech/get-indexed/) | `npx skills add arm-pz/get-indexed` |  |
| [`get-listed`](https://skillsmith.tech/get-listed/) | `npx skills add arm-pz/get-listed` |  |
| [`insights-to-prompts`](https://skillsmith.tech/insights-to-prompts/) | `npx skills add arm-pz/insights-to-prompts` |  |
| [`keyword-guard`](https://skillsmith.tech/keyword-guard/) | `npx skills add arm-pz/keyword-guard` |  |
| [`keyword-resolver`](https://skillsmith.tech/keyword-resolver/) | `npx skills add arm-pz/keyword-resolver` |  |
| [`opus-playbook`](https://skillsmith.tech/opus-playbook/) | `npx skills add arm-pz/opus-playbook` |  |
| [`paper-trail`](https://skillsmith.tech/paper-trail/) | `npx skills add arm-pz/caffeinity-skills --skill paper-trail` |  |
| [`platform-content`](https://skillsmith.tech/platform-content/) | `npx skills add arm-pz/platform-content` |  |
| [`plugin-directory-gate`](https://skillsmith.tech/plugin-directory-gate/) | `npx skills add arm-pz/plugin-directory-gate` |  |
| [`portable-harness`](https://skillsmith.tech/portable-harness/) | `npx skills add arm-pz/portable-harness` |  |
| [`pre-ship-performance-audit`](https://skillsmith.tech/pre-ship-performance-audit/) | `npx skills add arm-pz/pre-ship-performance-audit` | [v1.0.0](https://clawhub.ai/arm-pz/skills/pre-ship-performance-audit) |
| [`production-code`](https://skillsmith.tech/production-code/) | `npx skills add arm-pz/production-code` |  |
| [`prompts-to-skill`](https://skillsmith.tech/prompts-to-skill/) | `npx skills add arm-pz/prompts-to-skill` |  |
| [`prompts-to-skill-release`](https://skillsmith.tech/prompts-to-skill-release/) | `npx skills add arm-pz/prompts-to-skill-release` |  |
| [`prompts-to-workflow`](https://skillsmith.tech/prompts-to-workflow/) | `npx skills add arm-pz/prompts-to-workflow` |  |
| [`publish-pipeline`](https://skillsmith.tech/publish-pipeline/) | `npx skills add arm-pz/publish-pipeline` |  |
| [`recruiter-lens`](https://skillsmith.tech/recruiter-lens/) | `npx skills add arm-pz/recruiter-lens` |  |
| [`release-gate-chair`](https://skillsmith.tech/release-gate-chair/) | `npx skills add arm-pz/release-gate-chair` |  |
| [`release-gate-ledger`](https://skillsmith.tech/release-gate-ledger/) | `npx skills add arm-pz/release-gate-ledger` |  |
| [`release-gate-validator`](https://skillsmith.tech/release-gate-validator/) | `npx skills add arm-pz/release-gate-validator` |  |
| [`replace-dead-tools`](https://skillsmith.tech/replace-dead-tools/) | `npx skills add arm-pz/replace-dead-tools` |  |
| [`sales-copy`](https://skillsmith.tech/sales-copy/) | `npx skills add arm-pz/sales-copy` |  |
| [`seo-polish`](https://skillsmith.tech/seo-polish/) | `npx skills add arm-pz/seo-polish` |  |
| [`seo-sweep`](https://skillsmith.tech/seo-sweep/) | `npx skills add arm-pz/seo-sweep` |  |
| [`session-retrace`](https://skillsmith.tech/session-retrace/) | `npx skills add arm-pz/session-retrace` |  |
| [`setup-claude-advisor`](https://skillsmith.tech/setup-claude-advisor/) | `npx skills add arm-pz/setup-claude-advisor` |  |
| [`ship-second-brain`](https://skillsmith.tech/ship-second-brain/) | `npx skills add arm-pz/ship-second-brain` |  |
| [`site-prompt`](https://skillsmith.tech/site-prompt/) | `npx skills add arm-pz/site-prompt` |  |
| [`skill-estate`](https://skillsmith.tech/skill-estate/) | `npx skills add arm-pz/caffeinity-skills --skill skill-estate` |  |
| [`skill-launch`](https://skillsmith.tech/skill-launch/) | `npx skills add arm-pz/skill-launch` |  |
| [`skill-to-mod`](https://skillsmith.tech/skill-to-mod/) | `npx skills add arm-pz/skill-to-mod` |  |
| [`solo-income-blueprint`](https://skillsmith.tech/solo-income-blueprint/) | `npx skills add arm-pz/solo-income-blueprint` | [v1.0.0](https://clawhub.ai/arm-pz/skills/solo-income-blueprint) |
| [`study-system`](https://skillsmith.tech/study-system/) | `npx skills add arm-pz/study-system` |  |
| [`tune-and-polish`](https://skillsmith.tech/tune-and-polish/) | `npx skills add arm-pz/tune-and-polish` |  |
| [`tune-and-ship`](https://skillsmith.tech/tune-and-ship/) | `npx skills add arm-pz/caffeinity-skills --skill tune-and-ship` |  |
| [`upstream-check`](https://skillsmith.tech/upstream-check/) | `npx skills add arm-pz/upstream-check` |  |
| [`upstream-polish`](https://skillsmith.tech/upstream-polish/) | `npx skills add arm-pz/upstream-polish` |  |
| [`verify-search-visibility`](https://skillsmith.tech/verify-search-visibility/) | `npx skills add arm-pz/verify-search-visibility` |  |
| [`workflow-router`](https://skillsmith.tech/workflow-router/) | `npx skills add arm-pz/caffeinity-skills --skill workflow-router` |  |
| [`agent-step-graph`](https://github.com/arm-pz/agent-step-graph) | `npx skills add arm-pz/agent-step-graph` | [v0.1.0](https://clawhub.ai/arm-pz/skills/agent-step-graph) |
| [`ai-consulting-proposal`](https://skillsmith.tech/ai-consulting-proposal/) | `npx skills add arm-pz/ai-consulting-proposal` | [v0.1.0](https://clawhub.ai/arm-pz/skills/ai-consulting-proposal) |
| [`remote-job-boards`](https://skillsmith.tech/remote-job-boards/) | `npx skills add arm-pz/remote-job-boards` | [v0.1.0](https://clawhub.ai/arm-pz/skills/remote-job-boards) |
| [`agent-use-case-triage`](https://skillsmith.tech/agent-use-case-triage/) | `npx skills add arm-pz/agent-use-case-triage` | [v0.1.0](https://clawhub.ai/arm-pz/skills/agent-use-case-triage) |
| [`agent-rule-eval`](https://skillsmith.tech/agent-rule-eval/) | `npx skills add arm-pz/agent-rule-eval` | [v0.1.0](https://clawhub.ai/arm-pz/skills/agent-rule-eval) |
| [`x-client-calendar`](https://skillsmith.tech/x-client-calendar/) | `npx skills add arm-pz/caffeinity-skills --skill x-client-calendar` | [listing](https://clawhub.ai/arm-pz/skills/x-client-calendar) |
| [`x-growth-post`](https://skillsmith.tech/x-growth-post/) | `npx skills add arm-pz/x-growth-post` | [v0.1.0](https://clawhub.ai/arm-pz/skills/x-growth-post) |
| [`aeo-loss-diagnosis`](https://skillsmith.tech/aeo-loss-diagnosis/) | `npx skills add arm-pz/aeo-loss-diagnosis` | [v0.1.0](https://clawhub.ai/arm-pz/skills/aeo-loss-diagnosis) |
| [`public-domain-match-cut`](https://skillsmith.tech/public-domain-match-cut/) | `npx skills add arm-pz/public-domain-match-cut` | [v0.1.1](https://clawhub.ai/arm-pz/skills/public-domain-match-cut) |

## The agents

Each agent runs one workflow and preloads the skills it needs. In Claude Code, ask for it by name
(`@caffeinity:seo-lead`) or let Claude delegate when a request fits its description.

| Agent | Workflow | Skills, in order |
| --- | --- | --- |
| `skill-builder` | Workflow 1 · build-a-skill: Build a skill and make it installable | draft-skill or prompts-to-skill → tune-skill → fix-skill-checks → plugin-directory-gate (optional) → prompts-to-skill-release → skill-to-mod |
| `discovery-lead` | Workflow 2 · get-found: Get a repo, skill or plugin found | findable → publish-pipeline → upstream-check → upstream-check (listing drift) → get-indexed |
| `release-gatekeeper` | Workflow 3 · launch-safely: Decide whether a site is safe to launch | web-preflight → pre-ship-security-red-team → pre-ship-performance-audit → release-gate-chair |
| `seo-lead` | Workflow 4 · grow-search-traffic: Grow organic search traffic | seo-crawl → keyword-guard → wordsmith → pre-ship-performance-audit / platform-content / get-indexed |
| `job-search-coach` | Workflow 5 · land-a-job: Land a job | recruiter-lens → applicant-kit → application-pilot → career-track |
| `decision-analyst` | Workflow 6 · decision-memo: Make a decision | research-brief → data-readout → crash-test or do-better → strategy-memo |
| `learning-coach` | Workflow 7 · learn-any-topic: Learn any topic | topic-primer → study-system → course-builder |
| `outbound-lead` | Workflow 8 · run-cold-outbound: Run cold outbound | cold-email-list-gate → cold-email-ops → sales-copy |
| `solo-launcher` | Workflow 9 · launch-a-product: Launch a one-person product | solo-income-blueprint → site-prompt → production-code → paper-trail → release-gate-chair → platform-content |
| `skill-maintainer` | Workflow 10 · maintain-skills: Maintain the skill family | tune-skill → prompts-to-skill-release → upstream-check → upstream-check (listing drift) |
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

Replace `wordsmith` with any of: `workflow-router`, `recruiter-lens`, `applicant-kit`, `topic-primer`, `application-pilot`, `do-better`, `keyword-guard`, `seo-crawl`, `web-preflight`, `findable`, `crash-test`, `pre-ship-performance-audit`, `pre-ship-security-red-team`, `release-gate`, `publish-release-gate`, `upstream-check`, `tune-skill`, `draft-skill`, `prompts-to-skill`, `prompts-to-skill-release`, `publish-pipeline`, `cold-email-ops`, `cold-email-list-gate`, `paper-trail`, `course-builder`, `agent-audit`, `skill-estate`, `tune-and-ship`, `skills-to-dynamic-workflow`, `x-growth-post`, `x-client-calendar`.

Most of those plugins live in their own repository; `workflow-router`, `paper-trail`, `course-builder`,
`agent-audit`, `skill-estate`, `tune-and-ship` and `x-client-calendar` live in this one, under
`plugins/`. `.claude-plugin/marketplace.json` lists every source. The `release-gate` plugin is built
from [arm-pz/release-gate-chair](https://github.com/arm-pz/release-gate-chair), and `skills-to-dynamic-workflow`
lives in [arm-pz/skills-to-dynamic-workflow](https://github.com/arm-pz/skills-to-dynamic-workflow). `x-growth-post` lives in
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
