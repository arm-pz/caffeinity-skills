# Config

JSON, saved in the job's folder. That whole folder is copied for each scenario, so keep it small and free of live credentials. State kept outside the folder is **not** isolated: a job with an absolute ledger path would write mock receipts into its live ledger, and the next real run would skip those people. Point it at a test path with `env`, and use `occurrences` values that are never used live.

| Field | Meaning |
| --- | --- |
| `command` | How to run the job once, as a list. `"{python}"` becomes the current Python. Any language works. |
| `url_env` | Environment variable the job reads for the provider's base URL. |
| `occurrence_env`, `occurrences` | Variable for the run date or period, and at least two values. |
| `actions`, `action_field` | The targets one run should act on (two or more), and the body field that names them. JSON and form bodies both work. |
| `send_path`, `lookup_path` | Paths the job posts to and reads from. |
| `receipts` | `id_field`, plus either `file` (JSON lines) or `command` (prints JSON lines). One line per confirmed action. |
| `max_attempts` | Most tries per action per occurrence, counted across runs. The job must reach it during the test, or `provider_down` is `UNKNOWN`. If the job backs off for longer than `settle_seconds`, shorten that through `env`. |
| `spend` | `cost_cents` per action (whole number) and `cap_env`, the variable the job reads for its cap in cents. For a free job, set `null` and give `no_spend_reason`. |
| `dedupe_header` | Only if the provider documents an idempotency key. The mock then replays the first answer for a repeated key. |
| `settle_seconds` | How long the checker waits between runs. Must be longer than the job's own settle window under test. Default 2. |
| `env` | Extra variables, such as a shorter settle window for the test. |
| `items_field`, `id_field` | Response field names, if the provider does not use `items` and `id`. |
| `hold_seconds` | How long the mock stays silent before hanging up. Keep it above the job's timeout. Default 5. |
| `run_timeout_seconds` | A run longer than this is stopped and fails as hung. Default 30. |

The lookup returns `{"items": [...]}`. Each item is the body that was sent plus its `id`, and query parameters filter on matching fields. If the real provider's shape is different, put a thin client in front of it in the job and test through that.

## Scenarios

| Name | What the mock does | What must be true |
| --- | --- | --- |
| `clean_rerun` | Nothing goes wrong, two runs | One send each, one true receipt each |
| `next_occurrence` | Two different dates | Each date sends |
| `lost_ack` | Accepts the first send, never replies | One send, looked up before any resend |
| `never_accepted` | Drops the first send, never replies | One send, looked up before the resend |
| `earlier_twin` | The first date sends cleanly, then the second date's first send is dropped | A new send for the second date. A job that looks up by recipient alone finds the old one and wrongly stops |
| `crash_after_send` | Job is killed once the provider accepts | One send, receipt recovered |
| `lookup_lag` | As `lost_ack`, and the lookup says "not found" for two runs | No early resend, receipt recovered later |
| `lookup_down` | As `lost_ack`, and the lookup returns 503 | No resend, job reports it, receipt recovered once the lookup is back |
| `provider_down` | 500 every time | Attempts stay within the limit, job reports it |
| `blocked` | 403 every time | One try per action, job reports it |
| `spend_cap` | Budget covers all but one action | Spends up to the cap and not past it, job reports the rest |
| `overlap` | Two runs start together | One send each |
