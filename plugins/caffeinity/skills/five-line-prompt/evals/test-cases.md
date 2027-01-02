# Trigger test cases

Status: **dry run 2026-12-31, by hand.** Each message was routed from the description alone. Nothing was triggered live.

| # | Message | Should trigger | Expected | Result |
| --- | --- | --- | --- | --- |
| 1 | "write something about our sale" | yes | triggers; maps Job, asks for the missing lines one at a time, returns a five-line prompt | pass |
| 2 | "How do I write a good prompt as a beginner?" | yes | triggers; explains the five lines and offers to build one from the user's own request | pass |
| 3 | "Why does ChatGPT give such vague answers? I just typed 'make a post'." | yes | triggers; shows which lines the request left out | pass |
| 4 | "What should a prompt include?" | yes | triggers; Job, Material, Reader, Shape with a number, Don'ts | pass |
| 5 | "Help me turn 'summarise the meeting' into a prompt I can paste." | yes | triggers; asks for Material, Reader, Shape and Don'ts | pass |
| 6 | "Can you help me finish my prompt? I have the job but not who it's for or how long." | yes | triggers; asks only for the missing lines | pass |
| 7 | "I'm new to Claude. Walk me through writing a better request for an email to my customers." | yes | triggers; beginner coaching through the five lines | pass |
| 8 | "Check that my prompt has all five lines and a number in the shape." | yes | triggers; runs check_five_lines.py | pass |
| 9 | "Here's my voice note transcript, I changed my mind halfway: turn it into a prompt for Cursor." | no | does not trigger; spoken ramble with corrections, use voice-to-brief | pass |
| 10 | "Check this AI answer against my notes and mark any made-up lines." | no | does not trigger; use made-up-line-spotter | pass |
| 11 | "Is it safe to paste this customer email into ChatGPT?" | no | does not trigger; use paste-safety-check | pass |
| 12 | "Coach me through turning my weekly notes into a short update for my manager." | no | does not trigger; use weekly-update-coach | pass |
| 13 | "Explain RAG to me like I'm not an engineer." | no | does not trigger; use rag-plain-english | pass |
| 14 | "Turn these saved prompts into a SKILL.md file." | no | does not trigger; use draft-skill or prompts-to-skill | pass |

8 should trigger, 6 should not.
