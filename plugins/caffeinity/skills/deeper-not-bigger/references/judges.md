# Choosing the outside judge

A judge is outside when it can say "wrong" without asking you or the user. Test it with one question: if the work were wrong, would this look any different? If not, choose another.

| Task | Judge that works | Looks like a judge, is not |
| --- | --- | --- |
| Code | Existing test suite, a type checker, a reproduction that failed before | Tests you wrote after the code, to match it |
| Data analysis | Control totals from the source system, a held-out period, a second dataset | Re-reading your own query |
| Research, factual writing | The primary document for each claim, opened and matched | Two articles that repeat one source |
| Forecast or estimate | Backtest on a period you did not look at | A confidence percentage you made up |
| Web page | Lighthouse, axe, an HTML validator, a real device | "Looks clean" |
| Skill or prompt | A validator, a real installer, unseen inputs with known answers | Asking the model whether the prompt is good |
| Sales, outreach | Replies, bookings, payments | An imagined customer |
| Legal, medical, tax, safety | A qualified person | Any automated check on its own |

Several judges answer later: replies, sales, search traffic. Name the date and the number to look at, and close as unproven for now.

## Not outside

The model that did the work, another model or subagent, and the user's approval. A second model can find mistakes and is worth using for that. It shares too many blind spots to have the final word. The user can accept the work, which is a decision and not a measurement.

## When there is none

1. Look for a smaller claim that can be checked. "The letter persuades" cannot be checked today. "Every figure in it matches the annual report" can.
2. If one exists, make it the check and say which part of the work it leaves uncovered.
3. If not, write `Judge: none available`, finish the work and close as unproven.

Do not keep hunting. In the test described in `evidence.md`, insisting on an outside judge with no tools to run one produced a timeout and invented output.
