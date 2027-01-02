# Worked example: the Friday client update

A script emails three clients once a week. It logs each send after it succeeds and retries three times on an error. All addresses and sends are made up.

    python ../../scripts/retry_check.py before.json
    python ../../scripts/retry_check.py after.json

| Scenario | `job_before.py` | `job_after.py` |
| --- | --- | --- |
| Run twice, nothing goes wrong | PASS | PASS |
| Next week's run | PASS | PASS |
| Reply lost after the send | FAIL: Asha gets 2 | PASS: 1 |
| Same timeout, nothing sent | FAIL: resent without checking | PASS |
| Same timeout, with last week's send on record | FAIL: resent without checking | PASS |
| Killed right after the send | FAIL: Asha gets 2 | PASS: 1 |
| Provider's record lags | FAIL: Asha gets 2 | PASS: 1 |
| Reply lost and lookup down | FAIL: Asha gets 2 | PASS: held, then recovered |
| Provider down, 4 runs | FAIL: 12 tries each, limit 2 | PASS |
| Sender blocked, 3 runs | FAIL: 9 tries each, exits 0 | PASS: 1 try, then held |
| Budget for 2 of 3 | FAIL: spends 15 of 10 cents | PASS: spends 10, reports the third |
| Two runs at once | FAIL: everyone gets 2 | PASS: 1 each |

The first version passes the two checks people usually try by hand, which is why the bug reaches customers.

**What a customer can verify:** make the provider accept an email and lose the reply, then count the copies in the inbox. Before: 2. After: 1.

What changed: the intent is saved before the send, an unknown outcome is looked up before any retry, and anything unfinished makes the run exit non-zero with the reason.
