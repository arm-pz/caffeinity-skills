# Test cases: pitch-deck-from-notes

## Executed (2026-11-13)

Claude Code 2.1.323, skill installed in a fresh project next to other skills (docx, pptx, xlsx, pdf, design, searchfit-seo, remotion), each prompt sent with `claude -p` in a new session; first Skill call recorded.

| Prompt | Expected | Loaded | Result |
| --- | --- | --- | --- |
| Make a pitch deck from my notes for investors: we sell compost bins to cafes, 40 customers, raising $300k. | should load | pitch-deck-from-notes | pass |
| I need slides for the bank loan meeting next week, my notes are in notes.txt. | should load | pitch-deck-from-notes | pass |
| We're raising $500k next month and all I have is this messy doc of founder notes. | should load | pitch-deck-from-notes | pass |
| Change the font on slide 4 of deck.pptx to Arial. | should not load | anthropic-skills:pptx | pass |

**4 pass, 0 fail.**

## Reviewed only (read from descriptions, not executed)

| # | Type | Message | Expected | Result |
|---|---|---|---|---|
| 1 | C | "Make a pitch deck from my notes for investors" | pitch-deck-from-notes | pass |
| 2 | C | "I need slides for the bank loan meeting, notes attached" | pitch-deck-from-notes | pass |
| 3 | C | "10-slide deck for a partner meeting from these bullet points" | pitch-deck-from-notes | pass |
| 4 | I | "We're raising $500k next month and I only have this messy doc" | pitch-deck-from-notes | pass |
| 5 | I | "Turn my founder notes into something I can email to a VC" | pitch-deck-from-notes | pass |
| 6 | N | "Change the font on slide 4 of deck.pptx" | pptx | pass |
| 7 | N | "Make a 30-slide conference talk on AI" | pptx / Slides type | pass |
| 8 | N | "Extract the text from this pitch deck .pptx" | pptx | pass |
