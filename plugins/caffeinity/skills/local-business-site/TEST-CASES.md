# Test cases: local-business-site

## Executed (2026-11-13)

Claude Code 2.1.323, skill installed in a fresh project next to other skills (docx, pptx, xlsx, pdf, design, searchfit-seo, remotion), each prompt sent with `claude -p` in a new session; first Skill call recorded.

| Prompt | Expected | Loaded | Result |
| --- | --- | --- | --- |
| I run a dog grooming salon in Bristol and need a simple website with our prices and opening hours. | should load | local-business-site | pass |
| Customers keep asking for our prices, I need somewhere online to send them. We're a small bakery in Leeds. | should load | local-business-site | pass |
| Turn this flyer text into a website for our dental clinic: Smile Dental, Main St, open Mon-Fri 8-5, checkups $60. | should load | local-business-site | pass |
| My SaaS homepage looks generic and templated, give it a more distinctive look. | should not load | anthropic-skills:design-taste-frontend | pass |

**4 pass, 0 fail.**

## Reviewed only (read from descriptions, not executed)

| # | Type | Message | Expected | Result |
|---|---|---|---|---|
| 1 | C | "Build a website for Rosa's Bakery in Leeds, prices and hours below" | local-business-site | pass |
| 2 | C | "Make a landing page for my barbershop with our opening times" | local-business-site | pass |
| 3 | C | "Turn this flyer text into a website for our dental clinic" | local-business-site | pass |
| 4 | I | "Customers keep asking for our prices, I need somewhere online to send them" | local-business-site | pass |
| 5 | I | "I fix bikes in Riverton and have no web presence, can you sort that?" | local-business-site | pass |
| 6 | N | "My homepage looks generic, make it look less templated" | design-taste-frontend | pass |
| 7 | N | "Build a Shopify store with checkout" | none of these | pass |
| 8 | N | "Design a dashboard UI for my SaaS app" | frontend-design | pass |
