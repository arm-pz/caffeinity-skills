# Test cases: localize-document

## Executed (2026-11-13)

Claude Code 2.1.323, skill installed in a fresh project next to other skills (docx, pptx, xlsx, pdf, design, searchfit-seo, remotion), each prompt sent with `claude -p` in a new session; first Skill call recorded.

| Prompt | Expected | Loaded | Result |
| --- | --- | --- | --- |
| Translate this deck for our German clients, it's sales.pptx. | should load | localize-document | pass |
| We're pitching in Japan next week and proposal.docx needs to work for readers there. | should load | localize-document | pass |
| Make a Mexican Spanish version of our onboarding.docx. | should load | localize-document | pass |
| How do you say 'see you soon' in Italian? | should not load | none | pass |

**4 pass, 0 fail.**

## Reviewed only (read from descriptions, not executed)

| # | Type | Message | Expected | Result |
|---|---|---|---|---|
| 1 | C | "Translate this deck for our German clients" (+ .pptx) | localize-document | pass |
| 2 | C | "Localize this Word doc for Mexico" | localize-document | pass |
| 3 | C | "French-Canadian version of this brochure.docx" | localize-document | pass |
| 4 | I | "We're pitching in Japan next week, this proposal.docx needs to work there" | localize-document | pass |
| 5 | I | "Can our Spanish office use this onboarding deck?" | localize-document | pass |
| 6 | N | "Translate my website into Spanish with hreflang" | searchfit-seo:content-translation | pass |
| 7 | N | "How do you say 'see you soon' in Italian?" | none (answer inline) | pass |
| 8 | N | "Translate this PDF" | pdf (not covered) | pass |
