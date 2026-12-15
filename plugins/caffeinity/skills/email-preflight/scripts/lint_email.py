#!/usr/bin/env python3
"""Lint one outgoing email payload before it is shown to the user for approval.

Usage: lint_email.py payload.json

payload.json keys:
  expected_from  address the user wants this sent from
  from           address the connector will actually send from ("" if unknown)
  to, cc, bcc    lists of addresses
  subject        string
  body_html      HTML body ("" if none)
  body_text      plain-text body or alternative
  attachments    list of {"path": ..., "filename": ...}

Prints one line per finding. Exit code 1 if any FAIL, otherwise 0.
WARN lines need judgement. INFO lines are facts to show the user.
"""
import datetime
import hashlib
import json
import os
import re
import sys
from html.parser import HTMLParser

TLDS = ("com|net|org|io|ai|dev|app|tech|co|me|in|ae|sa|qa|uk|us|eu|de|fr|info|biz|xyz|"
        "edu|gov|cloud|site|online|ly|gg|to|so|sh|page|link")
# A token mail clients turn into a link on their own: bare domain, optional path.
BARE = re.compile(r"(?<![@\w./-])((?:[A-Za-z0-9-]+\.)+(?:%s))(?![\w-])(/[^\s<>\"')\]]*)?" % TLDS, re.I)
URL = re.compile(r"\b(?:https?://|www\.)\S+", re.I)
EMAIL = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
EMAIL_IN_TEXT = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PLACEHOLDER = re.compile(r"\[[^\]\n]{0,40}\?\]|\[(?:name|company|role|recruiter)[^\]]*\]|\{\{.*?\}\}|\bTODO\b|\bXXX\b|lorem ipsum", re.I)
MARKDOWN = re.compile(r"\*\*[^*\n]+\*\*|^#{1,6} |`[^`\n]+`|\[[^\]\n]+\]\([^)\n]+\)", re.M)
REDIRECT = re.compile(r"google\.com/url\?|safelinks\.protection|//l\.facebook\.com|/redirect\?|[?&]utm_", re.I)
MENTIONS_ATTACHMENT = re.compile(r"\battach(?:ed|ment|ing)?\b|\benclosed\b", re.I)

fails, warns, infos = [], [], []


class Text(HTMLParser):
    """Collect text chunks outside <a>, and every href."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth_a = 0
        self.outside, self.all_text, self.links = [], [], []
        self._cur = None

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.depth_a += 1
            self._cur = [dict(attrs).get("href") or "", ""]
        elif tag in ("script", "style", "img"):
            warns.append(f"<{tag}> in body: many clients strip or block it")

    def handle_endtag(self, tag):
        if tag == "a" and self.depth_a:
            self.depth_a -= 1
            self.links.append(tuple(self._cur))
            self._cur = None

    def handle_data(self, data):
        self.all_text.append(data)
        if self.depth_a:
            self._cur[1] += data
        else:
            self.outside.append(data)


def bare_tokens(text):
    text = EMAIL_IN_TEXT.sub(" ", URL.sub(" ", text))
    return sorted({m.group(0) for m in BARE.finditer(text)})


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    p = json.load(open(sys.argv[1], encoding="utf-8"))
    html, text = p.get("body_html") or "", p.get("body_text") or ""

    # --- sender and recipients
    sender, want = (p.get("from") or "").lower(), (p.get("expected_from") or "").lower()
    if not sender:
        fails.append("sending account unknown: find out which address the connector sends from before any recipient sees mail")
    elif want and sender != want:
        fails.append(f"sends from {sender}, user expects {want}")
    else:
        infos.append(f"from {sender}")
    rcpts = [a for k in ("to", "cc", "bcc") for a in (p.get(k) or [])]
    if not p.get("to"):
        fails.append("no recipient in to")
    for a in rcpts:
        if not EMAIL.match(a):
            fails.append(f"not a valid address: {a!r}")
    if len(set(map(str.lower, rcpts))) != len(rcpts):
        fails.append("same address appears twice across to/cc/bcc")

    # --- subject
    subj = p.get("subject") or ""
    if not subj.strip():
        fails.append("empty subject")
    elif len(subj) > 90:
        warns.append(f"subject is {len(subj)} chars; phones cut it near 60")
    if PLACEHOLDER.search(subj):
        fails.append("placeholder left in subject")

    # --- body
    if not html and not text:
        fails.append("empty body")
    visible = text
    if html:
        t = Text()
        t.feed(html)
        visible = " ".join(t.all_text)
        for chunk in t.outside:
            for tok in bare_tokens(chunk):
                fails.append(f"bare link-like text outside <a>: {tok!r}. A link gets an explicit <a href=\"https://...\">; "
                             f"a name such as ASP.NET gets broken up (ASP<span>.</span>NET) so no client links it")
            for u in URL.findall(chunk):
                fails.append(f"raw URL in text: {u!r}. Put it in an <a> with readable link text")
        for href, label in t.links:
            if not re.match(r"(https://|mailto:|tel:)", href):
                fails.append(f"link {label!r} has href {href!r}: must start https://, mailto: or tel:")
            if REDIRECT.search(href):
                fails.append(f"link {label!r} goes through a redirect or tracking wrapper: {href[:70]}")
            if not label.strip():
                fails.append(f"link with no visible text: {href}")
            lab = BARE.search(label)
            if lab and lab.group(1).lower() not in href.lower():
                warns.append(f"link text {label!r} names a different site than its href {href!r}")
        if not text:
            warns.append("no plain-text alternative for the HTML body")
    else:
        for tok in bare_tokens(text):
            fails.append(f"plain-text body contains {tok!r}, which clients auto-link and may rewrite; send an HTML body instead")
        if URL.search(text):
            warns.append("plain-text body carries raw URLs; an HTML body with named links reads better")
    if MARKDOWN.search(html or text):
        fails.append("Markdown syntax in the body; it arrives as literal asterisks, hashes or brackets")
    if PLACEHOLDER.search(visible):
        fails.append(f"placeholder left in body: {PLACEHOLDER.search(visible).group(0)!r}")
    if re.search(r"\b(?:Hi|Hello|Dear)\s+,", visible):
        fails.append("greeting has an empty name slot")
    if html and re.search(r"(?m)^\s*[-*•]\s+\S", visible):
        warns.append("typed bullet characters in HTML; use <ul><li>")

    # --- attachments
    atts = p.get("attachments") or []
    if MENTIONS_ATTACHMENT.search(visible) and not atts:
        fails.append("body mentions an attachment but none is listed")
    if atts and not MENTIONS_ATTACHMENT.search(visible):
        warns.append("attachment present but the body never mentions it")
    for a in atts:
        path, name = a.get("path", ""), a.get("filename") or os.path.basename(a.get("path", ""))
        if not os.path.isfile(path):
            fails.append(f"attachment not found: {path}")
            continue
        size = os.path.getsize(path)
        if size == 0:
            fails.append(f"attachment is empty: {path}")
        if os.path.splitext(name)[1].lower() != os.path.splitext(path)[1].lower():
            fails.append(f"attachment name {name!r} does not match the file type of {path}")
        if re.search(r"(?i)draft|copy|final_?v?\d|\(\d+\)|untitled", name):
            warns.append(f"attachment name looks like a working file: {name!r}")
        digest = hashlib.sha256(open(path, "rb").read()).hexdigest()[:12]
        when = datetime.datetime.fromtimestamp(os.path.getmtime(path)).strftime("%Y-%m-%d %H:%M")
        infos.append(f"attachment {name}: {size / 1024:.0f} KB, saved {when}, sha256 {digest}")

    for kind, items in (("FAIL", fails), ("WARN", warns), ("INFO", infos)):
        for m in dict.fromkeys(items):
            print(f"{kind}  {m}")
    print(f"\n{len(set(fails))} fail, {len(set(warns))} warn")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
