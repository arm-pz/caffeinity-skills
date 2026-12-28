# Trigger cases

Written, then read against the descriptions by hand (this skill's and the siblings'). No automated triggering loop was run, and none was executed in a live agent session. "Pass" means an agent reading only the descriptions would pick the expected skill.

| # | Message | Expected | Kind | Result (by hand) |
| --- | --- | --- | --- | --- |
| 1 | "Set up an AI visibility tracker for our brand across ChatGPT, Claude, Gemini and Perplexity." | ai-visibility-tracker | clear trigger, names the skill | pass |
| 2 | "Here are 40 buyer questions and our 5 competitors. Track every month whether AI assistants name us." | ai-visibility-tracker | clear trigger, inputs given | pass |
| 3 | "When buyers ask AI instead of Google, are we the answer or the footnote?" | ai-visibility-tracker | implicit trigger, source framing | pass |
| 4 | "Which sites do ChatGPT and Perplexity cite when they recommend competitors instead of us? I want a partnership and press list." | ai-visibility-tracker | implicit trigger, cited-domain to-do list | pass |
| 5 | "Log this week's AI answers and show our share of voice against last month." | ai-visibility-tracker | implicit trigger, monthly trend | pass |
| 6 | "Who wins instead of us in Gemini answers for these 30 questions?" | ai-visibility-tracker | implicit trigger, competitor wins | pass |
| 7 | "Run the same 50 buyer questions every Monday and judge the monthly trend, since answers wobble." | ai-visibility-tracker | clear trigger, cadence and wobble | pass |
| 8 | "Why does ChatGPT recommend Gusto instead of us for payroll? Open the cited pages and tell me the cause." | aeo-loss-diagnosis | boundary: diagnosing a loss | pass |
| 9 | "Diagnose my AEO losses and give me a ranked fix list with evidence." | aeo-loss-diagnosis | boundary: fix list per lost question | pass |
| 10 | "Crawl our site and check canonicals, robots.txt and sitemap coverage." | seo-crawl | boundary: technical site crawl | pass |
| 11 | "Find keyword ideas and search volumes for CRM software." | none of this skill (keyword research) | boundary: generic SEO keyword research | pass |
| 12 | "Did AI citations of our pricing page go up after we shipped the fix last week?" | verify-search-visibility | boundary: measuring after a fix | pass |
| 13 | "Our tracker shows we lose q04, q11 and q19 every month. Work out why for each one." | aeo-loss-diagnosis, using the tracker log as input | handoff after tracking | pass |
| 14 | "Write the YouTube explainer script for the question we keep losing." | none of this skill (content writing) | near miss: making the content | pass |

Positives: 7. Negatives and boundaries: 7.
