# Trigger test cases

Status: **dry run 2026-12-31, by hand.** Each message was routed from the description alone. Nothing was triggered live.

| # | Message | Should trigger | Expected | Result |
| --- | --- | --- | --- | --- |
| 1 | "Here's an AI summary of my meeting and my notes. Can you check if it made anything up?" | yes | triggers; splits the summary into claims and marks each against the notes | pass |
| 2 | "Check this answer against my notes and tell me which lines aren't in them." | yes | triggers; marks each claim and quotes matching note lines | pass |
| 3 | "Before I send this AI-written update to my boss, can you check it line by line against my weekly notes?" | yes | triggers; marks claims, hand-check list most important first, tally | pass |
| 4 | "Why does ChatGPT make things up? Here's what it wrote and here are my notes." | yes | triggers; explains briefly, then marks each claim against the notes | pass |
| 5 | "Did the AI add facts that weren't in my notes? Answer: ... Notes: ..." | yes | triggers; marks unsupported lines 'not in the notes' | pass |
| 6 | "Spot the made-up lines in this AI answer using the sources I pasted." | yes | triggers; uses pasted sources as the only yardstick | pass |
| 7 | "The AI said we closed 12 tickets but I think my notes say something else. Check it." | yes | triggers; compares the number with the notes and marks contradiction if different | pass |
| 8 | "Can you verify each sentence of this summary against the document I gave it?" | yes | triggers; one mark per claim with quotes | pass |
| 9 | "Is it true that the Great Wall is visible from space? Find sources." | no | does not trigger; truth in the world from public sources, research-brief | pass |
| 10 | "Help me write my weekly status update from these notes." | no | does not trigger; writing the update, weekly-update-coach | pass |
| 11 | "Turn my rough request into a good five-line prompt." | no | does not trigger; writing the prompt, five-line-prompt | pass |
| 12 | "Is it safe to paste this customer email into ChatGPT?" | no | does not trigger; private details before pasting, paste-safety-check | pass |
| 13 | "What is RAG? Explain it simply." | no | does not trigger; explaining retrieval, rag-plain-english | pass |
| 14 | "Rewrite this paragraph so it sounds less like AI." | no | does not trigger; style editing, straight-prose | pass |

8 should trigger, 6 should not.
