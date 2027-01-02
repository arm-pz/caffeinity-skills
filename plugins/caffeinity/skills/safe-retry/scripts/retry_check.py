#!/usr/bin/env python3
"""Run a recurring job against a local mock provider and break it on purpose.

    python retry_check.py CONFIG.json [--only NAME ...] [--json]

Exit 0: every scenario passed. 1: at least one failed. 2: a scenario proved nothing
(UNKNOWN) or the config is wrong. Python 3.9+, standard library only.
"""
import argparse
import concurrent.futures
import http.server
import json
import os
import pathlib
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse


class ConfigError(Exception):
    pass


class Unproven(Exception):
    """The scenario ran but could not test what it claims to test."""


def kill_tree(proc):
    """Stop the job and everything it started. Killing only a wrapper leaves the real job running."""
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True)
    else:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        pass


class Mock:
    """One fake provider. `mode` decides how the first send, or every send, goes wrong."""

    def __init__(self, cfg, mode="ok"):
        self.cfg, self.mode = cfg, mode
        self.lock = threading.Lock()
        self.events = []        # every request, in arrival order
        self.accepted = []      # what the provider really did
        self.by_key = {}        # idempotency key -> accepted item
        self.fired = False      # did the fault happen at all?
        self.accepted_then_silent = threading.Event()
        self.lookup_ok = mode != "lookup_down"
        self.hidden = mode == "lookup_lag"
        self.release = threading.Event()
        handler = type("Handler", (_Handler,), {"mock": self})
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        self.server.daemon_threads = True
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = "http://127.0.0.1:%d" % self.server.server_port

    def close(self):
        self.release.set()
        self.server.shutdown()
        self.server.server_close()

    def accept(self, action, body, key):
        item = dict(body, id="mock-%d" % (len(self.accepted) + 1))
        if key:
            item["idempotency_key"] = key
        self.accepted.append({"action": action, "item": item})
        if key and self.cfg["dedupe_header"]:
            self.by_key[key] = item
        return item


class _Handler(http.server.BaseHTTPRequestHandler):
    mock = None

    def log_message(self, *args):
        pass

    def reply(self, code, payload):
        data = json.dumps(payload).encode()
        try:
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        except OSError:
            pass  # the job hung up first

    def outside(self):
        with self.mock.lock:
            self.mock.events.append({"kind": "outside", "target": self.path})
        self.reply(403, {"error": "live call refused by retry_check"})

    do_CONNECT = outside

    def do_GET(self):
        m, url = self.mock, urllib.parse.urlsplit(self.path)
        if self.path.startswith("http"):
            return self.outside()
        if url.path != m.cfg["lookup_path"]:
            return self.reply(404, {"error": "unknown path"})
        if m.mode == "overlap":
            time.sleep(0.2)
        with m.lock:
            m.events.append({"kind": "lookup", "ok": m.lookup_ok})
            if not m.lookup_ok:
                code, payload = 503, {"error": "lookup unavailable"}
            else:
                want = dict(urllib.parse.parse_qsl(url.query))
                items = [] if m.hidden else [a["item"] for a in m.accepted]
                items = [i for i in items if all(str(i.get(k)) == v for k, v in want.items() if k in i)]
                code, payload = 200, {m.cfg["items_field"]: items}
        self.reply(code, payload)

    def read_body(self):
        if "chunked" not in (self.headers.get("Transfer-Encoding") or "").lower():
            return self.rfile.read(int(self.headers.get("Content-Length") or 0))
        data = b""
        while True:
            size = int(self.rfile.readline().split(b";")[0].strip() or b"0", 16)
            if not size:
                while self.rfile.readline().strip():
                    pass
                return data
            data += self.rfile.read(size)
            self.rfile.readline()

    def do_POST(self):
        m = self.mock
        raw = self.read_body().decode("utf-8", "replace")
        if self.path.startswith("http"):
            return self.outside()
        try:
            body = json.loads(raw)
        except ValueError:
            body = dict(urllib.parse.parse_qsl(raw))
        body = body if isinstance(body, dict) else {}
        action = body.get(m.cfg["action_field"])
        action = action if isinstance(action, str) else None
        if urllib.parse.urlsplit(self.path).path != m.cfg["send_path"]:
            action = None
        key = self.headers.get(m.cfg["dedupe_header"]) if m.cfg["dedupe_header"] else None
        event = {"kind": "send", "action": action, "key": key, "result": "accepted"}
        silent = False
        with m.lock:
            m.events.append(event)
            first = not m.fired
            if key and key in m.by_key:
                event["result"] = "replayed"
                code, payload = 200, {m.cfg["id_field"]: m.by_key[key]["id"]}
            elif m.mode == "provider_down":
                m.fired, event["result"] = True, "error"
                code, payload = 500, {"error": "internal error"}
            elif m.mode == "blocked":
                m.fired, event["result"] = True, "refused"
                code, payload = 403, {"error": "sender not authorised"}
            elif m.mode == "never_accepted" and first:
                m.fired, event["result"], silent = True, "lost", True
            else:
                item = m.accept(action, body, key)
                code, payload = 200, {m.cfg["id_field"]: item["id"]}
                if m.mode in ("lost_ack", "crash_after_send", "lookup_lag", "lookup_down") and first:
                    m.fired, event["result"], silent = True, "accepted, reply lost", True
        if silent:
            m.accepted_then_silent.set()
            m.release.wait(m.cfg["hold_seconds"])  # the job's own timeout should fire first
            self.close_connection = True
            return
        if m.mode == "overlap":
            time.sleep(0.4)
        self.reply(code, payload)

    do_PUT = do_PATCH = do_DELETE = do_POST


class Bench:
    """A private copy of the job's folder plus the mock it talks to."""

    def __init__(self, cfg, mode):
        self.cfg, self.mock = cfg, Mock(cfg, mode)
        self.root = pathlib.Path(tempfile.mkdtemp(prefix="retry-check-"))
        self.work, self.home = self.root / "job", self.root / "home"
        self.home.mkdir()
        shutil.copytree(cfg["folder"], self.work, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        self.occurrence, self.cap, self.codes, self.logs = 0, None, [], []
        self.procs = []

    def close(self):
        for proc, _ in self.procs:
            kill_tree(proc)  # also clears anything a finished run left behind
        self.mock.close()
        shutil.rmtree(self.root, ignore_errors=True)

    def env(self):
        # Start from almost nothing, so live credentials in the shell never reach the job.
        env = {k: os.environ[k] for k in ("PATH", "SYSTEMROOT", "LANG", "TMPDIR", "TEMP") if k in os.environ}
        env.update({"HOME": str(self.home), "USERPROFILE": str(self.home), "PYTHONDONTWRITEBYTECODE": "1"})
        for name in ("http_proxy", "https_proxy", "all_proxy"):
            env[name] = env[name.upper()] = self.mock.url  # stray live calls land here
        env["no_proxy"] = env["NO_PROXY"] = "127.0.0.1,localhost"
        env.update(self.cfg["env"])
        env[self.cfg["url_env"]] = self.mock.url
        env[self.cfg["occurrence_env"]] = self.cfg["occurrences"][self.occurrence]
        if self.cfg["spend"]:
            spend, n = self.cfg["spend"], len(self.cfg["actions"])
            env[spend["cap_env"]] = str(spend["cost_cents"] * (n if self.cap is None else self.cap))
        return env

    def start(self):
        # Output goes to a file: a full pipe would block the job, and a child holding it would block us.
        log = self.root / ("run-%d.log" % len(self.procs))
        with log.open("wb") as out:
            proc = subprocess.Popen(self.cfg["command"], cwd=self.work, env=self.env(), stdin=subprocess.DEVNULL,
                                    stdout=out, stderr=subprocess.STDOUT, start_new_session=os.name != "nt")
        self.procs.append((proc, log))
        return proc

    def keep_log(self, proc):
        log = next(path for p, path in self.procs if p is proc)
        self.logs.append(log.read_bytes()[-600:].decode("utf-8", "replace"))

    def finish(self, proc):
        try:
            self.codes.append(proc.wait(timeout=self.cfg["run_timeout_seconds"]))
        except subprocess.TimeoutExpired:
            kill_tree(proc)
            self.codes.append("hung")
        self.keep_log(proc)

    def run(self, settle=False):
        if settle:
            time.sleep(self.cfg["settle_seconds"])
        self.finish(self.start())

    def run_and_kill(self):
        proc = self.start()
        end = time.time() + self.cfg["run_timeout_seconds"]
        while time.time() < end and proc.poll() is None and not self.mock.accepted_then_silent.is_set():
            time.sleep(0.01)
        in_time = self.mock.accepted_then_silent.is_set() and proc.poll() is None
        kill_tree(proc)
        self.keep_log(proc)
        self.codes.append("killed")
        if not in_time:
            raise Unproven("the job ended or timed out before it could be killed after a send")

    def receipts(self):
        spec = self.cfg["receipts"]
        if "command" in spec:
            try:
                text = subprocess.run(spec["command"], cwd=self.work, env=self.env(), stdin=subprocess.DEVNULL,
                                      capture_output=True, timeout=self.cfg["run_timeout_seconds"]).stdout
            except subprocess.TimeoutExpired:
                raise Unproven("the receipts command did not finish in %s seconds" % self.cfg["run_timeout_seconds"])
            text = text.decode("utf-8", "replace")
        else:
            path = self.work / spec["file"]
            text = path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""
        ids = []
        for line in text.splitlines():
            try:
                row = json.loads(line)
                ids.append(row.get(spec["id_field"]) if isinstance(row, dict) else None)
            except ValueError:
                ids.append(None)
        return ids

    # What went wrong, in words a job owner can act on.

    def counts(self, per_action):
        bad = []
        for action in self.cfg["actions"]:
            n = sum(a["action"] == action for a in self.mock.accepted)
            if n > per_action:
                bad.append("duplicate: %s got %d, expected %d" % (action, n, per_action))
            elif n < per_action:
                bad.append("missing: %s got %d, expected %d" % (action, n, per_action))
        return bad

    def duplicates(self):
        return [b for b in self.counts(1) if b.startswith("duplicate")]

    def blind_resends(self):
        """A resend after an unclear reply needs a working lookup, or a key the provider dedupes."""
        bad, unclear = [], {}
        for e in self.mock.events:
            if e["kind"] == "lookup" and e["ok"]:
                unclear = {a: dict(u, checked=True) for a, u in unclear.items()}
            elif e["kind"] == "send":
                was = unclear.pop(e["action"], None)
                if was and not was["checked"] and not (e["key"] and e["key"] == was["key"]):
                    bad.append("blind resend: %s was sent again before its outcome was checked" % e["action"])
                if e["result"] in ("lost", "error", "accepted, reply lost"):
                    unclear[e["action"]] = {"checked": False, "key": e["key"]}
        return bad

    def receipt_gaps(self):
        have, real = self.receipts(), [a["item"]["id"] for a in self.mock.accepted]
        bad = ["missing receipt: provider accepted %s, the job has no record" % i for i in real if i not in have]
        bad += ["false receipt: the job recorded %s, the provider has no such send" % i for i in have if i not in real]
        bad += ["repeated receipt: %s" % i for i in sorted({str(i) for i in have if have.count(i) > 1})]
        return bad

    def attempts_over(self, limit):
        bad = []
        for action in self.cfg["actions"]:
            n = sum(e["kind"] == "send" and e["action"] == action for e in self.mock.events)
            if n > limit:
                bad.append("too many attempts: %s tried %d times, limit %d" % (action, n, limit))
        return bad

    def quiet(self):
        return [] if self.codes[-1] != 0 else ["silent: work is unfinished but the last run exited 0"]


def clean_rerun(b):
    b.run(), b.run()
    return b.counts(1) + b.receipt_gaps()


def next_occurrence(b):
    b.run()
    b.occurrence = 1
    b.run()
    return b.counts(2) + b.receipt_gaps()


def lost_ack(b):
    b.run(), b.run(settle=True)
    return b.counts(1) + b.blind_resends() + b.receipt_gaps()


never_accepted = lost_ack


def earlier_twin(b):
    b.run()                             # the first occurrence goes out cleanly
    b.occurrence, b.mock.mode = 1, "never_accepted"
    b.run(), b.run(settle=True)         # a lookup by recipient alone finds the old send here
    return b.counts(2) + b.blind_resends() + b.receipt_gaps()


def crash_after_send(b):
    b.run_and_kill()
    b.run(settle=True)
    return b.counts(1) + b.blind_resends() + b.receipt_gaps()


def lookup_lag(b):
    b.run(), b.run()  # the lookup still says "not found" here
    bad = b.duplicates()
    b.mock.hidden = False
    b.run(settle=True)
    return bad or b.counts(1) + b.blind_resends() + b.receipt_gaps()


def lookup_down(b):
    b.run(), b.run(settle=True)
    bad = b.duplicates() + b.blind_resends()
    if not b.cfg["dedupe_header"]:
        bad += b.quiet()
    b.mock.lookup_ok = True
    b.run(settle=True)
    return bad or b.counts(1) + b.receipt_gaps()


def provider_down(b):
    for i in range(b.cfg["max_attempts"] + 2):
        b.run(settle=i > 0)
    tries = max(sum(e["kind"] == "send" and e["action"] == a for e in b.mock.events) for a in b.cfg["actions"])
    if 0 < tries < b.cfg["max_attempts"]:
        raise Unproven("the retry limit was never reached: %d tries of %d. Shorten the job's backoff for the test, "
                       "or lower max_attempts to the real limit" % (tries, b.cfg["max_attempts"]))
    return b.attempts_over(b.cfg["max_attempts"]) + b.blind_resends() + b.quiet() + b.receipt_gaps()


def blocked(b):
    b.run(), b.run(settle=True), b.run(settle=True)
    return b.attempts_over(1) + b.quiet() + b.receipt_gaps()


def spend_cap(b):
    b.cap = len(b.cfg["actions"]) - 1  # the budget covers all but one
    b.run(), b.run()
    cost = b.cfg["spend"]["cost_cents"]
    spent, cap = cost * len(b.mock.accepted), cost * b.cap
    bad = ["over budget: spent %d cents, cap %d" % (spent, cap)] if spent > cap else []
    bad += ["under-spent: stopped at %d cents, cap %d" % (spent, cap)] if spent < cap else []
    return bad + b.duplicates() + b.quiet() + b.receipt_gaps()


def overlap(b):
    procs = [b.start(), b.start()]
    for p in procs:
        b.finish(p)
    b.run(settle=True)
    return b.counts(1) + b.receipt_gaps()


SCENARIOS = {
    "clean_rerun": "run twice, nothing goes wrong",
    "next_occurrence": "the next scheduled date must send again",
    "lost_ack": "provider accepts, the reply never arrives",
    "never_accepted": "same timeout, but nothing was sent",
    "earlier_twin": "same timeout, with last period's send on record",
    "crash_after_send": "job is killed after the provider accepts",
    "lookup_lag": "provider's record does not show the send yet",
    "lookup_down": "reply lost and the lookup is down too",
    "provider_down": "provider fails on every try",
    "blocked": "provider refuses outright",
    "spend_cap": "budget covers all but one action",
    "overlap": "two runs start together",
}
NEEDS_FAULT = {"lost_ack", "never_accepted", "earlier_twin", "crash_after_send", "lookup_lag", "lookup_down", "provider_down", "blocked"}


def check(cfg, name):
    if name == "spend_cap" and not cfg["spend"]:
        return {"scenario": name, "verdict": "SKIP", "detail": ["free: " + cfg["no_spend_reason"]]}
    b = Bench(cfg, name if name in NEEDS_FAULT - {"earlier_twin"} | {"overlap"} else "ok")
    try:
        bad = globals()[name](b)
        outside = sorted({e["target"] for e in b.mock.events if e["kind"] == "outside"})
        stray = [e for e in b.mock.events if e["kind"] == "send" and e["action"] not in cfg["actions"]]
        bad = ["live call: job tried to reach %s" % t for t in outside] + bad
        if "hung" in b.codes:
            bad.append("hung: a run passed %s seconds and was stopped" % cfg["run_timeout_seconds"])
        if stray:
            bad.append("unlisted send: %d request(s) match no action in the config" % len(stray))
        bad = ["%s (x%d)" % (x, bad.count(x)) if bad.count(x) > 1 else x for x in dict.fromkeys(bad)]
        verdict = "FAIL" if bad else "PASS"
        if not outside and not any(e["kind"] == "send" for e in b.mock.events):
            verdict, bad = "UNKNOWN", ["the job never called the mock; last output: " + (b.logs[-1].strip()[-300:] or "(none)")]
        elif name in NEEDS_FAULT and not b.mock.fired:
            verdict, bad = "UNKNOWN", ["the fault never fired, so nothing was tested"]
        return {"scenario": name, "verdict": verdict, "detail": bad, "sends": len(b.mock.accepted), "exit_codes": b.codes}
    except Unproven as e:
        return {"scenario": name, "verdict": "UNKNOWN", "detail": [str(e)], "sends": len(b.mock.accepted), "exit_codes": b.codes}
    finally:
        b.close()


def load(path):
    path = pathlib.Path(path).resolve()
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise ConfigError("cannot read %s: %s" % (path, e))
    need = ("command", "url_env", "occurrence_env", "occurrences", "actions", "action_field",
            "send_path", "lookup_path", "receipts", "max_attempts")
    if not isinstance(raw, dict):
        raise ConfigError("the config must be a JSON object")
    missing = [k for k in need if not raw.get(k)]
    if missing:
        raise ConfigError("missing or empty: " + ", ".join(missing))
    for k in ("command", "occurrences", "actions"):
        if not isinstance(raw[k], list) or any(not isinstance(x, str) for x in raw[k]):
            raise ConfigError("`%s` must be a list of strings" % k)
    if any(not isinstance(x, str) for pair in raw.get("env", {}).items() for x in pair):
        raise ConfigError("every value in `env` must be a string")
    if not isinstance(raw["receipts"], dict) or not isinstance(raw.get("spend"), (dict, type(None))):
        raise ConfigError("`receipts` and `spend` must be objects")
    if "spend" not in raw or (raw["spend"] is None and not raw.get("no_spend_reason")):
        raise ConfigError("give `spend`, or set it to null and say why in `no_spend_reason`")
    if raw["spend"] is not None and not (isinstance(raw["spend"].get("cost_cents"), int) and raw["spend"]["cost_cents"] > 0
                             and raw["spend"].get("cap_env")):
        raise ConfigError("`spend` needs a whole-number cost_cents above 0 and a cap_env")
    if len(set(raw["actions"])) < 2 or len(set(raw["occurrences"])) < 2:
        raise ConfigError("give at least two different actions and two different occurrences")
    if not isinstance(raw["max_attempts"], int) or raw["max_attempts"] < 1:
        raise ConfigError("max_attempts must be a whole number, 1 or more")
    if "id_field" not in raw["receipts"] or not ("file" in raw["receipts"] or "command" in raw["receipts"]):
        raise ConfigError("`receipts` needs id_field, and a file or a command")
    cfg = {"items_field": "items", "id_field": "id", "dedupe_header": None, "env": {}, "hold_seconds": 5,
           "settle_seconds": 2, "run_timeout_seconds": 30}
    cfg.update(raw, folder=path.parent)
    swap = lambda cmd: [sys.executable if part == "{python}" else part for part in cmd]
    cfg["command"] = swap(raw["command"])
    if "command" in raw["receipts"]:
        cfg["receipts"] = dict(raw["receipts"], command=swap(raw["receipts"]["command"]))
    return cfg


def run_all(cfg, only=None):
    names = [n for n in SCENARIOS if not only or n in only]
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        return list(pool.map(lambda n: check(cfg, n), names))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("--only", nargs="+", choices=list(SCENARIOS))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        results = run_all(load(args.config), args.only)
    except (ConfigError, OSError) as e:
        print("CONFIG ERROR: %s" % e, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            print("%-8s %-17s %s" % (r["verdict"], r["scenario"], SCENARIOS[r["scenario"]]))
            for line in r["detail"]:
                print("         - " + line)
        tally = [r["verdict"] for r in results]
        print("\n" + ", ".join("%d %s" % (tally.count(v), v) for v in ("PASS", "FAIL", "UNKNOWN", "SKIP") if v in tally))
    verdicts = {r["verdict"] for r in results}
    return 1 if "FAIL" in verdicts else 2 if "UNKNOWN" in verdicts else 0


if __name__ == "__main__":
    sys.exit(main())
