# Trigger test cases

Status: **dry run 2026-12-31, by hand.** Each message was routed from the description alone. Nothing was triggered live.

| # | Message | Should trigger | Expected | Result |
| --- | --- | --- | --- | --- |
| 1 | "Help me turn these messy notes into my weekly update for my manager." | yes | triggers; asks who reads it and how long, then drafts Done / Next / Blocked | pass |
| 2 | "Here are my notes from this week. Can you coach me to write a status update?" | yes | triggers; one question at a time | pass |
| 3 | "I need to write my Friday update but my notes are a mess." | yes | triggers; gets the notes, asks the reader | pass |
| 4 | "Write a weekly update for my client from these notes, and don't change any numbers." | yes | triggers; keeps numbers exactly, checks with the script | pass |
| 5 | "Can you help me practise writing a weekly work update with AI?" | yes | triggers; coaches, then teaches the 5-line prompt | pass |
| 6 | "Summarise my week for my boss from these notes." | yes | triggers; asks length, drafts from notes only | pass |
| 7 | "Make a short team update from my notes and flag anything that isn't in them." | yes | triggers; flags gaps | pass |
| 8 | "Check that the numbers in this weekly update draft match my notes." | yes | triggers; runs check_update.py | pass |
| 9 | "Turn this rough request into a good prompt: plan my team offsite." | no | does not trigger; five-line-prompt | pass |
| 10 | "Check this AI answer against my notes and mark which claims are made up." | no | does not trigger; made-up-line-spotter | pass |
| 11 | "Rewrite this update so it doesn't sound like ChatGPT." | no | does not trigger; straight-prose | pass |
| 12 | "Is it safe to paste these customer emails into ChatGPT?" | no | does not trigger; paste-safety-check | pass |
| 13 | "Explain RAG to me in plain English." | no | does not trigger; rag-plain-english | pass |
| 14 | "Write a Python script that sends a weekly report email." | no | does not trigger; coding task | pass |

8 should trigger, 6 should not.
