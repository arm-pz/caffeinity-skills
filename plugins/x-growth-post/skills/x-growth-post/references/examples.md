# Examples

These are examples of the package, not posts to publish as they stand. Each
proof line was checked on 5 Dec 2026. Recount or reread the source before you
copy a number or a step count into a new draft. If you cannot, write
`[count — supply this]`.

Character counts are the pasted text, including line breaks and not a trailing
newline. Both parts of each example are under the 280-character standard-post
limit.

## Example 1. Lost prompts

**This is an example.**

Proof source: 72 files named `SKILL.md` under `plugins/caffeinity/skills/` in
arm-pz/caffeinity-skills, counted 5 Dec 2026. The post says "72 skills" for
that count.

**Pivot:** none. The post stays on lost prompts, then a file the agent can load, then the count of those files.

**Next step:** the reply. Without it the reader has nowhere to go.

**Ad-slot:** none. The post does not name Skillsmith. The URL in the reply is the mention the proof earns.

MAIN (253)

```
I kept pasting the same agent prompts, then lost them a week later.

One markdown file per workflow fixed that. The agent matches the description and loads the file.

72 skills in the bundle, counted in the repo on 5 Dec 2026.

The link is in the reply.
```

REPLY (60)

```
Star or fork it: https://github.com/arm-pz/caffeinity-skills
```

## Example 2. Lost the thread while building a skill

**This is an example.**

Proof source: Workflow 1 in
`plugins/workflow-router/skills/workflow-router/references/workflows.md`, read
5 Dec 2026. The table has four steps: `draft-skill` or `prompts-to-skill`,
`tune-skill`, `prompts-to-skill-release`, and `skill-to-mod` (only when the
skill must run at a fixed moment).

**Pivot:** none. The post stays on a lost thread, then one ordered path, then the step count.

**Next step:** the reply.

**Ad-slot:** none. No product name in the post, and no install command.

MAIN (269)

```
I kept losing the thread while building a skill. Draft in one chat, tune in another, and forget to package it.

One ordered path fixed that: draft, tune, package, and a mod only when the skill must run alone.

Four steps, written in the repo.

The link is in the reply.
```

REPLY (70)

```
The repo, to star or fork: https://github.com/arm-pz/caffeinity-skills
```

## Counterexample. Do not ship

**This is an example of a rejection, not a draft to revise in place.**

```
Agent skills are the future.

npx skills add arm-pz/caffeinity-skills
```

It fails the checklist: the install command is the call to action; there is no
felt pain, no reframe, and no true proof; there is no first reply; "the future"
is hype; the product is dropped in like an ad. A post that is only "Most
developer marketing is a feature list." fails the same way a bare observation
fails: no link and no next step.
