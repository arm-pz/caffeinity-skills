# Trigger test cases

Status: **dry run 2026-12-31, by hand.** Each message was routed from the description alone. Nothing was triggered live.

| # | Message | Should trigger | Expected | Result |
| --- | --- | --- | --- | --- |
| 1 | "What is RAG? I'm not technical." | yes | triggers; checks what they know, then closed book vs open book | pass |
| 2 | "Can you explain retrieval in plain English?" | yes | triggers; looking up your pages first [retrieval] | pass |
| 3 | "Why does AI need my documents?" | yes | triggers; pasting notes is handing it the binder page | pass |
| 4 | "Do I need to code to use RAG?" | yes | triggers; no, shows the open-book habit in a normal chat app | pass |
| 5 | "Explain RAG to me like I'm a beginner, one question at a time." | yes | triggers; lesson flow, one question per turn | pass |
| 6 | "I keep seeing RAG explained for developers. Can you teach it simply with my own notes?" | yes | triggers; picture plus hands-on exercise | pass |
| 7 | "What's the difference between a closed-book and open-book answer from ChatGPT?" | yes | triggers; the core picture | pass |
| 8 | "Teach me what RAG means and let me try it with my notes." | yes | triggers; lesson then exercise | pass |
| 9 | "Here's the answer ChatGPT gave me and my notes. Mark each line as in the notes, not in the notes, or contradicts the notes." | no | does not trigger; made-up-line-spotter | pass |
| 10 | "Teach me photography from zero, one concept at a time." | no | does not trigger; topic-primer | pass |
| 11 | "Build a RAG pipeline with embeddings and a vector database in Python." | no | does not trigger; developer build work | pass |
| 12 | "Turn my rough request into a five-line prompt." | no | does not trigger; five-line-prompt | pass |
| 13 | "Check this text for passwords and personal details before I paste it." | no | does not trigger; paste-safety-check | pass |
| 14 | "Help me turn my weekly notes into a short update for my manager." | no | does not trigger; weekly-update-coach | pass |

8 should trigger, 6 should not.
