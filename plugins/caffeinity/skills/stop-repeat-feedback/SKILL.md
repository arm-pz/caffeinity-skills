---
name: stop-repeat-feedback
description: Turns feedback someone has had to give twice into lessons that the next task must pass, so the same correction is not needed a third time. Loads the lessons that apply before work starts, writes pass or fail checks first, has a different agent check the exact files, repairs for at most three rounds, and uses a script to answer READY, HOLD or STOP. Use when someone says "I keep telling you the same thing", "stop making me repeat myself", "you broke this again", "make the learning stick", "don't call it done until someone else has checked it", or wants several agents to work without babysitting. Not for reviewing a pull request (use consistent-code-review), testing whether one written rule changes an agent's behavior (use agent-rule-eval), scoring a skill or loop over repeated trials (use skill-eval-suite), or a pre-launch website check (use release-gate-chair).
---

# stop-repeat-feedback

A note that says "remember this" changes nothing by itself. Agents read it, agree, and make the same mistake. Here each correction becomes something the next task has to pass, and a script decides whether it did.

Two files, kept together in the project:

- `lessons.jsonl`: one lesson per line. It outlives the task.
- `task.json`: the record for the task in hand. Field by field in `references/records.md`; open it before writing either file.

The first time, create an empty `lessons.jsonl`. Run every command below from the folder that holds these two files. `SKILL_DIR` stands for this skill's own folder.

## Before the work

1. **Load the lessons.** Pick the scopes the task touches, then run:

       python SKILL_DIR/scripts/feedback_gate.py load lessons.jsonl --scope SCOPE

   Lessons scoped `all` always load. Read the brief, the earlier feedback and the decisions as well. If two instructions conflict, the person's latest words win; if that does not settle it, ask.
2. **Write the outcome and the checks before building.** One sentence for the outcome, then three to six checks that can fail. Prefer a command. Where only judgement will do ("a beginner knows what to tap"), write what the reviewer must do and see. A check written after the work tends to describe the work.
3. **Name the builder and a different reviewer.** The reviewer is another agent, a fresh session or a person. If none is available, carry on and record it as a gap that blocks.

## During the work

4. **Build, then run every check on the real result.** Open the page, send the test message, run the file. Record what you saw. Something you did not test is a gap, never a pass.
5. **Hand over the exact version.** List every file you made, plus any script or saved copy that the checks use, and put the output of the first command under `files` in `task.json`. The second prints the revision that every result must carry:

       python SKILL_DIR/scripts/feedback_gate.py hash FILE...
       python SKILL_DIR/scripts/feedback_gate.py revision task.json --lessons lessons.jsonl

   Give the reviewer the brief, the files, the checks and the lessons. Hold back your own opinion of the work until they have written theirs.
6. **The reviewer tries to break it.** They repeat each check themselves and write their own result and evidence. "Looks good" is not a result.
7. **Run the gate.**

       python SKILL_DIR/scripts/feedback_gate.py gate task.json --lessons lessons.jsonl --run

   `--run` executes the commands stored in both files, so read them first and never use it on records from a source you do not trust. Without it, anything with a command stays on HOLD.

| Verdict | Exit | Do this |
| --- | --- | --- |
| READY | 0 | Hand it over, with the known gaps listed |
| HOLD | 10 | Fix the listed problems, add one to `round`, hash again, review again |
| STOP | 11 | Rounds are used up or a gap needs a person. Say exactly what is needed and from whom |

A changed file, check, gap or lesson cancels the review, because the reviewer checked something else. Do not edit the record to get past a HOLD.

## After the work

8. **Save the lesson.** Add one when a person repeats a correction, or a check or reviewer catches a real failure. Write the rule in a sentence, the narrowest scope that fits, and the evidence. One project's taste is not a rule for everything, so use `all` only when the person said it applies everywhere.
9. **Give it a check and a control where you can.** The check runs against the live file and exits 0. The control runs the same check against a saved copy of the old mistake and must exit 1. Without a control, nobody knows whether the check can see the problem.
10. **Retire, don't delete.** When a lesson no longer holds, set `retired` to who decided and why. Only the person who gave the feedback can retire it.

## Report

Four lines: what was loaded, what was run, the verdict with open problems, and any lesson added. Scores out of 10 can go in as a comment. They never decide the verdict, because agents can talk a score up.

READY means the checks passed. It does not permit publishing, sending, merging or spending.

## What this cannot do

- It cannot make an agent run it. Put the gate in CI, a hook or a scheduled job if it must not be skipped.
- It cannot wake another agent. That needs a schedule or a trigger in the tool you use.
- It notices project files, folders and Python modules that a command names but `files` leaves out. It cannot see what those load in turn, so list that yourself.
- It cannot tell whether written evidence is true, or whether two names are two reviewers. Commands are rerun; judgement is taken on trust.

A full example, including the version that fails, is in `examples/first-try/`. Read it the first time you use this.
