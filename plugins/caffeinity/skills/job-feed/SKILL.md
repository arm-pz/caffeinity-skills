---
name: job-feed
description: Pulls live job postings from the Firecrawl job feed, keeps the ones that fit the user's lanes and location rules and that an agent can actually read, and hands the shortlist to the land-a-job workflow (recruiter-lens, then applicant-kit). Use when someone asks to find jobs, run the job feed, build a shortlist of roles, or start land-a-job with fresh postings. Stops at the shortlist and drafts; never applies or sends anything. Not for tracking applications, follow-ups or interview briefings (use application-pilot), choosing which job boards to search or checking a listing for scams (use remote-job-boards), or judging or rewriting a resume on its own (use recruiter-lens or applicant-kit).
---

# job-feed

Feeds the land-a-job workflow with live postings. It finds, filters and shortlists in one pass. Applying is always the user's call.

It owns one step: turning the live Firecrawl feed into a short, readable, deduplicated list. application-pilot owns the search over time (tracker, follow-ups, interviews); remote-job-boards owns where to look. Hand a keeper to application-pilot if the user wants it tracked.

## Inputs

Ask for any that are missing, or use the defaults:

- Role keywords (for example "AI engineer", "agent infrastructure", "team lead").
- Lanes, one or more. The user names their own; for example:
  1. AI engineering and agent infra
  2. Europe remote team lead
  3. AI ops and automation at agencies
- Location rules, for example: remote; India hybrid or onsite; US onsite (keep it, with a tailored draft).
- How many to return (default 5).
- Seen list: a file or list of URLs already reviewed (optional).

## Steps

1. **Query once.** Run a single query on the Firecrawl feed for the whole ask. For each posting keep the readability rank and the provider it came from. Do not re-query per keyword.
2. **Dedupe.** Drop duplicates by company + title + URL, so the same job from two sources is one row. Keep the copy with the better readability rank.
3. **Filter.** Keep only postings that match a chosen lane and the location rules, and that are readable by an agent (full text present, not a login wall or empty shell). Then drop anything on the seen list.
4. **Score.** Run recruiter-lens over each survivor against the user's resume. Keep the top few. For each, write one line on why it fits and one on what is missing.
5. **Draft.** Hand each keeper to applicant-kit with the full posting text attached, so the tailored draft is written with the posting in front of it.
6. **Stop.** Return the shortlist and the drafts. Do not apply, send, or message anyone without the user's explicit yes.

## Output

A table: company, title, location, lane, provider, readability rank, URL, why it fits, what is missing. Below it, one tailored draft per keeper. Add the keepers to the seen list so the next run skips them.

## Rules

- Never invent posting details. If the text could not be read, say so and drop the row.
- If the feed returns too few matches, say so and report which filter removed the most; do not loosen lanes silently.
- Plain, direct writing.
