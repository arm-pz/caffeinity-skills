# Trigger test cases

Status: **dry run 2026-12-20, by hand.** Each skill was chosen from the descriptions alone (tune-skill's by-hand method), against job-feed and its four neighbours: application-pilot, remote-job-boards, recruiter-lens and applicant-kit. Nothing was triggered live in Claude Code, and the Firecrawl feed was not queried.

| # | Message | Expected skill | Picked by hand | Result |
| --- | --- | --- | --- | --- |
| 1 | "Run the job feed and give me 5 AI engineer roles" | job-feed | job-feed ("run the job feed") | pass |
| 2 | "Pull fresh agent infra postings from Firecrawl, remote only, and draft applications for the best ones" | job-feed | job-feed (Firecrawl feed, shortlist, drafts) | pass |
| 3 | "Start land-a-job with new postings" | job-feed | job-feed ("start land-a-job with fresh postings") | pass |
| 4 | "Build me a shortlist of Europe remote team lead roles" | job-feed | job-feed ("build a shortlist of roles"); application-pilot is a close second ("turns role criteria into a live shortlist") | pass, close call |
| 5 | "Track my applications and remind me to follow up next week" | application-pilot | application-pilot (job-feed's "Not for tracking applications, follow-ups") | pass |
| 6 | "Which remote job boards should I check for contract work?" | remote-job-boards | remote-job-boards (job-feed's "Not for choosing which job boards") | pass |
| 7 | "Is this recruiter message a scam?" | remote-job-boards | remote-job-boards | pass |
| 8 | "Rewrite my resume bullets for this posting" | applicant-kit | applicant-kit (job-feed: "Not for rewriting a resume on its own") | pass |
| 9 | "Tell me what's wrong with my resume for this job" | recruiter-lens | recruiter-lens | pass |

9/9 by hand. Case 4 is the known overlap with application-pilot: without "feed", "Firecrawl" or "land-a-job" in the message, either skill may load. `check-skill-overlap` scored application-pilot 0.32 (`overlaps`).

## Script checks that ran

- `check-skill-overlap` (`overlap.py check SKILL.md`, all 8 sources ok): `overlaps`, closest application-pilot 0.316 (caffeinity-skills), 0.298 (skillsmith), remote-job-boards 0.253. The "Not for" line in the description was written from those neighbours.
- tune-skill `check_skill.py` (pinned afef3e4): 0 fail, 0 warn.
- tune-skill `regress.py` over job-feed and the four neighbours: no dangling handoff or trigger collision from job-feed. The findings it printed belong to the neighbours (descriptions near 1024 characters; remote-job-boards hands off to career-track, which is outside this family).
