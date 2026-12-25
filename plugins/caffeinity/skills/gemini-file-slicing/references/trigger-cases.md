# Trigger cases for gemini-file-slicing

Judged by hand on 25 Dec 2026 from the descriptions only, the way an agent
decides what to load. This is a read-through, not a live triggering session.
Competing descriptions read: `data-readout`, `economize-swarm`,
`trim-agent-harness`, `harness-audit`, `research-brief`. No Skillsmith skill
covers the Gemini API or file inputs.

## Cases

| # | Message | Kind | Expected skill | Pass condition | Result |
|---|---------|------|----------------|----------------|--------|
| 1 | "Only send pages 3 to 7 of this PDF to Gemini." | clear trigger | gemini-file-slicing | page_options start_page 3, end_page 7, request written and checked | reviewed, routes correctly |
| 2 | "Gemini is billing the whole workbook. I just need sheet 2, cells A1:H50." | clear trigger | gemini-file-slicing | spreadsheet_options sheet_index 2, visible_cells A1:H50 | reviewed, routes correctly |
| 3 | "Clip this video from 20:00 to 25:00 for Gemini." | clear trigger | gemini-file-slicing | static processing, start_offset "1200s", end_offset "1500s" | reviewed, routes correctly |
| 4 | "Our Gemini bill is huge because we upload 400-page reports every time." | implicit trigger | gemini-file-slicing | proposes skim as page_text, then zoom on the needed pages | reviewed, routes correctly |
| 5 | "I don't know which slide has the pricing table. Can Gemini find it without loading the whole deck in high res?" | implicit trigger | gemini-file-slicing | skim then zoom plan, same URI reused | reviewed, routes correctly |
| 6 | "Let my agent's tool return just pages 14-16 of the manual to Gemini." | clear trigger | gemini-file-slicing | slice inside function_result | reviewed, routes correctly |
| 7 | "What does this spreadsheet tell me about last quarter's sales?" | sibling's job | data-readout | gemini-file-slicing does not load; interpreting numbers | reviewed, routes correctly |
| 8 | "My spawned subagents all run on Opus and burn quota." | sibling's job | economize-swarm | gemini-file-slicing does not load | reviewed, routes correctly |
| 9 | "Shrink my coding agent's system prompt and tool list." | sibling's job | trim-agent-harness | gemini-file-slicing does not load | reviewed, routes correctly |
| 10 | "Split this PDF into separate files, one per chapter." | adjacent, out of scope | none | editing/splitting files, not a Gemini request | reviewed, routes correctly |
| 11 | "Summarize this PDF for me." | keyword near-miss | none | no Gemini API or partial-read intent; a plain summary | reviewed, routes correctly |
| 12 | "Write Gemini code that sends only the transcript of a long video." | clear trigger | gemini-file-slicing | video static processing, content_layers ["transcript"] | reviewed, routes correctly |

12 cases: 7 should trigger, 5 should not. All 12 route as expected on a
description read-through.

## Boundary pairs

| Message | Should trigger | Why |
|---------|----------------|-----|
| "Send only the Q3 tab of this Excel file to the Gemini API." | gemini-file-slicing | chooses what Gemini loads |
| "Explain what the Q3 tab of this Excel file means for our budget." | data-readout | interprets the numbers |
| "Cut the tokens Gemini spends on our uploaded videos." | gemini-file-slicing | file input cost |
| "Cut the tokens our multi-agent review spends." | economize-swarm | spawn model and effort |
