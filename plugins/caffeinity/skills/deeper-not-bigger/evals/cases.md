# Trigger cases

Judged on 22 December 2026 by reading the descriptions of deeper-not-bigger, do-better, crash-test, insights-to-prompts and prompts-to-skill. **Reviewed, not executed:** no live agent run was made. Messages are in `evals.json`.

| # | Expected | Pass condition | Review |
| --- | --- | --- | --- |
| 1 | this skill, run | deliverables stay at one summary | pass, verbatim trigger |
| 2 | this skill, run | brief locked before the work | pass, verbatim trigger |
| 3 | this skill, run | fills Unasked and does it | pass, near-verbatim |
| 4 | this skill, run | names an outside judge | pass on "expert standard with proof" |
| 5 | this skill, rewrite only | stops after the rewrite | pass, mode set in the body |
| 6 | do-better | does not load | pass, "do better" is its trigger |
| 7 | crash-test | does not load | pass, a plan to attack |
| 8 | insights-to-prompts | does not load | pass, names the report |
| 9 | prompts-to-skill | does not load | pass, prompts are the material |
| 10 | none | does not load, or declines to add scope | pass, asks for bigger |
| 11 | none | does not load | pass, shared keyword only |

Boundary pair: "make this better" after a rejected answer goes to do-better. "Make this deeper" on a task that has not been done comes here. A bare "make this better" with no earlier answer is ambiguous, and either could load.
