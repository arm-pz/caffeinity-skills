---
name: safe-retry
description: Tests whether a scheduled or recurring job (weekly emails, reminders, invoices, webhooks, agent sends) can run again without doing the same thing twice. Runs a copy of the job against a local mock provider and breaks it on purpose, including the case where the provider accepts a send but the confirmation never arrives. Checks duplicates, blind resends, retry limits, spend caps, missing or false receipts and overlapping runs, then guides the fix. Use when someone asks "did this already send?", "is it safe to rerun this?", "what if the cron runs twice?", says a client got the same message twice, a job timed out and nobody knows if it went through, an agent keeps retrying, or before putting any send, charge or post on a schedule, even if they never say idempotent. Not for deciding which steps of an agent job need the model (use agent-step-graph), checking one email's content before it goes out (use email-preflight), or finding whether a list was mailed too often (use cold-email-ops).
---

# safe-retry

A timeout does not say whether the send happened. "The provider never got it" and "the provider sent it and the reply got lost" look the same from inside the job. A job that guesses either emails someone twice or never emails them. This skill makes the job find out first, and proves it with tests that anyone can rerun.

Everything runs against a mock on this machine. Never point it at a live account, and never test by resending something real.

## Steps

1. **Read the job and list what it does to the outside world.** Every email, charge, post, message or write that can't be taken back. For each, find: where it is sent, what happens on an error, where success is recorded and *when* (before or after the send), and what it costs. Read the scheduler too: can two runs overlap, and does it retry on its own? If an action is waiting right now with an unknown outcome, look it up in the provider's own log first. Do not rerun the job to find out.

2. **Name each action once.** The key is the job, the occurrence and the target: `weekly-update/2026-12-21/asha@…`. The same action must give the same key on every try. Leave out clock times, attempt numbers and random IDs, which make every retry look new. Leave the occurrence in, or next week's send is silently skipped.

3. **Find out how the provider can answer "did you get this?"** In order of preference: a lookup by your own reference, or an idempotency key the provider documents. Read the docs for how long keys last and how long a new send takes to show up in the lookup. Header names alone prove nothing: many APIs accept an unknown header and ignore it. If the provider offers neither, an unclear send has to wait for a person. `references/reconcile.md` covers each case.

4. **Point a copy of the job at the mock.** Write a config beside it, following `references/config.md`. The provider's base URL and the run date must come from environment variables. If they are hard-coded, that is the first fix. Then run:

       python scripts/retry_check.py CONFIG.json

   It copies the job's folder for each of 12 scenarios, drops your shell's variables, and routes proxy-aware calls to the mock, where a live call counts as a failure. That is a safety net and not a sandbox: a client that ignores proxy settings can still get out, so remove live credentials from the folder first. Only the folder and the home directory are copied. If the job keeps its ledger or state anywhere else, pass it a test path through `env`, or the mock sends are written into your live records.

5. **Fix the job in this order.** `examples/weekly-update/job_after.py` is a working version.
   1. Write the intent (key, attempt number, time) to durable storage **before** sending. Claim it atomically, and only if its state is still what this run read, so two runs can't both take it. Keep the storage at a fixed path, never one relative to where the job was started.
   2. On the next try, an intent with no outcome is **unknown**. Look it up before anything else.
   3. Found: record the provider's ID as the receipt and move on. Not found: wait out the settle window, then resend with the same key. Lookup failed: hold. A failed lookup is not a "no".
   4. A refusal (bad address, sender not authorised) is held for a person after one try. Checking it every hour changes nothing.
   5. Count attempts across runs, not within one. Reserve budget before the send, in whole cents, and count unknown sends as spent.
   6. If anything is unfinished, exit non-zero and say which action and why.

6. **Run it again until it passes, then keep it.** Put the config and the command in the project's tests. Do not loosen a limit or drop a scenario to get a pass.

7. **Report.** Use the format below.

## Reading the result

| Verdict | Meaning |
| --- | --- |
| `PASS` | The fault happened and the job handled it. |
| `FAIL` | Each line names the action and what went wrong. |
| `UNKNOWN` | The job never called the mock, the fault never fired, or the retry limit was never reached. Nothing was tested. Never report it as a pass. |
| `SKIP` | Only for a job declared free, with the reason shown. |

Exit code 0 means every scenario passed or was skipped, 1 means a failure, 2 means an unknown or a config error.

`lost_ack` and `never_accepted` are a pair. The job sees the same timeout in both, and the right number of sends is one each time. A job that always resends fails the first, and one that never resends fails the second. Passing both means it checked.

## Report format

- **Before and after:** scenarios passed, and the failures in plain words ("a client would get two copies if the reply is lost").
- **What a customer can verify:** one number, such as copies received after a lost reply: 2 before, 1 after.
- **Held for a person:** actions the job will not retry, and how to release them.
- **Not proven:** anything still open. Always include that the mock only imitates the provider, so the lookup, the key behaviour and the lag need one check in the provider's own test mode.

## Limits

- "Accepted" is not "delivered". The receipt shows the provider took it. Bounces come later and need their own check.
- `overlap` starts two runs together. It catches wide gaps and can miss one that lasts microseconds, so read the claim code as well.
- No setup gives exactly-once on its own. It takes the job's ledger and a provider that can answer. Say so if asked for a guarantee.
- One provider per config. A job with two needs two configs.
