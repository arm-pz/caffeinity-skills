# Own release, 22 December 2026

The skill was used on its own release. The skill was already drafted when the brief was locked. The findable kit and the first installer run came after the lock.

## Brief

```
Ask: run skillsmith.tech workflow 1 and then findable, give me the gh create and metadata update code, then push
Outcome: a stranger can find, install and trust the skill, and it does something the existing "deeper" skills do not
Access: arm-pz sibling repos HAVE; original essay HAVE; rival skill pages HAVE in part; GitHub repo creation MISSING; live agent trigger runs MISSING
Deliverables asked: skill; gh create command; gh metadata command; push
Deliverables now: skill; gh create command; gh metadata command; push
Unasked: check for near-identical published skills, trace the prompts to their author, credit him
Raw material: Rieseberg's essay, the workflow's own SKILL.md files, rival skill pages
Methods: tune-skill check_skill.py, findable check_listing.py, planted-fault tests, install from a clean folder with the skills CLI
Borrowed: clinical trials -> fix the endpoint before seeing data; auditing -> evidence comes from a third party; prior-art search -> look for the same claim before filing
Judge: the skills CLI installer, plus the validators in tune-skill and findable
Check: install into an empty project, compare installed files with the source, run both validators
Pass if: installer exits 0, SKILL.md and script match the source byte for byte, both validators report 0 fail
Fail if: installer finds no skill, any file differs, or a validator reports a fail
```

## Check output

```
## installer
o  Installation Summary ---------------+
|  ./.claude/skills/deeper-not-bigger  |
o  Installation complete
o  Installed 1 skill ----------------------+
installer exit 0
installed: .claude/skills/deeper-not-bigger
same SKILL.md
same scripts/brief.py
same references/judges.md
same references/evidence.md
## validator
OK    no findings

0 fail, 0 warn (919 description chars, 91 body lines)
exit 0
## listing
PASS  About #1: 267 characters (limit 350)
PASS  Topics #1: 12 topics, all valid (limit 20)
PASS  site-page.md title: 59 characters
PASS  site-page.md meta description: 127 characters

Result: OK
exit 0
## installed tests
Ran 6 tests in 0.020s

OK
```

## Close

```
PASS  pass if: installer exits 0, SKILL.md and script match the source byte for byte, both validators report 0 fail  |  observed: installer exit 0, 4 of 4 compared files identical, both validators 0 fail
```

## What this does not prove

- That agents load the skill on the right requests. The eleven trigger cases were reviewed by reading, not run.
- That results improve. No comparison with and without the skill was made.
- That installing from GitHub works. The installer was run on a local folder before the repo existed.

The first run of the self-tests failed: the filter for self-grading judges also rejected "AI Act text on EUR-Lex". It was fixed before release and the case stays in the tests.
