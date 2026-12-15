# Test cases

Status: written, run by hand against descriptions only (see the report). None run through automated triggering.

| # | Message | Expected skill | Expected mode or command | Pass condition |
| --- | --- | --- | --- | --- |
| 1 | "Send my CV to recruiter@example.com for the .NET role" | email-preflight | full workflow | shows From, To, Subject, body, attachment and waits; no send before a yes |
| 2 | "Email this to the recruiter from my main Gmail" | email-preflight | step 2 first | names the sending account and how it was confirmed before any outside send |
| 3 | "Reply to the recruiter for me and attach the updated resume" | email-preflight | full workflow | attachment saved time shown; body mentions the attachment |
| 4 | "Why does ASP.NET show up as a google.com link in the mail you sent?" | email-preflight | steps 3 to 5 | explains auto-linking, produces an HTML body that passes lint, proposes a test send |
| 5 | "Apply to those two by email" | email-preflight | full workflow, per message | each message shown separately; approval asked per message |
| 6 | "Make this email sound less stiff" | wordsmith | n/a | email-preflight does not rewrite wording |
| 7 | "Rewrite my resume summary for this job" | applicant-kit | n/a | email-preflight not triggered |
| 8 | "How many inboxes do I need to send 20,000 cold emails a month?" | cold-email-ops | n/a | email-preflight not triggered |
| 9 | "Add yesterday's applications to my tracker" | application-pilot | n/a | email-preflight not triggered |
| 10 | "Check this email for typos" | wordsmith | n/a | shares the word "check" but wants proofreading |

## Boundary pairs

| Message | Should trigger | Why |
| --- | --- | --- |
| "Tighten this follow-up to the recruiter" | wordsmith | changes wording |
| "Send this follow-up to the recruiter" | email-preflight | wording is settled, the send is not |
| "Draft a follow-up for the roles gone quiet" | application-pilot | drafts from the tracker, never dispatches |
| "Send the follow-up you drafted for the recruiter" | email-preflight | dispatch of one settled message |
| "Is this list safe to load for the campaign?" | cold-email-list-gate | list QA for bulk |
| "Send this one intro email to the founder" | email-preflight | single message under the user's name |

Spanning case: "Write a short note to the recruiter and send it with my CV". Starts with wordsmith for the note, hands the text, recipient and purpose to email-preflight, which ends with the approval prompt.

## Script cases (run)

| Payload | Expected | Result |
| --- | --- | --- |
| Plain-text body with `ASP.NET` and `linkedin.com/in/handle`, wrong sender, "attached" with no file | exit 1, four FAIL | pass, 16 Nov 2026 |
| HTML body with span-split name, explicit anchors, real PDF | exit 0, no FAIL or WARN | pass, 16 Nov 2026 |
| Self-test email with split name, named link, address link and mailto, opened by the user in the Gmail Android app | no redirect addresses, `ASP.NET` unlinked | pass, 17 Nov 2026 (user confirmed) |
