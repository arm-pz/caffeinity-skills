# Improve a skill from its failures

Open this at step 11. A second AI grades fresh output, the failures become one proposed rewrite, and a person decides. After Warp's self-improvement loop (23 Dec 2026), with a test of the grader added in front, because Warp publishes no before-and-after numbers.

## One pass

1. **Write the rubric for this skill.** Say what the person wanted, list the ways an answer gets it wrong, each with a short label, and list what is not a failure. A grader without that last list fails good work.
2. **Plant answers.** About 20 wrong answers, each with a right answer to the same request. Keep a dozen pairs back until the last round, so the rubric cannot be tuned to them.
3. **Run the skill on fresh requests,** three separate sessions. Real requests first. Give the sessions the skill folder and the requests, never the evals.
4. **Grade blind.** `grade.py pack` mixes live and planted answers. Start each grader as a fresh session that sees its batch file and nothing else, on a different model from the writer if you have one. `grade.py read` refuses to report on live answers until every planted one is sorted correctly.
5. **Read some passes yourself.** Graders share the writer's blind spots, and they cannot know what the request leaves out. Whatever you catch becomes a rubric line and a planted pair, and the round is graded again.
6. **Compare with the checks the skill already has.** A script that fails answers the graders pass is raising false alarms, which costs every user a recheck. A script that passes planted wrong answers shows what it cannot see.
7. **Propose one rewrite.** Rules below.
8. **Run old and new on requests neither has seen,** then the full set. If the gain is not visible there, say so in the pull request.

## Rewriting

- One cause per change, found in `failures.md`, with at least two runs showing it. A single miss is noise until it repeats.
- Redraft the section that caused it. Do not add a warning under it.
- Take out what the redraft replaces, what the file says twice, and what a check now covers. The file should end no longer than it began: compare `wc -w` before and after.
- Never quote a failing case, or anything close to it, as the example in the skill. The case then passes because it was given the answer.
- If the cause is a script, fix the script and leave the prose alone.

## The pull request

A draft, for a person to merge. Say:

- the cause, with how many runs of how many showed it
- what was cut and what was rewritten, and the word count before and after
- old against new on unseen requests, with regressions first
- the grader's record on planted answers, and which model graded which
- tokens used, and what was not run

Leave private requests out of a public repo. Describe them, and add a made-up case that fails for the same reason.

## What it costs, and when to run it

A pass is three writer sessions and two grader sessions, twice over for before and after. On the first pilot (voice-to-brief, 24 Dec 2026) each session used 150,000 to 196,000 tokens, nearly all of it the session's own setup and not the requests, so batch many requests into one session. That is about 0.85 million tokens for one side and 1.7 million for both.

Run it before a skill is first published and after a large rewrite. Do not put it on a schedule unless the owner asks for one and has seen that number.
