# Workflows

The caffeinity workflows each have a number, a plain name and a goal, as in
"Workflow 3 · launch-safely: Decide whether a site is safe to launch". Other skills cite them by name; the
old ids W1 to W12 still resolve in `route_check.py`.

One section per workflow. Each table row is one step: the skill, what it receives, what it hands
on, and when the workflow stops there. `scripts/route_check.py` reads the skill names in backticks
from the second column, so keep one skill per row and mark optional steps with `(optional)`.
A row may name alternatives as `` `a` or `b` ``; either one satisfies the step.

Install any of them with `npx skills add arm-pz/<skill>`, except the ones that live in this repo
(`paper-trail`, `course-builder`, `skill-estate`, `tune-and-ship`, `agent-audit`, `x-client-calendar`, `fix-skill-checks` and this skill):
`npx skills add arm-pz/caffeinity-skills --skill <skill>`.

## Workflow 1 · build-a-skill: Build a skill and make it installable

| Step | Skill | Receives | Hands on | Stops when |
| --- | --- | --- | --- | --- |
| 1 | `draft-skill` or `prompts-to-skill` | a plain idea (draft-skill) or a list of prompts the user keeps pasting (prompts-to-skill) | a skill folder that passes `check_skill.py`, plus written test cases | the user has not confirmed the purpose and trigger phrases |
| 2 | `tune-skill` | the new folder and every sibling it touches | minimal edits, one owner per request, boundary pairs | two skills still claim the same request and the user has not picked an owner |
| 3 | `fix-skill-checks` | the tuned folder and Tier 1 JSON or local scanner setup | reviewed static findings, an exact before/after scorecard and test receipts | any unresolved finding or incomplete required scan |
| 4 | `plugin-directory-gate` (optional) | the reviewed folder and scorecard, if intended for the Claude plugin directory | GO or HOLD with rule evidence | HOLD |
| 5 | `prompts-to-skill-release` | the reviewed folder and its test cases | a zip, a version, a README, an install checklist, recorded test results | a test case fails and the user has not accepted it |
| 6 | `skill-to-mod` (optional) | a skill that must run at a fixed moment, such as before git push | a mod plugin, or a decision that a description is enough | — |

Before step 1, check whether the skill already exists: run `python3 overlap/skill_overlap.py check "<the idea>"` from the caffeinity plugin folder. It is a keyword match with no model, so it costs no tokens. It only warns: if it lists a close match, show it with the three choices (use it as is, fork it and tweak it where its license allows, or build anyway) and go on with step 1. Without the caffeinity plugin, skip the check.

`skill-launch` packages steps 1 and 2 with a discovery pass. Offer it when the user wants one
command; keep the steps visible when they want to stop between them. The `tune-skill-mod` and
`skill-release-mod` plugins hold `git push` and releases until tuning and release checks have run.

## Workflow 2 · get-found: Get a repo, skill or plugin found

| Step | Skill | Receives | Hands on | Stops when |
| --- | --- | --- | --- | --- |
| 1 | `findable` | the repo and what it does | `discovery-kit.md`: baseline, target queries, About, topics, README opening, site page, distribution list | the user has not approved public changes |
| 2 | `publish-pipeline` | the approved site page and the skill repo | a manifest entry, a generated page, both discovery indexes and the sitemap, deployed and verified | the build or the post-deploy proof fails |
| 3 | `upstream-check` | the folder of clones | push-state verdicts, clean repos pushed | a repo is behind or diverged |
| 4 | `upstream-check` | the owner and the site URL, after the push (its listing drift check only) | a drift table: names, stated counts, retired-host links | a source is unreadable (reported, not counted as agreeing) |
| 5 | `get-indexed` (optional) | the live site, when step 2 published new or changed pages | those pages sent to IndexNow, the sitemap resubmitted, and a short hand-submit list | a page is not live or cannot be indexed; send it back to `seo-crawl` |

`findable-polish` adds a wordsmith rewrite to step 1; `upstream-polish` runs steps 3 and 4 and adds one to their findings.

## Workflow 3 · launch-safely: Decide whether a site is safe to launch

| Step | Skill | Receives | Hands on | Stops when |
| --- | --- | --- | --- | --- |
| 1 | `web-preflight` | the live or staging URL of a site the user owns | one verdict per host: PASS, PASS WITH FIXES, BLOCK or INCONCLUSIVE | never; every lane runs and keeps its own verdict |
| 2 | `pre-ship-security-red-team` | the app's source and an isolated environment, never production | findings with evidence, and an untested list | never; the chair records it |
| 3 | `pre-ship-performance-audit` | the app's source and a build | measured before and after numbers per lane | never; the chair records it |
| 4 | `release-gate-chair` or `release-gate-ledger` or `release-gate-validator` | the three lane reports (the chair and the ledger can run the lanes themselves; the validator only reads existing reports) | one posture, HOLD or ready, computed by script | HOLD |

`ship-sentinel` or the `release-gate-mod` plugin can hold `git push` and deploy commands until
step 4 has run. Install those from the caffeinity-skills marketplace.

## Workflow 4 · grow-search-traffic: Grow organic search traffic

| Step | Skill | Receives | Hands on | Stops when |
| --- | --- | --- | --- | --- |
| 1 | `diagnose-search-visibility` | site, priority URLs, brand and customer queries, and available Search Console or AI evidence | baseline and evidence-backed findings with a repair owner and verification check | no fix is supported; preserve the baseline and name the missing evidence |
| 2 | `seo-crawl` | the owned site and the technical findings from step 1 | status, canonical and discovery evidence with stable finding IDs | a required check stays inconclusive |
| 3 | `keyword-guard` | the query baseline, titles, H1s, canonicals and sitemap inventory | a keyword ownership map with one owner per query | the user has not approved a map needed for copy changes |
| 4 | `wordsmith` | confirmed copy findings and the ownership map | titles, descriptions and text that address the task on the intended page | — |
| 5 | `pre-ship-performance-audit` (optional) | the site when speed or Core Web Vitals came up | measured fixes | — |
| 6 | `platform-content` (optional) | the owner pages and keyword map from step 3 | posts pointing back to the relevant pages | — |
| 7 | `get-indexed` (optional) | live changes that passed verification | submission results or the manual inspection list | the page is ineligible or the submission is unauthorized |
| 8 | `verify-search-visibility` | the diagnosis baseline and the changes that shipped | live verification and separate measurements for index state, search performance and AI citations | the follow-up window or comparable evidence is unavailable; record what remains pending |

Use `seo-sweep` for site repairs, `keyword-resolver` for competing pages, and `findable-polish` for
listing copy. For individual skill pages, use `check-skill-visibility` and then `fix-skill-visibility`.
A verified repair and a change in search visibility are separate outcomes.

## Workflow 5 · land-a-job: Land a job

| Step | Skill | Receives | Hands on | Stops when |
| --- | --- | --- | --- | --- |
| 1 | `recruiter-lens` | a resume, CV or LinkedIn profile, plus a job description if there is one | a screening verdict and a findings block | — |
| 2 | `applicant-kit` | the findings block, the resume and the job description | tailored bullets, summaries, a LinkedIn rewrite and interview answers, from experience the user already has | the user has not confirmed a claim it would otherwise invent |
| 3 | `application-pilot` | role criteria and the tailored material | a deduplicated shortlist, fit scores with evidence, and a tracker | it never submits; the user sends every application |
| 4 | `career-track` (optional) | an offer, a promotion case or a pivot | negotiation scripts, a positioning line and a 90-day plan | — |

## Workflow 6 · decision-memo: Make a decision

| Step | Skill | Receives | Hands on | Stops when |
| --- | --- | --- | --- | --- |
| 1 | `research-brief` | the question | a sourced brief with dated sources and named unknowns | — |
| 2 | `data-readout` (optional) | the user's own dataset, when there is one | findings with the business implication of each | — |
| 3 | `crash-test` or `do-better` | the brief and the decision to make (crash-test), or one artifact to make as good as possible (do-better) | a merged answer with a dissent log, or one winning draft | — |
| 4 | `strategy-memo` | the brief and the crash-tested option | a decision document: recommendation, risks and roadmap | — |

## Workflow 7 · learn-any-topic: Learn any topic

| Step | Skill | Receives | Hands on | Stops when |
| --- | --- | --- | --- | --- |
| 1 | `topic-primer` | a topic and the learner's level | teaching from foundations, concept by concept | — |
| 2 | `study-system` | the skill in progress | a practice routine, spaced repetition and a mastery check | — |
| 3 | `course-builder` (optional) | the component map, when the learner is a class or cohort rather than one person | outcomes, modules, aligned assessments and a time budget that pass `check_course.py` | an outcome is untaught or unassessed, or the plan is over its hours |

## Workflow 8 · run-cold-outbound: Run cold outbound

| Step | Skill | Receives | Hands on | Stops when |
| --- | --- | --- | --- | --- |
| 1 | `cold-email-list-gate` | a lead list and the ICP | a ten-row sample verdict: load or do not load | the list fails the gate |
| 2 | `cold-email-ops` | the gated list and a monthly send target | inbox and domain capacity, per-domain limits, a warmup and audit plan | — |
| 3 | `sales-copy` | the offer and the audience | the email sequence and landing copy | — |

## Workflow 9 · launch-a-product: Launch a one-person product

| Step | Skill | Receives | Hands on | Stops when |
| --- | --- | --- | --- | --- |
| 1 | `solo-income-blueprint` | the user's skills, time and budget | one business model, one offer and a 7-day launch plan | — |
| 2 | `site-prompt` | the offer as a website topic | one paste-and-build prompt for the site | — |
| 3 | `production-code` | the prompt or the code to finish | a complete, runnable artifact | — |
| 4 | `paper-trail` | the offer, the built site and what it collects, stores, shares and charges | privacy, terms, refund and cookie pages that pass `check_pages.py`, with open questions listed | a `[NEEDS: ...]` fact is unanswered, or a lawyer-review trigger applies |
| 5 | `release-gate-chair` | the built site with its policy pages; run Workflow 3 · launch-safely in full | HOLD or ready | HOLD |
| 6 | `platform-content` | the offer, the platform and the audience | a platform-native content pack | — |

## Workflow 10 · maintain-skills: Maintain the skill family

| Step | Skill | Receives | Hands on | Stops when |
| --- | --- | --- | --- | --- |
| 1 | `tune-skill` | every installed skill folder (or the open "Skill health" issue) and `health.json`; run `regress.py --baseline` | one minimal, evidenced fix per regression, each skill re-checked, the family re-regressed with no new findings | a fix needs two skills to change which request they own and the user has not picked the owner |
| 2 | `prompts-to-skill-release` (optional) | a fixed skill whose behaviour changed, with its trigger cases | a new version, changelog line and recorded test results | a trigger case fails and the user has not accepted it |
| 3 | `upstream-check` | the local skill clones after the fixes | what is unpushed, pushed when clean | a clone has diverged from its remote |
| 4 | `upstream-check` | the owner and the site URL, after the push (its listing drift check only) | whether the site, marketplaces and READMEs name and count the same skills | a source is unreadable (reported, not counted as agreeing) |

Run it on a schedule (the skills-site nightly health job opens the issue it starts from) or after
any batch of skill edits. Accept an intended change with `regress.py --write` (or `health.py --accept-all` in skills-site)
only after saying why in the PR.

This workflow is regression upkeep across the family. To take one published skill at a time through a
tune, a fact check against primary sources, a listing polish, a release and a confirmed live
page, use `tune-and-ship`; when nothing is to be released, `tune-and-polish` does the tune and the
listing.

## Workflow 11 · audit-agent-skills: Stand up or audit a set of agent skills

| Step | Skill | Receives | Hands on | Stops when |
| --- | --- | --- | --- | --- |
| 1 | `skill-estate` | an owner or org with a collection of skill repos | eight gated phases run in order, each handed to its owner skill, with PRs and a list of owner actions | a phase gate fails and the owner has not waived it |

`skill-estate` packages Workflow 2 · get-found, Workflow 3 · launch-safely, Workflow 10 · maintain-skills and the publishing setup into one run for a whole collection.
Use Workflow 10 · maintain-skills for weekly upkeep once the estate is set up.

## Workflow 12 · set-up-a-coding-agent: Set up a coding agent for a repo

| Step | Skill | Receives | Hands on | Stops when |
| --- | --- | --- | --- | --- |
| 1 | `portable-harness` or `harness-audit` | a repo with no agent rules yet and where the agent keeps going wrong (portable-harness), or an existing CLAUDE.md, AGENTS.md, hooks and tool config plus the project's past sessions (harness-audit) | working rules, map sections and guardrails written to the repo, or a ranked findings report with proposed diffs | the user has not approved the diffs |
| 2 | `setup-claude-advisor` (optional) | the Claude Code settings, subagents and CLI version, when plan quota is the constraint | model tiers per role, written to settings, subagent files and CLAUDE.md after a diff preview | the user has not approved the diff preview |
| 3 | `diagnose-usage` (optional) | the user's own `/usage` breakdown, when a session or day has already drained faster than expected | up to three ranked culprits with one fix each | — |
| 4 | `choose-effort` (optional) | the next large, long or unattended task, with the tiers from step 2 and the culprits from step 3 if they ran | an effort level, whether to fan out to subagents, goal mode, a workflow or an agent team, and when to check `/usage` | — |

Step 1 is one or the other: `portable-harness` writes a setup, `harness-audit` prunes one that has
grown. Come back to `harness-audit` once the repo has a few weeks of sessions to measure the rules
against. `consistent-code-review` reviews what the agent then writes, and `session-retrace` finds
the past session a finding points at; each is a single-skill request, not a step.
