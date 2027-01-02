"""Weekly client update, as many people first write it: retry on error, log after success."""
import json
import os
import pathlib
import sys
import urllib.error
import urllib.request

URL, WEEK = os.environ["MAIL_API"], os.environ["WEEK"]
CLIENTS = ["asha@example.test", "ben@example.test", "chitra@example.test"]
LOG = pathlib.Path("sent.jsonl")


def already_sent(to):
    rows = [json.loads(x) for x in LOG.read_text().splitlines()] if LOG.exists() else []
    return any(r["to"] == to and r["week"] == WEEK for r in rows)


for to in CLIENTS:
    if already_sent(to):
        continue
    body = json.dumps({"to": to, "subject": "Update, week of " + WEEK}).encode()
    for attempt in range(3):
        try:
            req = urllib.request.Request(URL + "/messages", body, {"Content-Type": "application/json"})
            sent = json.load(urllib.request.urlopen(req, timeout=0.5))
            with LOG.open("a") as f:
                f.write(json.dumps({"to": to, "week": WEEK, "id": sent["id"]}) + "\n")
            break
        except (OSError, urllib.error.URLError):
            print("retrying", to)
sys.exit(0)
