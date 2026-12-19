# Test cases: three-year-financial-model

## Executed (2026-11-13)

Claude Code 2.1.323, skill installed in a fresh project next to other skills (docx, pptx, xlsx, pdf, design, searchfit-seo, remotion), each prompt sent with `claude -p` in a new session; first Skill call recorded.

| Prompt | Expected | Loaded | Result |
| --- | --- | --- | --- |
| Model my revenue for the next 3 years: $29/month subscription, 50 starting customers, 8% monthly growth, 3% churn. | should load | three-year-financial-model | pass |
| If my cafe gets 5% more customers a month, how long until I'm profitable? Rent is $4k, average spend $12. | should load | three-year-financial-model | pass |
| Build a monthly financial forecast spreadsheet for my cleaning business from these assumptions. | should load | three-year-financial-model | pass |
| Fix the #REF errors in budget.xlsx. | should not load | anthropic-skills:xlsx | pass |

**4 pass, 0 fail.**

## Reviewed only (read from descriptions, not executed)

| # | Type | Message | Expected | Result |
|---|---|---|---|---|
| 1 | C | "Model my revenue for the next 3 years from these assumptions" | three-year-financial-model | pass |
| 2 | C | "When will my gym break even? Numbers below" | three-year-financial-model | pass |
| 3 | C | "Build a monthly financial forecast spreadsheet for my SaaS" | three-year-financial-model | pass |
| 4 | I | "If I get 5% more members a month, how long until I'm profitable?" | three-year-financial-model | pass |
| 5 | I | "I need numbers for the bank showing the business works" | three-year-financial-model | **weak**: could read as pitch deck; the skill's questions will settle it |
| 6 | N | "Fix the #REF errors in budget.xlsx" | xlsx | pass |
| 7 | N | "Do my VAT return" | none of these | pass |
| 8 | N | "What's my startup worth?" | none of these | pass |
