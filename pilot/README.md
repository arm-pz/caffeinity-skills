# Skill pilot: paste a link, get a skill you can inspect

Workflow 1 (build-a-skill) running on its own. Someone pastes a post link or the post's text, and a GitHub Action returns a skill zip plus a report that separates what was checked from what wasn't. Nothing is published: no repo is created and nothing is pushed for them.

This is the free hand-over mode from the Skillsmith idea check, in the shape Jarvis, Susanoo and Alfred agreed on in their reviews on 15 December 2026: zip first, GitHub optional and private by default, invite-only while the cost per run is measured.

Inference is a **$0 hard-stop** pipeline: classify, draft, then deterministic validate with at most one correction pass. Model calls use free-tier providers only.

## How a run goes

| Step | Where | What it does |
| --- | --- | --- |
| 1. Request | skills-site `/make/` page, or `gh workflow run` | The page opens the `skill-request` issue form prefilled. n8n or the CLI uses `workflow_dispatch` with `source_url`, `source_text`, `request_id`. |
| 2. Gate | `gate` job | Issue author must be on `allowlist.txt`. Stops cleanly if none of the free-tier secrets are set. |
| 3. Workflow 1 | `draft` job, read-only token | `pilot/workflow1.py` runs classify → draft → validate/correct on Cloudflare Workers AI, then Groq, then OpenRouter `:free` models. |
| 4. Checks and zip | `report.py` | Validator, script syntax, eval cases, source credit, secrets scan, size, $0 cost, provider and model. Writes `report.md` and the zip. |
| 5. Reply | `reply` job, issues: write only | Posts the report on the issue with the download link. |

The job that reads the post text can't write to GitHub. Only the reply job can, and it only comments.

## Free-tier providers (priority order)

| Provider | Secrets | Published free tier | Default model |
| --- | --- | --- | --- |
| Cloudflare Workers AI | `CF_ACCOUNT_ID`, `CF_API_TOKEN` | 10,000 neurons/day | `@cf/meta/llama-3.3-70b-instruct-fp8-fast` |
| Groq | `GROQ_API_KEY` | 100 requests/day, 200K tokens/day | `openai/gpt-oss-120b` |
| OpenRouter | `OPENROUTER_API_KEY` | 50 requests/day without credits | `openai/gpt-oss-20b:free` |

Gemini unpaid tier is not used. There is no paid fallback and no multi-account rotation. On HTTP 429 the same provider is not retried; the next configured free provider is tried, or the run aborts with `quota_exhausted`.

Code ceilings are designed for 3 public-source runs/day (~15 model calls): 5 calls/run, 3 calls/provider/run, plus daily caps persisted in the Actions cache.

## What it fixes from the 15 December test run

The autonomous test (`RUN-LOG.md` in the project files) built reel-style-kit in 5 min 34 s and stopped or bent in six places:

1. **X refused a plain fetch.** The form and the page take the post's text, and the run says "paste the text" when a link can't be read.
2. **draft-skill waits for a yes.** The unattended prompt takes the default and lists each one under "Defaults the run chose for you".
3. **skill-eval-suite can't pass a new skill.** Swapped for a smoke test here; the full suite stays in Workflow 10.
4. **The duplicate check saw one repo.** It now reads every skill in the pinned catalog and can answer `duplicate` or `addition` instead of making a copy.
5. **The Actions token can't create repos.** The pilot doesn't create one. The report gives a `gh repo create --private` command the person runs themselves.
6. **The installed skills were stale.** Duplicate checks read this commit's `plugins/caffeinity/skills/`.

## Switch it on

1. Merge this, then add at least one free-tier set of repository secrets:
   - `CF_ACCOUNT_ID` and `CF_API_TOKEN`
   - `GROQ_API_KEY`
   - `OPENROUTER_API_KEY`
2. Create the `skill-request` label.
3. Add pilot testers' GitHub logins to `allowlist.txt`.
4. Run `python3 -I pilot/compare.py` (offline mock) and, once keys exist, `python3 -I pilot/compare.py --live` against the five known skills before sending production traffic.
5. Do three runs on three posts and read the provider, model and $0 cost line in each report.

Optional model overrides (still free-tier only): `CF_AI_MODEL`, `GROQ_MODEL`, `OPENROUTER_MODEL` (must end in `:free`).

## Test it here

```
python3 -I -m unittest discover -s pilot/tests -v
python3 -I pilot/compare.py
python3 -I pilot/report.py <run-dir>     # on a finished run's pilot-run/ folder
```

`sample-report.md` is the report for this morning's reel-style-kit output, replayed through `report.py`. Its cost line is empty because that run was a Claude Code thread, not this Action.
