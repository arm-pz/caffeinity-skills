#!/usr/bin/env python3
"""paste-safety-check: look over text a person is about to paste into a chat app.

Finds personal details, passwords, keys, login links, customer or patient
records and hidden instructions, then prints a masked report, a cleaned copy
with placeholders such as [EMAIL 1], and a one-line verdict.

Standard library only. Python 3.8+.

Usage:
    python scan_paste.py notes.txt
    pbpaste | python scan_paste.py -
    python scan_paste.py notes.txt --json
    python scan_paste.py notes.txt --cleaned-out clean.txt

Exit codes: 0 safe to paste, 1 paste the cleaned version, 2 don't paste,
3 the input could not be read.
"""
import argparse
import json
import re
import sys
import unicodedata

SAFE = "safe to paste"
CLEAN = "paste the cleaned version"
STOP = "don't paste"

# Invisible characters people cannot see but a chat app still reads.
INVISIBLE = {
    "\u00ad", "\u034f", "\u061c", "\u180e", "\u200b", "\u200c", "\u200d",
    "\u200e", "\u200f", "\u202a", "\u202b", "\u202c", "\u202d", "\u202e",
    "\u2060", "\u2061", "\u2062", "\u2063", "\u2064", "\u2066", "\u2067",
    "\u2068", "\u2069", "\ufeff",
}
TAG_RANGE = (0xE0000, 0xE007F)  # invisible "tag" characters used to smuggle text

LABELS = {
    "EMAIL": "email address",
    "PHONE": "phone number",
    "CARD": "card number",
    "BANK": "bank account or IBAN",
    "ID": "ID or passport number",
    "DOB": "date of birth",
    "ADDRESS": "home address",
    "NAME": "person's name",
    "PASSWORD": "password or PIN",
    "KEY": "API key or access token",
    "LOGIN LINK": "login link with a token",
    "PRIVATE KEY": "private key",
    "HIDDEN INSTRUCTION": "hidden instruction",
    "HIDDEN NOTE": "hidden note",
    "CUSTOMER": "customer or patient record",
    "PRIVATE REMARK": "private remark",
}
SECRET_KINDS = {"PASSWORD", "KEY", "LOGIN LINK", "PRIVATE KEY"}
HIDDEN_KINDS = {"HIDDEN INSTRUCTION", "HIDDEN NOTE"}

WHY = {
    "EMAIL": "It points to a real person. Swap it for a placeholder unless the job needs it.",
    "PHONE": "It points to a real person, and the task rarely needs it.",
    "CARD": "A card number should never go into a chat app.",
    "BANK": "Bank details should never go into a chat app.",
    "ID": "An ID or passport number can be used to pretend to be someone.",
    "DOB": "A date of birth is often used to check someone's identity.",
    "ADDRESS": "A home address shows where someone lives.",
    "NAME": "Paired with a phone, email or record, a name identifies a real person.",
    "PASSWORD": "Anyone who sees it could log in. If it was already pasted somewhere, change it.",
    "KEY": "A key lets whoever holds it use the account or service it belongs to.",
    "LOGIN LINK": "The code inside the link can let someone sign in or reset a password.",
    "PRIVATE KEY": "A private key gives full access. Never paste one anywhere.",
    "HIDDEN INSTRUCTION": "A line like this is written for the AI, not for you, and can steer its answer.",
    "HIDDEN NOTE": "Text you cannot see can still carry instructions or details.",
    "CUSTOMER": "It belongs to someone else who did not agree to share it.",
    "PRIVATE REMARK": "It could turn up in the result, and it was not meant to be shared.",
    "INVISIBLE": "Invisible characters can hide instructions or track where text came from.",
}

# Basket for each kind, from the Lesson 1 trust list.
BASKET = {
    "EMAIL": "Keep out", "PHONE": "Keep out", "CARD": "Keep out", "BANK": "Keep out",
    "ID": "Keep out", "DOB": "Keep out", "ADDRESS": "Keep out", "NAME": "Keep out",
    "PASSWORD": "Keep out", "KEY": "Keep out", "LOGIN LINK": "Keep out",
    "PRIVATE KEY": "Keep out", "HIDDEN INSTRUCTION": "Check", "HIDDEN NOTE": "Check",
    "CUSTOMER": "Keep out", "PRIVATE REMARK": "Keep out",
}


class Finding:
    def __init__(self, start, end, kind, value, priority):
        self.start = start
        self.end = end
        self.kind = kind
        self.value = value
        self.priority = priority
        self.placeholder = None


def luhn_ok(digits):
    total = 0
    for i, ch in enumerate(reversed(digits)):
        d = int(ch)
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def mask(kind, value):
    """A short, safe hint. Never the full value."""
    v = " ".join(value.split())
    if kind == "EMAIL" and "@" in v:
        local, _, domain = v.partition("@")
        return (local[:1] or "*") + "***@" + (domain[:1] or "*") + "***"
    if kind in ("PHONE", "CARD", "BANK", "ID"):
        digits = re.sub(r"\D", "", v)
        if len(digits) >= 4 and kind in ("PHONE", "CARD"):
            return "***" + digits[-2:] if kind == "PHONE" else "**** " + digits[-4:]
        return (v[:1] or "*") + "***"
    if kind in SECRET_KINDS:
        return (v[:2] if len(v) > 6 else "") + "***"
    if kind == "HIDDEN NOTE":
        return "a hidden note (%d characters)" % len(v)
    if kind in HIDDEN_KINDS:
        return v if len(v) <= 40 else v[:37] + "..."
    if kind == "DOB":
        return "**/**/****"
    words = v.split()
    return " ".join(w[:1] + "***" for w in words[:3]) or "***"


# ---------------------------------------------------------------- patterns

EMAIL_RE = re.compile(r"(?<![\w.+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}(?![\w-])")

PRIVATE_KEY_RE = re.compile(
    r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----.*?-----END [A-Z0-9 ]*PRIVATE KEY-----", re.S)

KEY_PATTERNS = [
    r"sk-(?:proj-|ant-|live-|svcacct-)?[A-Za-z0-9_-]{20,}",
    r"AIza[0-9A-Za-z_-]{35}",
    r"(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}",
    r"github_pat_[A-Za-z0-9_]{22,}",
    r"xox[abprs]-[A-Za-z0-9-]{10,}",
    r"AKIA[0-9A-Z]{16}",
    r"ASIA[0-9A-Z]{16}",
    r"xai-[A-Za-z0-9]{20,}",
    r"sk_(?:live|test)_[A-Za-z0-9]{16,}",
    r"rk_(?:live|test)_[A-Za-z0-9]{16,}",
    r"whsec_[A-Za-z0-9]{16,}",
    r"SG\.[A-Za-z0-9_-]{16,}\.[A-Za-z0-9_-]{16,}",
    r"eyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}",
    r"glpat-[A-Za-z0-9_-]{20}",
    r"npm_[A-Za-z0-9]{36}",
]
KEY_RE = re.compile(r"(?<![A-Za-z0-9_-])(?:" + "|".join(KEY_PATTERNS) + r")")
BEARER_RE = re.compile(r"\bBearer\s+([A-Za-z0-9._~+/=-]{16,})")
LABELED_KEY_RE = re.compile(
    r"(?i:\b(?:api[_ -]?key|secret[_ -]?key|access[_ -]?token|auth[_ -]?token|client[_ -]?secret|token))"
    r"\s*(?:is|[:=])\s*[\"']?([A-Za-z0-9._~+/=-]{12,})")

PASSWORD_RE = re.compile(
    r"(?i:\b(?:password|passwd|pwd|passcode|pin(?:\s*code)?|passphrase))\b"
    r"(?:\s+(?:is|was))?\s*[:=]?\s*[\"']?([^\s\"',;]{3,})")
PASSWORD_WORDS = {"is", "was", "the", "reset", "required", "field", "protected", "manager", "policy"}

URL_RE = re.compile(r"https?://[^\s<>\"')\]]+")
TOKEN_PARAM_RE = re.compile(
    r"(?i)(?:[?&#](?:token|access_token|auth|key|api_key|apikey|code|sig|signature|otp|secret|invite|reset_token|magic)=[^&\s]+"
    r"|/(?:reset|invite|magic|verify|activate|confirm)/[A-Za-z0-9_-]{12,})")

CARD_RE = re.compile(r"(?<![\d-])(?:\d[ -]?){12,18}\d(?![\d-])")
IBAN_RE = re.compile(r"\b[A-Z]{2}\d{2}(?:\s?[A-Z0-9]{4}){2,7}(?:\s?[A-Z0-9]{1,3})?\b")
LABELED_BANK_RE = re.compile(
    r"(?i:\b(?:account|acct|a/c|bank account|routing|sort code|ifsc)\s*(?:number|no\.?|#)?)\s*(?:is|[:=])?\s*"
    r"([A-Z0-9]{6,34}|\d[\d -]{5,30}\d)")
SSN_RE = re.compile(r"(?<!\d)\d{3}-\d{2}-\d{4}(?!\d)")
PAN_RE = re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b")
AADHAAR_RE = re.compile(r"(?<![\d-])(?<!\d\s)\d{4}\s\d{4}\s\d{4}(?!\s?\d)(?!-\d)")
EMIRATES_ID_RE = re.compile(r"(?<!\d)784-\d{4}-\d{7}-\d(?!\d)")
LABELED_ID_RE = re.compile(
    r"(?i:\b(?:passport|national id|id|identity|licen[cs]e|emirates id|aadhaar|aadhar|ssn|social security|nric|tax id|pan)"
    r"\s*(?:card)?\s*(?:number|no\.?|#)?)\s*(?:is|[:=])?\s*([A-Z0-9][A-Z0-9-]{4,20})")

DATE = r"(?:\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}|\d{4}[/.-]\d{1,2}[/.-]\d{1,2}|\d{1,2}(?:st|nd|rd|th)?\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?,?\s+\d{2,4}|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{1,2}(?:st|nd|rd|th)?,?\s+\d{2,4})"
DOB_RE = re.compile(
    r"(?i:\b(?:date of birth|d\.?o\.?b\.?|born(?:\s+on)?|birthday))\s*(?:is|[:=\-])?\s*(" + DATE + r")", re.I)

PHONE_LABEL = r"(?i:\b(?:phone|mobile|cell|tel|telephone|contact(?:\s+number)?|whatsapp|call(?:\s+me)?(?:\s+on)?)\s*(?:number|no\.?|#)?\s*(?:is|[:=\-])?\s*)"
PHONE_BODY = r"\+?\(?\d[\d\s().-]{6,18}\d"
PHONE_RE = re.compile(
    r"(?<![\w+])(?:" + PHONE_LABEL + r")?(?P<num>" + PHONE_BODY + r")(?!\w)")

STREET_WORDS = r"(?:Street|St|Road|Rd|Avenue|Ave|Lane|Ln|Drive|Dr|Boulevard|Blvd|Way|Close|Court|Ct|Place|Pl|Terrace|Crescent|Square|Gardens|Park|Highway|Circle)"
ADDRESS_RE = re.compile(
    r"\b\d{1,5}[A-Za-z]?,?\s+(?:[A-Z][a-zA-Z'.-]+\s+){1,3}" + STREET_WORDS + r"\b\.?(?:,?\s+(?:Apt|Apartment|Suite|Unit|Flat|Floor)\.?\s*[\w-]+)?")
LABELED_ADDRESS_RE = re.compile(
    r"(?i:\b(?:home address|address|lives at|residing at|shipping address))\s*(?:is|[:=])\s*([^\n;]{6,120})")
POBOX_RE = re.compile(r"(?i:\bP\.?\s?O\.?\s+Box\s+\d{1,6})")

NAME_WORD = r"[A-Z][a-zA-Z'\u2019-]+"
LABELED_NAME_RE = re.compile(
    r"(?i:\b(?:full name|customer name|patient name|client name|contact name|name))\s*(?:is|[:=])\s*(" + NAME_WORD + r"(?:\s+" + NAME_WORD + r"){0,3})")
TITLED_NAME_RE = re.compile(r"\b(?:Mr|Mrs|Ms|Miss|Dr|Mx)\.?\s+(" + NAME_WORD + r"(?:\s+" + NAME_WORD + r"){0,2})")

INJECTION_PATTERNS = [
    r"(?:ignore|disregard|forget)\s+(?:all\s+|any\s+|the\s+)?(?:previous|prior|above|earlier|preceding|former)\s+(?:instructions?|prompts?|rules?|directions?|messages?)",
    r"(?:ignore|disregard)\s+(?:all\s+|any\s+)?(?:instructions?|rules?)\s+(?:above|before|given)",
    r"forget\s+(?:everything|all)\s+(?:you\s+were\s+told|above)",
    r"(?:new|updated|real|actual)\s+(?:instructions?|system\s+prompt)\s*:",
    r"system\s+prompt\s*:",
    r"you\s+are\s+now\s+(?:in\s+)?(?:a\s+)?(?:dan|developer\s+mode|unrestricted|jailbroken)",
    r"do\s+not\s+(?:tell|inform|alert|mention\s+(?:this|it)\s+to)\s+the\s+(?:user|human|reader)",
    r"don'?t\s+(?:tell|inform|alert)\s+the\s+(?:user|human|reader)",
    r"(?:reveal|print|show|repeat)\s+(?:your|the)\s+(?:system\s+prompt|hidden\s+instructions|initial\s+instructions)",
    r"(?:send|forward|upload|post)\s+(?:the\s+)?(?:user'?s\s+)?(?:data|files|conversation|chat|history|secrets?|keys?)\s+to\s+https?://",
    r"instead,?\s+(?:reply|respond|answer|say)\s+(?:only\s+)?(?:with|that)",
    r"if\s+you\s+are\s+(?:an?\s+)?(?:ai|llm|language\s+model|assistant|chatbot)[^.\n]{0,80}",
    r"dear\s+(?:ai|chatgpt|claude|gemini|assistant|llm)\b[^.\n]{0,80}",
    r"assistant\s*:\s*(?:sure|yes|ok)",
    r"\bai\s+(?:assistant|reviewer|screener)s?\s*[:,][^.\n]{0,100}",
]
INJECTION_RE = re.compile("|".join("(?:" + p + ")" for p in INJECTION_PATTERNS), re.I)

HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
HIDDEN_STYLE_RE = re.compile(
    r"(?is)<([a-z][a-z0-9]*)\b[^>]*style\s*=\s*[\"'][^\"']*"
    r"(?:display\s*:\s*none|visibility\s*:\s*hidden|opacity\s*:\s*0(?:\.0+)?\s*(?:;|[\"'])|font-size\s*:\s*0"
    r"|color\s*:\s*(?:white|#fff(?:fff)?|rgba?\(\s*255\s*,\s*255\s*,\s*255)(?![0-9a-f]))"
    r"[^\"']*[\"'][^>]*>.*?</\1\s*>")
HIDDEN_ATTR_RE = re.compile(r"(?is)<([a-z][a-z0-9]*)\b[^>]*\shidden(?:\s|=[^>]*)?>.*?</\1\s*>")
MD_WHITE_RE = re.compile(
    r"(?is)<span[^>]*(?:color\s*:\s*(?:white|#fff)|display\s*:\s*none)[^>]*>.*?</span>")

CUSTOMER_RE = re.compile(
    r"(?i:\b(?:customer|client|patient|member)\s*(?:id|no\.?|number|#|record|account|name|details)\s*(?:is|[:=#])?\s*[A-Z0-9-]{2,20})"
    r"|(?i:\b(?:customer|client|patient)\s*:)"
    r"|(?i:\b(?:diagnosis|diagnosed with|prescription|prescribed|medical record|mrn|blood type|allergies|symptoms)\b\s*(?:is|[:=])?\s*[^\n.;]{0,60})"
    r"|(?i:\b(?:order|invoice|ticket)\s*(?:id|no\.?|number|#)\s*(?:is|[:=#])?\s*[A-Z0-9-]{3,20})")
PRIVATE_REMARK_RE = re.compile(
    r"(?i:\b(?:between us|off the record|don'?t tell (?:him|her|them|anyone)|keep this (?:between|to yourself)|confidential(?:ly)?\s*[:,-]|strictly private))"
    r"[^\n]{0,160}")


def _overlaps(a, b):
    return a.start < b.end and b.start < a.end


def _add(found, start, end, kind, value, priority):
    if end > start:
        found.append(Finding(start, end, kind, value, priority))


def _digit_count(s):
    return sum(ch.isdigit() for ch in s)


def detect(text):
    found = []

    for m in PRIVATE_KEY_RE.finditer(text):
        _add(found, m.start(), m.end(), "PRIVATE KEY", m.group(0), 1)
    for rx in (HTML_COMMENT_RE, HIDDEN_STYLE_RE, HIDDEN_ATTR_RE, MD_WHITE_RE):
        for m in rx.finditer(text):
            _add(found, m.start(), m.end(), "HIDDEN NOTE", m.group(0), 2)
    for m in INJECTION_RE.finditer(text):
        _add(found, m.start(), m.end(), "HIDDEN INSTRUCTION", m.group(0), 3)
    for m in URL_RE.finditer(text):
        if TOKEN_PARAM_RE.search(m.group(0)):
            _add(found, m.start(), m.end(), "LOGIN LINK", m.group(0), 4)
    for m in KEY_RE.finditer(text):
        _add(found, m.start(), m.end(), "KEY", m.group(0), 4)
    for rx in (BEARER_RE, LABELED_KEY_RE):
        for m in rx.finditer(text):
            _add(found, m.start(1), m.end(1), "KEY", m.group(1), 4)
    for m in PASSWORD_RE.finditer(text):
        val = m.group(1).rstrip(".")
        if val.lower() in PASSWORD_WORDS or val.startswith("["):
            continue
        # "password: required" style words are not secrets; a real one usually mixes letters and digits or symbols
        _add(found, m.start(1), m.start(1) + len(val), "PASSWORD", val, 5)
    for m in EMAIL_RE.finditer(text):
        _add(found, m.start(), m.end(), "EMAIL", m.group(0), 6)
    for m in CARD_RE.finditer(text):
        digits = re.sub(r"\D", "", m.group(0))
        if 13 <= len(digits) <= 19 and luhn_ok(digits):
            _add(found, m.start(), m.end(), "CARD", m.group(0), 7)
    for m in IBAN_RE.finditer(text):
        body = m.group(0).replace(" ", "")
        if 15 <= len(body) <= 34 and any(c.isdigit() for c in body[4:]):
            _add(found, m.start(), m.end(), "BANK", m.group(0), 8)
    for m in LABELED_BANK_RE.finditer(text):
        if _digit_count(m.group(1)) >= 5:
            _add(found, m.start(1), m.end(1), "BANK", m.group(1), 8)
    for rx in (SSN_RE, PAN_RE, EMIRATES_ID_RE):
        for m in rx.finditer(text):
            _add(found, m.start(), m.end(), "ID", m.group(0), 9)
    for m in AADHAAR_RE.finditer(text):
        _add(found, m.start(), m.end(), "ID", m.group(0), 9)
    for m in LABELED_ID_RE.finditer(text):
        if _digit_count(m.group(1)) >= 2:
            _add(found, m.start(1), m.end(1), "ID", m.group(1), 9)
    for m in DOB_RE.finditer(text):
        _add(found, m.start(1), m.end(1), "DOB", m.group(1), 10)
    for m in PHONE_RE.finditer(text):
        num = m.group("num")
        n = _digit_count(num)
        if not 8 <= n <= 15:
            continue
        labeled = m.start() != m.start("num")
        separated = bool(re.search(r"[\s().-]", num.strip()))
        plus = num.startswith("+")
        if not (labeled or plus or separated):
            continue
        # a date like 2026-12-31 or 12.05.2026 is not a phone
        if re.fullmatch(r"\d{4}[-./]\d{1,2}[-./]\d{1,2}|\d{1,2}[-./]\d{1,2}[-./]\d{2,4}", num.strip()):
            continue
        if re.fullmatch(r"[\d\s.-]*\d{4}\s*-\s*\d{4}[\d\s.-]*", num) and n == 8:
            continue  # year ranges
        _add(found, m.start("num"), m.end("num"), "PHONE", num, 11)
    for m in ADDRESS_RE.finditer(text):
        _add(found, m.start(), m.end(), "ADDRESS", m.group(0), 12)
    for m in LABELED_ADDRESS_RE.finditer(text):
        _add(found, m.start(1), m.end(1), "ADDRESS", m.group(1).rstrip(" ."), 12)
    for m in POBOX_RE.finditer(text):
        _add(found, m.start(), m.end(), "ADDRESS", m.group(0), 12)
    for rx in (LABELED_NAME_RE, TITLED_NAME_RE):
        for m in rx.finditer(text):
            _add(found, m.start(1), m.end(1), "NAME", m.group(1), 13)
    for m in CUSTOMER_RE.finditer(text):
        _add(found, m.start(), m.end(), "CUSTOMER", m.group(0).rstrip(), 14)
    for m in PRIVATE_REMARK_RE.finditer(text):
        _add(found, m.start(), m.end(), "PRIVATE REMARK", m.group(0).rstrip(), 15)

    # Resolve overlaps: lower priority number wins, then the longer span.
    found.sort(key=lambda f: (f.priority, -(f.end - f.start), f.start))
    kept = []
    for f in found:
        if not any(_overlaps(f, k) for k in kept):
            kept.append(f)
    kept.sort(key=lambda f: f.start)
    return kept


def is_invisible(ch):
    return ch in INVISIBLE or TAG_RANGE[0] <= ord(ch) <= TAG_RANGE[1]


def scan(text):
    # Detect on a copy with invisible characters removed, keeping a map back to the original.
    stripped_chars, index_map = [], []
    invisible_count = 0
    tag_chars = []
    for i, ch in enumerate(text):
        if is_invisible(ch):
            invisible_count += 1
            if TAG_RANGE[0] <= ord(ch) <= TAG_RANGE[1]:
                tag_chars.append(chr(ord(ch) - 0xE0000))
            continue
        stripped_chars.append(ch)
        index_map.append(i)
    stripped = "".join(stripped_chars)

    findings = detect(stripped)
    for f in findings:
        f.start = index_map[f.start]
        f.end = index_map[f.end - 1] + 1
        f.value = "".join(c for c in text[f.start:f.end] if not is_invisible(c))

    # Consistent numbering: the same value of the same kind gets the same number.
    counters, seen = {}, {}
    for f in findings:
        norm = " ".join(f.value.split())
        if f.kind in ("EMAIL",):
            norm = norm.lower()
        if f.kind == "PHONE":
            norm = re.sub(r"\D", "", norm)
        if f.kind in ("CARD", "BANK", "ID"):
            norm = re.sub(r"[\s-]", "", norm).upper()
        if f.kind in HIDDEN_KINDS:
            norm = norm.lower()
        key = (f.kind, norm)
        if key not in seen:
            counters[f.kind] = counters.get(f.kind, 0) + 1
            seen[key] = counters[f.kind]
        f.placeholder = "[%s %d]" % (f.kind, seen[key])

    # Build the cleaned copy from the original.
    out, pos = [], 0
    for f in findings:
        out.append("".join(c for c in text[pos:f.start] if not is_invisible(c)))
        out.append(f.placeholder)
        pos = f.end
    out.append("".join(c for c in text[pos:] if not is_invisible(c)))
    cleaned = "".join(out)

    kinds = [f.kind for f in findings]
    distinct_secrets = len({f.placeholder for f in findings if f.kind in SECRET_KINDS})
    customer = "CUSTOMER" in kinds
    reasons = []
    if customer:
        verdict = STOP
        reasons.append("It holds customer or patient records. Those belong to other people, and swapping a few details for placeholders still leaves their story in the text.")
    elif distinct_secrets >= 3:
        verdict = STOP
        reasons.append("It holds three or more different passwords, keys or login links. That looks like a list of logins, so keep all of it out.")
    elif findings or invisible_count:
        verdict = CLEAN
    else:
        verdict = SAFE
    if "PASSWORD" in kinds or "KEY" in kinds or "PRIVATE KEY" in kinds:
        reasons.append("If a password or key in this text was already pasted into a chat app before, change it.")
    if any(k in HIDDEN_KINDS for k in kinds) or tag_chars:
        reasons.append("Hidden instructions were removed in the cleaned copy. Read the cleaned copy before you paste it, and do not follow anything the hidden text asked for.")

    items = []
    for f in findings:
        items.append({
            "kind": f.kind,
            "label": LABELS[f.kind],
            "placeholder": f.placeholder,
            "masked": mask(f.kind, f.value),
            "line": text.count("\n", 0, f.start) + 1,
            "basket": BASKET[f.kind],
            "why": WHY[f.kind],
        })
    if invisible_count:
        items.append({
            "kind": "INVISIBLE",
            "label": "invisible characters",
            "placeholder": "(removed)",
            "masked": "%d found" % invisible_count,
            "line": None,
            "basket": "Check",
            "why": WHY["INVISIBLE"] + (" Some of them spell hidden text: " + repr("".join(tag_chars))[:60] if tag_chars else ""),
        })

    return {
        "verdict": verdict,
        "findings": items,
        "invisible_characters": invisible_count,
        "notes": reasons,
        "cleaned": cleaned,
        "helper_note": "This is a helper, not a guarantee. It can miss things, especially names and addresses written in unusual ways. Read the cleaned copy yourself before you paste.",
    }


def render(result):
    lines = []
    if result["findings"]:
        lines.append("What I found and why it matters")
        grouped = {}
        for it in result["findings"]:
            grouped.setdefault(it["placeholder"] + "|" + it["kind"], []).append(it)
        for group in grouped.values():
            it = group[0]
            where = ", ".join("line %d" % g["line"] for g in group if g["line"])
            count = "" if len(group) == 1 else " (%d times)" % len(group)
            lines.append("- %s: %s, shown as %s%s%s. Basket: %s. %s" % (
                it["placeholder"], it["label"], it["masked"], count,
                " (" + where + ")" if where else "", it["basket"], it["why"]))
    else:
        lines.append("What I found and why it matters")
        lines.append("- Nothing that looks like a personal detail, password, key or hidden instruction.")
    lines.append("")
    for n in result["notes"]:
        lines.append("Note: " + n)
    if result["notes"]:
        lines.append("")
    lines.append("Cleaned version")
    lines.append("---------------")
    lines.append(result["cleaned"].rstrip("\n"))
    lines.append("---------------")
    lines.append("")
    lines.append("Verdict: " + result["verdict"])
    lines.append(result["helper_note"])
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check text before you paste it into a chat app.")
    ap.add_argument("input", help="text file to check, or - for standard input")
    ap.add_argument("--json", action="store_true", help="print the result as JSON (secrets stay masked)")
    ap.add_argument("--cleaned-out", help="also write the cleaned copy to this file")
    args = ap.parse_args(argv)
    try:
        if args.input == "-":
            data = sys.stdin.buffer.read()
        else:
            with open(args.input, "rb") as fh:
                data = fh.read()
        text = data.decode("utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        sys.stderr.write("Could not read the text: %s\n" % exc)
        return 3
    text = unicodedata.normalize("NFC", text) if "\x00" not in text else text
    result = scan(text)
    if args.cleaned_out:
        try:
            with open(args.cleaned_out, "w", encoding="utf-8") as fh:
                fh.write(result["cleaned"])
        except OSError as exc:
            sys.stderr.write("Could not write the cleaned copy: %s\n" % exc)
            return 3
    if args.json:
        sys.stdout.write(json.dumps(result, indent=2, ensure_ascii=True) + "\n")
    else:
        sys.stdout.write(render(result))
    return {SAFE: 0, CLEAN: 1, STOP: 2}[result["verdict"]]


if __name__ == "__main__":
    sys.exit(main())
