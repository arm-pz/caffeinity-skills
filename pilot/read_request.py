#!/usr/bin/env python3
"""Write pilot-run/request.json from a dispatch's inputs or an issue form's body.

Usage:
  read_request.py OUT_DIR                 reads SOURCE_URL, SOURCE_TEXT, REQUEST_ID
  read_request.py OUT_DIR --issue-body F  reads the issue form's body from file F

The values come from env vars or a file, never from the command line, so nothing a
person typed is ever pasted into a shell command.
"""
import json
import os
import re
import sys
from pathlib import Path

MAX_TEXT = 20000
NO_RESPONSE = "_No response_"

# Headings in .github/ISSUE_TEMPLATE/skill-request.yml, matched loosely.
URL_HEADING = re.compile(r"post link", re.I)
TEXT_HEADING = re.compile(r"post.?s text|paste", re.I)


def parse_issue_body(body):
    """Split a rendered issue form ("### Label\\n\\nvalue") into {label: value}."""
    fields, label, lines = {}, None, []
    for line in body.replace("\r\n", "\n").split("\n"):
        m = re.match(r"^###\s+(.+?)\s*$", line)
        if m:
            if label is not None:
                fields[label] = "\n".join(lines).strip()
            label, lines = m.group(1), []
        elif label is not None:
            lines.append(line)
    if label is not None:
        fields[label] = "\n".join(lines).strip()
    return {k: ("" if v == NO_RESPONSE else v) for k, v in fields.items()}


def pick(fields, heading):
    for label, value in fields.items():
        if heading.search(label):
            return value
    return ""


def first_link(text):
    m = re.search(r"https?://[^\s<>\"')\]]+", text or "")
    return m.group(0) if m else ""


def clean_url(url):
    url = (url or "").strip()
    if not url:
        return ""
    url = first_link(url)
    return url if url.startswith(("https://", "http://")) else ""


def build(source_url, source_text, request_id):
    text = (source_text or "").strip()
    url = clean_url(source_url) or (first_link(text) if len(text) < 300 else "")
    if text and text == url:
        text = ""  # the person pasted only a link into the text box
    truncated = len(text) > MAX_TEXT
    return {
        "source_url": url,
        "source_text": text[:MAX_TEXT],
        "text_truncated": truncated,
        "request_id": (request_id or "").strip()[:80],
    }


def main(argv):
    if len(argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    out = Path(argv[1])
    out.mkdir(parents=True, exist_ok=True)
    if "--issue-body" in argv:
        body = Path(argv[argv.index("--issue-body") + 1]).read_text(encoding="utf-8")
        fields = parse_issue_body(body)
        req = build(pick(fields, URL_HEADING), pick(fields, TEXT_HEADING), os.environ.get("REQUEST_ID", ""))
    else:
        req = build(os.environ.get("SOURCE_URL", ""), os.environ.get("SOURCE_TEXT", ""), os.environ.get("REQUEST_ID", ""))
    (out / "request.json").write_text(json.dumps(req, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    ok = bool(req["source_url"] or req["source_text"])
    parts = [p for p, v in (("link", req["source_url"]), ("text", req["source_text"])) if v]
    print("request: " + (" + ".join(parts) if parts else "empty"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
