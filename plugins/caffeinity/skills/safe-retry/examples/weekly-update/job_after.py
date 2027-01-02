"""The same weekly update, safe to run again. The ledger is written before the send.

    python job_after.py                 run the job
    python job_after.py --receipts      print one JSON line per confirmed send
    python job_after.py --release KEY   a person clears a held action, after fixing the cause
"""
import contextlib
import http.client
import json
import os
import pathlib
import sqlite3
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

CLIENTS = ["asha@example.test", "ben@example.test", "chitra@example.test"]
MAX_ATTEMPTS = 2        # per client per week, across all runs
COST_CENTS = 5
CLIENT_TIMEOUT = 0.5    # demo value; use 10 to 30 seconds live
SETTLE = float(os.environ.get("SETTLE_SECONDS", "900"))  # longer than the timeout and the provider's lag

LEDGER = pathlib.Path(__file__).with_name("ledger.db")  # never relative to where the job was started
# A cut-off reply raises HTTPException, which is not an OSError.
UNCLEAR = (OSError, ValueError, KeyError, http.client.HTTPException)

db = sqlite3.connect(LEDGER, timeout=30, isolation_level=None)
db.execute("""CREATE TABLE IF NOT EXISTS actions(key TEXT PRIMARY KEY, week TEXT, state TEXT,
              attempts INTEGER, tried_at REAL, provider_id TEXT, note TEXT)""")


@contextlib.contextmanager
def transaction():
    db.execute("BEGIN IMMEDIATE")  # one writer at a time, so two runs cannot claim the same action
    try:
        yield
        db.execute("COMMIT")
    except BaseException:
        db.execute("ROLLBACK")
        raise


def mark(key, state, provider_id=None, note=""):
    db.execute("UPDATE actions SET state=?, provider_id=?, note=? WHERE key=? AND state!='accepted'",
               (state, provider_id, note, key))


def claim(key, week, cap, seen_state, seen_attempts):
    """Record the intent. Returns None when this run may send, or the reason it may not."""
    with transaction():
        row = db.execute("SELECT state, attempts FROM actions WHERE key=?", (key,)).fetchone()
        if (row or ("new", 0)) != (seen_state, seen_attempts):
            return "another run has it"
        if row is None:
            reserved = db.execute("SELECT COUNT(*) FROM actions WHERE week=?", (week,)).fetchone()[0]
            if (reserved + 1) * COST_CENTS > cap:
                return "spend cap reached"
        db.execute("""INSERT INTO actions VALUES(?,?,'sending',1,?,NULL,'') ON CONFLICT(key) DO UPDATE
                      SET state='sending', attempts=attempts+1, tried_at=excluded.tried_at""", (key, week, time.time()))
    return None


def find(url, key):
    """Ask the provider what it did. Raises when it cannot say."""
    query = urllib.parse.urlencode({"reference": key})
    with urllib.request.urlopen(url + "/messages?" + query, timeout=CLIENT_TIMEOUT) as r:
        hits = [i for i in json.load(r)["items"] if i.get("reference") == key]
    return hits[0]["id"] if hits else None


def deliver(url, week, cap, to):
    key = "weekly-update/%s/%s" % (week, to)  # same job, same week, same client: same key
    row = db.execute("SELECT state, attempts, tried_at FROM actions WHERE key=?", (key,)).fetchone()
    state, attempts, tried_at = row or ("new", 0, 0)
    if state == "accepted":
        return None
    if state == "held":
        return "held for a person"
    if state == "sending":  # an earlier try has no known outcome
        try:
            found = find(url, key)
        except UNCLEAR:
            return "outcome unknown and lookup failed"
        if found:
            mark(key, "accepted", found, "reconciled")
            return None
        if time.time() - tried_at < SETTLE:
            return "not visible yet, too early to resend"
        if attempts >= MAX_ATTEMPTS:
            mark(key, "held", note="retry limit")
            return "retry limit reached"
    refusal = claim(key, week, cap, state, attempts)
    if refusal:
        return refusal
    body = json.dumps({"to": to, "subject": "Update, week of " + week, "reference": key}).encode()
    try:
        req = urllib.request.Request(url + "/messages", body, {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=CLIENT_TIMEOUT) as r:
            provider_id = json.load(r)["id"]
        if not provider_id:
            return "accepted without an ID, check next run"
        mark(key, "accepted", provider_id)
        return None
    except urllib.error.HTTPError as e:
        if 400 <= e.code < 500 and e.code not in (408, 409, 425, 429):
            mark(key, "held", note="refused: %d" % e.code)
            return "provider refused it (%d)" % e.code
        return "provider error %d, check next run" % e.code
    except UNCLEAR:
        return "no reply, check next run"


def main():
    if sys.argv[1:] == ["--receipts"]:
        for key, pid in db.execute("SELECT key, provider_id FROM actions WHERE state='accepted' ORDER BY key"):
            print(json.dumps({"key": key, "id": pid}))
        return 0
    if len(sys.argv) == 3 and sys.argv[1] == "--release":
        # Back to 'sending', so the next run still looks it up before it sends.
        n = db.execute("UPDATE actions SET state='sending', attempts=0 WHERE key=? AND state='held'", (sys.argv[2],)).rowcount
        print("released" if n else "nothing held under that key")
        return 0 if n else 1
    url, week, cap = os.environ["MAIL_API"], os.environ["WEEK"], int(os.environ["SPEND_CAP_CENTS"])
    problems = {to: why for to in CLIENTS if (why := deliver(url, week, cap, to))}
    for to, why in problems.items():
        print("UNFINISHED %s: %s" % (to, why))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
