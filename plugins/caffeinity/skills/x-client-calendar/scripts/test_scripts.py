#!/usr/bin/env python3
"""Self-check for check_posts.py and analyze_posts.py: python -I -B scripts/test_scripts.py"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECK, ANALYZE = HERE / "check_posts.py", HERE / "analyze_posts.py"
failures = []


def run(script, *args):
    p = subprocess.run([sys.executable, "-I", "-B", str(script), *args], capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout + p.stderr


def expect(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else "  " + detail))
    if not cond:
        failures.append(name)


def posts_file(tmp, posts):
    f = Path(tmp) / "posts.json"
    f.write_text(json.dumps(posts), encoding="utf-8")
    return str(f)


with tempfile.TemporaryDirectory() as tmp:
    # --- check_posts.py
    ok = [{"date": "2026-12-07", "weekday": "Mon", "type": "post", "text": "Short and plain.\nskillsmith.tech"}]
    rc, out = run(CHECK, posts_file(tmp, ok))
    expect("clean post passes", rc == 0 and "0 fail, 0 warn" in out, out)

    long_text = "a" * 281
    rc, out = run(CHECK, posts_file(tmp, [{"date": "2026-12-07", "type": "post", "text": long_text}]))
    expect("281 characters fails", rc == 1 and "281 characters" in out, out)

    url_post = "a" * 250 + " https://example.com/" + "b" * 200
    rc, out = run(CHECK, posts_file(tmp, [{"date": "2026-12-07", "type": "post", "text": url_post}]))
    expect("a long URL counts as 23", rc == 0, out)

    rc, out = run(CHECK, posts_file(tmp, [{"date": "2026-12-07", "weekday": "Tue", "type": "post", "text": "hi"}]))
    expect("wrong weekday fails", rc == 1 and "is a Mon" in out, out)

    rc, out = run(CHECK, posts_file(tmp, [{"date": "12/07/2026", "weekday": "Mon", "type": "post", "text": "hi"}]))
    expect("bad date format fails", rc == 1 and "YYYY-MM-DD" in out, out)

    rc, out = run(CHECK, posts_file(tmp, [{"date": "2026-12-07", "type": "post", "text": "   "}]))
    expect("empty text fails", rc == 1 and "empty text" in out, out)

    near = "x" * 250 + " CLAUDE.md AGENTS.md"
    rc, out = run(CHECK, posts_file(tmp, [{"date": "2026-12-07", "type": "post", "text": near}]))
    expect("filename auto-link risk warns, does not fail", rc == 0 and "WARN" in out and "auto-linked" in out, out)

    thread = "1/ first tweet\n\n2/ " + "y" * 281
    rc, out = run(CHECK, posts_file(tmp, [{"date": "2026-12-09", "type": "thread", "text": thread}]))
    expect("thread tweets are checked one by one", rc == 1 and "tweet 2" in out, out)

    rc, out = run(CHECK, posts_file(tmp, [{"date": "2026-12-09", "type": "thread", "text": "1/ one\n\n2/ two"}]))
    expect("short thread passes", rc == 0, out)

    dup = [{"date": "2026-12-07", "type": "post", "text": "Same text"}, {"date": "2026-12-08", "type": "post", "text": "same  text"}]
    rc, out = run(CHECK, posts_file(tmp, dup))
    expect("duplicate warns", "duplicates" in out and rc == 0, out)

    style = [{"date": "2026-12-07", "type": "post", "text": "Big news! #a #b #c \U0001F680"}]
    rc, out = run(CHECK, posts_file(tmp, style))
    expect("emoji, hashtags, exclamation warn", all(w in out for w in ("emoji", "hashtags", "exclamation")), out)

    facts = Path(tmp) / "facts.json"
    facts.write_text(json.dumps(["13", "42+"]), encoding="utf-8")
    nums = [{"date": "2026-12-07", "type": "post", "text": "13 skills, 42+ listed, 99 installs. See https://x.com/a/1"}]
    rc, out = run(CHECK, posts_file(tmp, nums), "--facts", str(facts))
    expect("unverified number warns", "number 99" in out and "number 13" not in out and "number 42" not in out, out)

    # --- analyze_posts.py
    def post(i, likes, text, bm=0, hour=10, media=None, uid="u1"):
        d = {"id": str(i), "author_id": uid, "created_at": "2026-12-01T%02d:00:00.000Z" % hour, "text": text,
             "public_metrics": {"like_count": likes, "reply_count": 1, "retweet_count": 0, "quote_count": 0,
                                "bookmark_count": bm, "impression_count": likes * 50}}
        if media:
            d["attachments"] = {"media_keys": [media]}
        return d

    resp = {"data": [post(1, 900, "Short post with a question?", bm=100, media="m1"),
                     post(2, 800, "L" * 600, bm=1200, hour=16),
                     post(3, 4, "I build AI agents. Taking 2 clients. DM me", hour=9, uid="u2"),
                     post(4, 12, "Looking to connect with builders #connect", uid="u2")],
            "includes": {"users": [{"id": "u1", "username": "big", "public_metrics": {"followers_count": 5000}},
                                   {"id": "u2", "username": "small", "public_metrics": {"followers_count": 30}}],
                         "media": [{"media_key": "m1", "type": "video"}]}}
    f1 = Path(tmp) / "r1.json"
    f1.write_text("noise before the object\n" + json.dumps(resp), encoding="utf-8")
    f2 = Path(tmp) / "r2.json"
    f2.write_text(json.dumps({"data": [resp["data"][0]], "includes": resp["includes"]}), encoding="utf-8")  # duplicate id
    rc, out = run(ANALYZE, str(f1), str(f2), "--min-likes", "500", "--json")
    s = json.loads(out) if rc == 0 else {}
    expect("analyze reads files and de-duplicates", s.get("posts") == 4, out)
    expect("analyze counts high-engagement posts", s.get("high_engagement") == 2, out)
    expect("analyze counts video and questions", s.get("with_video_high") == 1 and s.get("with_question_high") == 1, out)
    expect("analyze compares long and short bookmarks per like", s.get("bookmarks_per_like_long") == 1.5, out)
    expect("analyze finds offer and roll-call posts", s.get("offer_posts", {}).get("n") == 1 and s.get("roll_call_posts", {}).get("n") == 1, out)
    rc, out = run(ANALYZE, str(f1), "--min-likes", "500")
    expect("analyze text report prints the top list", rc == 0 and "Top posts by likes" in out and "@big" in out, out)
    empty = Path(tmp) / "empty.json"
    empty.write_text("{}", encoding="utf-8")
    rc, out = run(ANALYZE, str(empty))
    expect("analyze fails clearly on no posts", rc == 1 and "No posts found" in out, out)

print("\n%d failed" % len(failures) if failures else "\nall passed")
sys.exit(1 if failures else 0)
