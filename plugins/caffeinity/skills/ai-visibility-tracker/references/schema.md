# Run log schema and scoring rules

Read this when preparing run files or checking how a number was computed.

## Workspace

```
tracker/
  config.json      brand (name, aliases, domains), competitors (name, aliases), engines
  questions.json   [{"id": "q01", "text": "..."}]
  runs/            your logged run files (.jsonl or .csv)
  log.jsonl        scored runs written by ingest
  reports/         markdown reports
```

## Logged run fields

| Field | Required | Notes |
|---|---|---|
| question_id | yes | must match an ID in questions.json |
| engine | yes | chatgpt, claude, gemini, perplexity (common spellings accepted) |
| date | yes | YYYY-MM-DD, the day the answer was collected |
| response_text | yes, unless brand_named is logged | the saved answer, verbatim |
| cited_urls | no | list, or a string separated by spaces, commas, semicolons or pipes |
| brand_named | no | true/false logged by hand; overrides detection |
| brand_rank | no | integer logged by hand; overrides detection |
| winner | no | brand or competitor name logged by hand; "none" for no winner |
| competitors_named | no | used only when response_text is empty |
| run_id | no | keeps repeat runs of the same question, engine and day apart |

JSONL example (one object per line):

```
{"question_id": "q01", "engine": "perplexity", "date": "2026-10-05", "response_text": "...", "cited_urls": ["https://www.reddit.com/r/example/1"]}
```

CSV columns: question_id, engine, date, response_text, cited_urls. Quote answer
text that contains commas.

## Scoring

- **Mention detection:** case-insensitive match of the brand or competitor
  aliases, bounded so "Acme" does not match "Acmecorp".
- **Winner:** the tracked brand or competitor mentioned first in the answer.
  Null when none is mentioned.
- **Rank:** 1 + the number of tracked competitors mentioned before the brand.
  Null when the brand is not named.
- **Domains:** lowercase host, no scheme, port, path or leading www. youtu.be
  and m.youtube.com fold into youtube.com; old.reddit.com folds into reddit.com.
  A domain counts once per run.
- **Gap citation:** a domain cited in a run where at least one competitor was
  named and the brand was not.
- **Outreach order:** gap citations descending, then total citations, then
  domain name.
- **Brand-named rate:** runs naming the brand / runs logged.
- **Brand win rate:** runs where the brand is the winner / runs logged.
- **Month:** calendar month of the run date. **Weeks:** distinct ISO weeks in
  the month. A month with runs from fewer than two weeks is noisy.
- **Duplicates:** a row identical to one already logged (same question, engine,
  date, answer text, cited URLs and result) is skipped. Give repeat runs a
  run_id if their answers happen to be identical.
