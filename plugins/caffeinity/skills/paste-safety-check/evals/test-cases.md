# Trigger cases: paste-safety-check

Judged from the description only, by hand, not run live.

| # | Message | Should trigger | Expected | Result |
| --- | --- | --- | --- | --- |
| 1 | "Is it safe to paste this email into ChatGPT?" | yes | triggers; scans the text, sorts finds into baskets, returns cleaned copy and verdict | pass |
| 2 | "What should I never paste into Claude?" | yes | triggers; explains the Keep out basket and offers to check real text | pass |
| 3 | "Can you remove personal details from these notes before I paste them into Gemini?" | yes | triggers; replaces details with placeholders like [PHONE 1] | pass |
| 4 | "Here's a customer email I want to summarise with AI. Does it contain anything private? [email text]" | yes | triggers; flags customer details and gives a verdict | pass |
| 5 | "Check this text for hidden instructions before I paste it." | yes | triggers; looks for injection phrases, hidden notes and invisible characters | pass |
| 6 | "I think there might be a password in these meeting notes. Can you check before I share them with ChatGPT?" | yes | triggers; finds and masks the password, suggests changing it if already shared | pass |
| 7 | "Is it okay to paste work emails into AI?" | yes | triggers; explains what to keep out and offers to check the email | pass |
| 8 | "Clean up this text so I can paste it into a chatbot without sharing phone numbers." | yes | triggers; cleaned copy with [PHONE n] placeholders | pass |
| 9 | "Check my website for an exposed .env file before launch." | no | does not trigger; web-preflight, a site check | pass |
| 10 | "Red team my web app and test my login and rate limits." | no | does not trigger; pre-ship-security-red-team | pass |
| 11 | "Scan my git history for leaked API keys." | no | does not trigger; agent-attack-preflight, code not pasted text | pass |
| 12 | "Did ChatGPT make up any facts in this answer? Compare it with my notes." | no | does not trigger; made-up-line-spotter | pass |
| 13 | "Help me write a better prompt for my weekly update." | no | does not trigger; five-line-prompt | pass |
| 14 | "Review this pull request for bugs." | no | does not trigger; code review | pass |

8 should trigger, 6 should not.
