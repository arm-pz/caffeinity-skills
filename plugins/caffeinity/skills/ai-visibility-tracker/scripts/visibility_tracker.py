#!/usr/bin/env python3
"""ai-visibility-tracker: log and score how AI assistants answer buyer questions.

Standard library only. Reads logged runs; never calls a model and never invents
answers, rankings or citations.

Commands:
  init DIR --brand NAME [--alias A ...] --competitors "A,B" [--questions FILE] [--brand-domain D ...]
  template DIR [-o FILE] [--engines chatgpt,claude,gemini,perplexity]
  ingest DIR FILE [FILE ...]        validate and add logged runs (.jsonl or .csv)
  log DIR [--month YYYY-MM]         compact tracker log, one line per run
  sov DIR [--month YYYY-MM]         share of voice and win matrix, overall and per engine
  outreach DIR [--month YYYY-MM] [--top N]   cited-domain partnership/content to-do list
  trends DIR                       monthly rollups with month-over-month deltas
  report DIR [--month YYYY-MM] [-o FILE]    sov + outreach + trends in one markdown report
"""
import argparse
import csv
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

ENGINES = ("chatgpt", "claude", "gemini", "perplexity")
ENGINE_ALIASES = {
    "chatgpt": "chatgpt", "chat-gpt": "chatgpt", "chat gpt": "chatgpt", "gpt": "chatgpt",
    "openai": "chatgpt", "claude": "claude", "anthropic": "claude", "gemini": "gemini",
    "google gemini": "gemini", "perplexity": "perplexity", "perplexity.ai": "perplexity",
    "pplx": "perplexity",
}
LOG_NAME = "log.jsonl"
# Short or mobile hosts folded into the site people know.
DOMAIN_ALIASES = {"youtu.be": "youtube.com", "m.youtube.com": "youtube.com",
                  "old.reddit.com": "reddit.com", "np.reddit.com": "reddit.com"}


class TrackerError(Exception):
    pass


# ---------------------------------------------------------------- helpers

def norm_engine(value):
    key = " ".join(str(value or "").strip().lower().replace("_", "-").split())
    return ENGINE_ALIASES.get(key)


def norm_domain(url):
    """Lowercase host without scheme, credentials, port, path or a leading www."""
    u = str(url or "").strip().strip("<>\"'")
    if not u:
        return None
    if not re.match(r"^[a-z][a-z0-9+.-]*://", u, re.I):
        u = "http://" + u.lstrip("/")
    try:
        host = urlsplit(u).hostname
    except ValueError:
        return None
    if not host:
        return None
    host = host.lower().rstrip(".")
    if host.startswith("www."):
        host = host[4:]
    return DOMAIN_ALIASES.get(host, host) or None


def split_urls(value):
    if value is None:
        return []
    if isinstance(value, list):
        items = []
        for v in value:
            items.extend(split_urls(v))
        return items
    text = str(value).strip()
    if not text:
        return []
    if text.startswith("["):
        try:
            return split_urls(json.loads(text))
        except ValueError:
            pass
    parts = [p for p in re.split(r"[\s,;|]+", text) if p]
    return parts


def alias_pattern(alias):
    return re.compile(r"(?<![A-Za-z0-9])" + re.escape(alias.strip()) + r"(?![A-Za-z0-9])", re.I)


def first_mention(text, aliases):
    best = None
    for a in aliases:
        if not a or not a.strip():
            continue
        m = alias_pattern(a).search(text or "")
        if m and (best is None or m.start() < best):
            best = m.start()
    return best


def parse_date(value):
    s = str(value or "").strip()
    if not s:
        return None
    try:
        return dt.date.fromisoformat(s[:10])
    except ValueError:
        return None


def parse_bool(value):
    if isinstance(value, bool):
        return value
    s = str(value).strip().lower()
    if s in ("true", "yes", "y", "1", "named"):
        return True
    if s in ("false", "no", "n", "0", "not named", "absent"):
        return False
    return None


def pct(num, den):
    return None if not den else round(100.0 * num / den, 1)


def fmt_pct(v):
    return "n/a" if v is None else f"{v:.1f}%"


def fmt_delta(v):
    return "n/a" if v is None else f"{v:+.1f}pp"


# ---------------------------------------------------------------- workspace

def load_config(ws):
    p = Path(ws) / "config.json"
    if not p.exists():
        raise TrackerError(f"no config.json in {ws}; run init first")
    return json.loads(p.read_text(encoding="utf-8"))


def load_questions(ws):
    p = Path(ws) / "questions.json"
    if not p.exists():
        return []
    return json.loads(p.read_text(encoding="utf-8"))


def load_log(ws):
    p = Path(ws) / LOG_NAME
    rows = []
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rows.append(json.loads(line))
    return rows


def read_questions_file(path):
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    out = []
    if p.suffix.lower() == ".json":
        data = json.loads(text)
        if isinstance(data, dict):
            data = data.get("questions", [])
        for i, item in enumerate(data, 1):
            if isinstance(item, dict):
                out.append({"id": str(item.get("id") or f"q{i:02d}"), "text": str(item.get("text") or "").strip()})
            else:
                out.append({"id": f"q{i:02d}", "text": str(item).strip()})
    elif p.suffix.lower() == ".csv":
        for i, row in enumerate(csv.DictReader(text.splitlines()), 1):
            qid = (row.get("id") or row.get("question_id") or f"q{i:02d}").strip()
            qtext = (row.get("text") or row.get("question") or "").strip()
            out.append({"id": qid, "text": qtext})
    else:
        n = 0
        for line in text.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            n += 1
            m = re.match(r"^(q\d+)\s*[\t|:]\s*(.+)$", line, re.I)
            if m:
                out.append({"id": m.group(1).lower(), "text": m.group(2).strip()})
            else:
                line = re.sub(r"^\d+[.)]\s*", "", line)
                out.append({"id": f"q{n:02d}", "text": line})
    return [q for q in out if q["text"]]


def split_list(value):
    if not value:
        return []
    if isinstance(value, list):
        out = []
        for v in value:
            out.extend(split_list(v))
        return out
    return [x.strip() for x in str(value).split(",") if x.strip()]


def cmd_init(args):
    ws = Path(args.dir)
    if (ws / "config.json").exists() and not args.force:
        raise TrackerError(f"{ws} already has config.json; pass --force to overwrite")
    brand = args.brand.strip()
    comps = []
    for c in split_list(args.competitors):
        if ":" in c:
            name, aliases = c.split(":", 1)
            alias_list = [name.strip()] + [a.strip() for a in aliases.split("|") if a.strip()]
        else:
            name, alias_list = c, [c]
        comps.append({"name": name.strip(), "aliases": alias_list})
    questions = read_questions_file(args.questions) if args.questions else []
    ids = [q["id"] for q in questions]
    if len(set(ids)) != len(ids):
        raise TrackerError("question IDs are not unique")
    ws.mkdir(parents=True, exist_ok=True)
    (ws / "runs").mkdir(exist_ok=True)
    (ws / "reports").mkdir(exist_ok=True)
    config = {
        "brand": {"name": brand, "aliases": [brand] + [a for a in (args.alias or []) if a.strip() and a.strip() != brand],
                  "domains": [d for d in (norm_domain(x) for x in (args.brand_domain or [])) if d]},
        "competitors": comps,
        "engines": list(ENGINES),
    }
    (ws / "config.json").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    (ws / "questions.json").write_text(json.dumps(questions, indent=2) + "\n", encoding="utf-8")
    print(f"initialized {ws}: brand={brand}, competitors={len(comps)}, questions={len(questions)}")
    if questions and not 25 <= len(questions) <= 50:
        print(f"note: {len(questions)} questions; the method uses 25-50 real buyer questions")
    if not questions:
        print("note: no questions yet; add them to questions.json (25-50 real buyer questions)")
    if not comps:
        print("note: no competitors set; wins and gap citations need a competitor list")
    return 0


def cmd_template(args):
    ws = Path(args.dir)
    questions = load_questions(ws)
    if not questions:
        raise TrackerError("questions.json is empty; add the buyer questions first")
    engines = [norm_engine(e) for e in split_list(args.engines)] or list(ENGINES)
    if None in engines:
        raise TrackerError("unknown engine in --engines")
    out = Path(args.output) if args.output else ws / "runs" / "template.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["question_id", "engine", "date", "response_text", "cited_urls"])
        for q in questions:
            for e in engines:
                w.writerow([q["id"], e, "", "", ""])
    print(f"wrote {out}: {len(questions) * len(engines)} rows to fill from real runs")
    return 0


# ---------------------------------------------------------------- ingest

def score_row(raw, config, qids, where):
    errors = []
    qid = str(raw.get("question_id") or raw.get("id") or "").strip()
    if not qid:
        errors.append("missing question_id")
    elif qids and qid not in qids:
        errors.append(f"unknown question_id {qid!r}")
    engine_raw = raw.get("engine")
    engine = norm_engine(engine_raw)
    if not str(engine_raw or "").strip():
        errors.append("missing engine")
    elif engine is None:
        errors.append(f"invalid engine {str(engine_raw).strip()!r} (use chatgpt, claude, gemini, perplexity)")
    date_raw = raw.get("date")
    date = parse_date(date_raw)
    if not str(date_raw or "").strip():
        errors.append("missing date")
    elif date is None:
        errors.append(f"invalid date {str(date_raw).strip()!r} (use YYYY-MM-DD)")
    text = str(raw.get("response_text") or raw.get("answer") or "")
    structured_named = raw.get("brand_named")
    has_structured = structured_named is not None and str(structured_named).strip() != ""
    if not text.strip() and not has_structured:
        errors.append("missing response_text (or structured brand_named)")
    if errors:
        return None, [f"{where}: {e}" for e in errors]

    brand = config["brand"]
    comps = config.get("competitors", [])
    positions = {}
    bpos = first_mention(text, brand.get("aliases") or [brand["name"]])
    if bpos is not None:
        positions[brand["name"]] = bpos
    for c in comps:
        cpos = first_mention(text, c.get("aliases") or [c["name"]])
        if cpos is not None:
            positions[c["name"]] = cpos

    if has_structured:
        named = parse_bool(structured_named)
        if named is None:
            return None, [f"{where}: brand_named must be true or false"]
        named_source = "logged"
    else:
        named = bpos is not None
        named_source = "detected"

    order = sorted(positions, key=lambda k: positions[k])
    rank = None
    rank_raw = raw.get("brand_rank")
    if rank_raw is not None and str(rank_raw).strip() != "":
        try:
            rank = int(str(rank_raw).strip())
        except ValueError:
            return None, [f"{where}: brand_rank must be an integer"]
    elif named and brand["name"] in order:
        rank = order.index(brand["name"]) + 1

    winner = None
    winner_raw = str(raw.get("winner") or "").strip()
    if winner_raw:
        low = winner_raw.lower()
        if low in ("none", "nobody", "no one", "-"):
            winner = None
        else:
            match = None
            for ent in [brand] + comps:
                if low in [a.lower() for a in (ent.get("aliases") or [ent["name"]])] or low == ent["name"].lower():
                    match = ent["name"]
            if match is None:
                return None, [f"{where}: winner {winner_raw!r} is not the brand or a listed competitor"]
            winner = match
    elif order:
        winner = order[0]

    urls = split_urls(raw.get("cited_urls") if raw.get("cited_urls") not in (None, "") else raw.get("citations"))
    domains = []
    for u in urls:
        d = norm_domain(u)
        if d and d not in domains:
            domains.append(d)
    comps_named = [c["name"] for c in comps if c["name"] in positions]
    logged_comps = raw.get("competitors_named")
    if not text.strip() and logged_comps not in (None, ""):
        wanted = split_list(logged_comps) if not isinstance(logged_comps, list) else [str(x) for x in logged_comps]
        for w in wanted:
            match = None
            for c in comps:
                if w.strip().lower() in [a.lower() for a in (c.get("aliases") or [c["name"]])]:
                    match = c["name"]
            if match is None:
                return None, [f"{where}: competitors_named value {w.strip()!r} is not a listed competitor"]
            if match not in comps_named:
                comps_named.append(match)
    if not text.strip() and winner is None and not winner_raw:
        if named and not comps_named:
            winner = brand["name"]
        elif not named and comps_named:
            winner = comps_named[0]
    row = {
        "question_id": qid,
        "engine": engine,
        "date": date.isoformat(),
        "month": date.isoformat()[:7],
        "week": "%d-W%02d" % date.isocalendar()[:2],
        "brand_named": bool(named),
        "named_source": named_source,
        "brand_rank": rank,
        "winner": winner,
        "competitors_named": comps_named,
        "cited_urls": urls,
        "cited_domains": domains,
        "text_hash": hashlib.sha1(text.strip().encode("utf-8")).hexdigest()[:12] if text.strip() else "",
    }
    if raw.get("run_id"):
        row["run_id"] = str(raw["run_id"]).strip()
    return row, []


def read_runs_file(path):
    p = Path(path)
    if p.is_dir():
        rows = []
        for child in sorted(p.iterdir()):
            if child.suffix.lower() in (".jsonl", ".ndjson", ".csv"):
                rows.extend(read_runs_file(child))
        return rows
    text = p.read_text(encoding="utf-8-sig")
    out = []
    if p.suffix.lower() == ".csv":
        for i, row in enumerate(csv.DictReader(text.splitlines()), 2):
            out.append((f"{p.name}:{i}", dict(row)))
    else:
        for i, line in enumerate(text.splitlines(), 1):
            if not line.strip():
                continue
            try:
                obj = json.loads(line)
            except ValueError:
                out.append((f"{p.name}:{i}", {"__bad__": True}))
                continue
            out.append((f"{p.name}:{i}", obj if isinstance(obj, dict) else {"__bad__": True}))
    return out


def row_key(row):
    if row.get("run_id"):
        return ("run_id", row["run_id"])
    return (row["question_id"], row["engine"], row["date"], tuple(row["cited_urls"]),
            row["brand_named"], row.get("winner"), row.get("text_hash", ""))


def cmd_ingest(args):
    ws = Path(args.dir)
    config = load_config(ws)
    qids = {q["id"] for q in load_questions(ws)}
    existing = load_log(ws)
    seen = {row_key(r) for r in existing}
    new_rows, errors, dupes = [], [], 0
    files = []
    for f in args.files:
        p = Path(f)
        if not p.exists():
            errors.append(f"{f}: file not found")
        else:
            files.append(p)
    raw_rows = []
    for p in files:
        raw_rows.extend(read_runs_file(p))
    for where, raw in raw_rows:
        if raw.get("__bad__"):
            errors.append(f"{where}: not a JSON object")
            continue
        row, errs = score_row(raw, config, qids, where)
        if errs:
            errors.extend(errs)
            continue
        k = row_key(row)
        if k in seen:
            dupes += 1
            continue
        seen.add(k)
        new_rows.append(row)
    if errors and not args.skip_invalid:
        print(f"rejected: {len(errors)} problem(s); nothing ingested")
        for e in errors[:50]:
            print("  " + e)
        return 1
    if new_rows:
        with (ws / LOG_NAME).open("a", encoding="utf-8") as f:
            for r in new_rows:
                f.write(json.dumps(r, ensure_ascii=True) + "\n")
    print(f"ingested {len(new_rows)} run(s); duplicates skipped {dupes}; invalid skipped {len(errors)}; log total {len(existing) + len(new_rows)}")
    for e in errors[:50]:
        print("  skipped " + e)
    return 0


# ---------------------------------------------------------------- scoring

def select(rows, month=None):
    return [r for r in rows if month is None or r["month"] == month]


def sov_stats(rows, config):
    brand = config["brand"]["name"]
    comps = [c["name"] for c in config.get("competitors", [])]

    def block(rs):
        n = len(rs)
        named = sum(1 for r in rs if r["brand_named"])
        wins = {brand: 0}
        for c in comps:
            wins[c] = 0
        none = 0
        other = 0
        for r in rs:
            w = r.get("winner")
            if w is None:
                none += 1
            elif w in wins:
                wins[w] += 1
            else:
                other += 1
        comp_named = {c: sum(1 for r in rs if c in r.get("competitors_named", [])) for c in comps}
        return {"runs": n, "brand_named": named, "brand_named_rate": pct(named, n),
                "wins": wins, "no_winner": none, "other_winner": other,
                "competitors_named": comp_named}

    out = {"overall": block(rows), "engines": {}}
    for e in ENGINES:
        rs = [r for r in rows if r["engine"] == e]
        if rs:
            out["engines"][e] = block(rs)
    replaced = {}
    for r in rows:
        if not r["brand_named"] and r.get("winner") and r["winner"] != brand:
            replaced[r["winner"]] = replaced.get(r["winner"], 0) + 1
    out["replaced_by"] = dict(sorted(replaced.items(), key=lambda kv: (-kv[1], kv[0])))
    return out


def render_sov(stats, config, label):
    brand = config["brand"]["name"]
    comps = [c["name"] for c in config.get("competitors", [])]
    lines = [f"## Share of voice ({label})", "",
             "| Scope | Runs | Brand named | Brand named % | " + " | ".join(f"{n} wins" for n in [brand] + comps) + " | No tracked winner |",
             "|---|---|---|---|" + "---|" * (len(comps) + 1) + "---|"]

    def line(name, b):
        wins = " | ".join(str(b["wins"].get(n, 0)) for n in [brand] + comps)
        return f"| {name} | {b['runs']} | {b['brand_named']} | {fmt_pct(b['brand_named_rate'])} | {wins} | {b['no_winner']} |"

    lines.append(line("overall", stats["overall"]))
    for e, b in stats["engines"].items():
        lines.append(line(e, b))
    lines.append("")
    if stats["replaced_by"]:
        lines.append("Named instead of the brand (runs where the brand was absent): " +
                     ", ".join(f"{k} {v}" for k, v in stats["replaced_by"].items()))
    else:
        lines.append("Named instead of the brand: none in these runs.")
    return "\n".join(lines)


DOMAIN_KINDS = [
    (("youtube.com", "youtu.be", "vimeo.com", "tiktok.com"), "video",
     "Make or sponsor a clear explainer video that answers the lost questions"),
    (("reddit.com", "news.ycombinator.com", "quora.com", "stackoverflow.com", "stackexchange.com"), "forum",
     "Join the cited threads with an honest, disclosed answer; no spam"),
    (("g2.com", "capterra.com", "trustradius.com", "getapp.com", "producthunt.com", "gartner.com",
      "softwareadvice.com", "trustpilot.com"), "review",
     "Claim or complete the listing and ask real customers for reviews"),
    (("medium.com", "substack.com", "dev.to", "linkedin.com", "hashnode.dev"), "publisher",
     "Pitch a guest post or partner with the author of the cited piece"),
    (("wikipedia.org",), "reference",
     "Check the cited article for accuracy; edit only through proper channels"),
    (("github.com",), "docs",
     "Improve public docs, examples or README coverage that models can read"),
]


def domain_kind(domain, brand_domains, comp_domains):
    if domain in brand_domains:
        return "own", "Your own site: check the cited page answers the question fully"
    if domain in comp_domains:
        return "competitor", "Competitor site: answer the same question better on your own pages"
    for hosts, kind, action in DOMAIN_KINDS:
        if any(domain == h or domain.endswith("." + h) for h in hosts):
            return kind, action
    if domain.startswith("docs.") or domain.startswith("developer."):
        return "docs", "Get accurate coverage in the cited docs or integration listing"
    return "site", "Pitch a partnership, inclusion in the comparison, or press coverage"


def outreach_rows(rows, config, top=None):
    brand_domains = set(config["brand"].get("domains") or [])
    comp_domains = set()
    agg = {}
    for r in rows:
        gap = (not r["brand_named"]) and bool(r.get("competitors_named"))
        for d in r.get("cited_domains", []):
            a = agg.setdefault(d, {"domain": d, "citations": 0, "gap_citations": 0, "engines": set(),
                                   "questions": set(), "gap_questions": set(), "urls": []})
            a["citations"] += 1
            a["engines"].add(r["engine"])
            a["questions"].add(r["question_id"])
            if gap:
                a["gap_citations"] += 1
                a["gap_questions"].add(r["question_id"])
            for u in r.get("cited_urls", []):
                if norm_domain(u) == d and u not in a["urls"]:
                    a["urls"].append(u)
    out = []
    for a in agg.values():
        kind, action = domain_kind(a["domain"], brand_domains, comp_domains)
        out.append({
            "domain": a["domain"], "kind": kind, "action": action,
            "citations": a["citations"], "gap_citations": a["gap_citations"],
            "engines": sorted(a["engines"]), "questions": sorted(a["questions"]),
            "gap_questions": sorted(a["gap_questions"]), "example_urls": a["urls"][:3],
        })
    out.sort(key=lambda x: (-x["gap_citations"], -x["citations"], x["domain"]))
    for i, x in enumerate(out, 1):
        x["priority"] = i
    return out[:top] if top else out


def render_outreach(items, label):
    lines = [f"## Cited-domain to-do list ({label})", ""]
    if not items:
        lines.append("No cited URLs were logged for these runs.")
        return "\n".join(lines)
    lines.append("Ranked by gap citations (cited when a competitor was named and the brand was not), then total citations.")
    lines.append("")
    lines.append("| # | Domain | Kind | Gap citations | Citations | Engines | Gap questions | Suggested action |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for x in items:
        gq = ", ".join(x["gap_questions"][:6]) + (" ..." if len(x["gap_questions"]) > 6 else "")
        lines.append(f"| {x['priority']} | {x['domain']} | {x['kind']} | {x['gap_citations']} | {x['citations']} | "
                     f"{', '.join(x['engines'])} | {gq or '-'} | {x['action']} |")
    return "\n".join(lines)


def month_trends(rows, config):
    brand = config["brand"]["name"]
    months = sorted({r["month"] for r in rows})
    out = []
    prev = None
    for m in months:
        rs = [r for r in rows if r["month"] == m]
        weeks = sorted({r["week"] for r in rs})
        named = sum(1 for r in rs if r["brand_named"])
        wins = sum(1 for r in rs if r.get("winner") == brand)
        cited_own = None
        own = set(config["brand"].get("domains") or [])
        if own:
            cited_own = sum(1 for r in rs if own & set(r.get("cited_domains", [])))
        entry = {
            "month": m, "runs": len(rs), "weeks": len(weeks),
            "questions": len({r["question_id"] for r in rs}),
            "engines": sorted({r["engine"] for r in rs}),
            "brand_named_rate": pct(named, len(rs)),
            "brand_win_rate": pct(wins, len(rs)),
            "own_domain_cited_rate": pct(cited_own, len(rs)) if own else None,
            "noisy": len(weeks) < 2,
            "per_engine_named_rate": {e: pct(sum(1 for r in rs if r["engine"] == e and r["brand_named"]),
                                             sum(1 for r in rs if r["engine"] == e))
                                      for e in ENGINES if any(r["engine"] == e for r in rs)},
        }
        if prev is None:
            entry["delta_named"] = None
            entry["delta_win"] = None
            entry["compare_note"] = "baseline"
        else:
            entry["delta_named"] = round(entry["brand_named_rate"] - prev["brand_named_rate"], 1)
            entry["delta_win"] = round(entry["brand_win_rate"] - prev["brand_win_rate"], 1)
            notes = []
            if entry["noisy"] or prev["noisy"]:
                notes.append("noisy: a compared month has runs from only one week")
            if set(entry["engines"]) != set(prev["engines"]):
                notes.append("engine mix changed")
            entry["compare_note"] = "; ".join(notes) if notes else "ok"
        out.append(entry)
        prev = entry
    return out


def render_trends(trends, config):
    own = bool(config["brand"].get("domains"))
    lines = ["## Monthly trends", ""]
    if not trends:
        lines.append("No runs logged yet.")
        return "\n".join(lines)
    head = "| Month | Runs | Weeks | Questions | Brand named % | MoM | Brand win % | MoM |"
    sep = "|---|---|---|---|---|---|---|---|"
    if own:
        head += " Own domain cited % |"
        sep += "---|"
    head += " Note |"
    sep += "---|"
    lines += [head, sep]
    for t in trends:
        row = (f"| {t['month']} | {t['runs']} | {t['weeks']} | {t['questions']} | {fmt_pct(t['brand_named_rate'])} | "
               f"{fmt_delta(t['delta_named'])} | {fmt_pct(t['brand_win_rate'])} | {fmt_delta(t['delta_win'])} |")
        if own:
            row += f" {fmt_pct(t['own_domain_cited_rate'])} |"
        note = t["compare_note"]
        if t["noisy"] and "noisy" not in note:
            note = "noisy: single-week snapshot" + ("" if note == "baseline" else f"; {note}")
            if t["compare_note"] == "baseline":
                note = "baseline; noisy: single-week snapshot"
        row += f" {note} |"
        lines.append(row)
    lines.append("")
    lines.append("Answers wobble from week to week. Judge the monthly direction, not one run or one week.")
    return "\n".join(lines)


def render_log(rows, limit=None):
    lines = ["question | engine | date | named | rank | winner | competitors named | cited domains",
             "---|---|---|---|---|---|---|---"]
    for r in rows[:limit] if limit else rows:
        lines.append(" | ".join([
            r["question_id"], r["engine"], r["date"], "yes" if r["brand_named"] else "no",
            str(r["brand_rank"]) if r.get("brand_rank") else "-", r.get("winner") or "-",
            ", ".join(r.get("competitors_named") or []) or "-",
            ", ".join(r.get("cited_domains") or []) or "-"]))
    return "\n".join(lines)


def need_rows(ws, month=None):
    rows = select(load_log(ws), month)
    return rows


def cmd_log(args):
    rows = sorted(need_rows(args.dir, args.month), key=lambda r: (r["date"], r["question_id"], r["engine"]))
    if not rows:
        print("no runs logged" + (f" for {args.month}" if args.month else ""))
        return 0
    print(render_log(rows, args.limit))
    if args.limit and len(rows) > args.limit:
        print(f"... {len(rows) - args.limit} more run(s)")
    return 0


def cmd_sov(args):
    config = load_config(args.dir)
    rows = need_rows(args.dir, args.month)
    stats = sov_stats(rows, config)
    if args.json:
        print(json.dumps(stats, indent=2))
    else:
        print(render_sov(stats, config, args.month or "all logged runs"))
    return 0


def cmd_outreach(args):
    config = load_config(args.dir)
    rows = need_rows(args.dir, args.month)
    items = outreach_rows(rows, config, args.top)
    if args.json:
        print(json.dumps(items, indent=2))
    else:
        print(render_outreach(items, args.month or "all logged runs"))
    return 0


def cmd_trends(args):
    config = load_config(args.dir)
    trends = month_trends(load_log(args.dir), config)
    if args.json:
        print(json.dumps(trends, indent=2))
    else:
        print(render_trends(trends, config))
    return 0


def cmd_report(args):
    ws = Path(args.dir)
    config = load_config(ws)
    all_rows = load_log(ws)
    rows = select(all_rows, args.month)
    label = args.month or "all logged runs"
    parts = [f"# AI visibility report: {config['brand']['name']}", "",
             f"Runs scored: {len(rows)} ({label}). Only logged runs are counted; nothing is estimated.", ""]
    parts += [render_sov(sov_stats(rows, config), config, label), ""]
    parts += [render_outreach(outreach_rows(rows, config, args.top), label), ""]
    parts += [render_trends(month_trends(all_rows, config), config), ""]
    text = "\n".join(parts)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(text, encoding="utf-8")
        print(f"wrote {args.output}")
    else:
        print(text)
    return 0


def build_parser():
    p = argparse.ArgumentParser(description="Track brand visibility in logged AI assistant answers.")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("init", help="create a tracker workspace")
    s.add_argument("dir")
    s.add_argument("--brand", required=True)
    s.add_argument("--alias", action="append", default=[])
    s.add_argument("--competitors", default="", help='comma list; "Name:alias|alias" adds aliases')
    s.add_argument("--questions", help="questions file: .txt (one per line), .json or .csv")
    s.add_argument("--brand-domain", action="append", default=[])
    s.add_argument("--force", action="store_true")
    s.set_defaults(func=cmd_init)

    s = sub.add_parser("template", help="write an empty CSV run sheet for the question bank")
    s.add_argument("dir")
    s.add_argument("-o", "--output")
    s.add_argument("--engines", default=",".join(ENGINES))
    s.set_defaults(func=cmd_template)

    s = sub.add_parser("ingest", help="validate and add logged runs")
    s.add_argument("dir")
    s.add_argument("files", nargs="+")
    s.add_argument("--skip-invalid", action="store_true", help="ingest valid rows and list the rejected ones")
    s.set_defaults(func=cmd_ingest)

    s = sub.add_parser("log", help="compact tracker log")
    s.add_argument("dir")
    s.add_argument("--month")
    s.add_argument("--limit", type=int)
    s.set_defaults(func=cmd_log)

    s = sub.add_parser("sov", help="share of voice and win matrix")
    s.add_argument("dir")
    s.add_argument("--month")
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=cmd_sov)

    s = sub.add_parser("outreach", help="cited-domain to-do list")
    s.add_argument("dir")
    s.add_argument("--month")
    s.add_argument("--top", type=int)
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=cmd_outreach)

    s = sub.add_parser("trends", help="monthly rollups")
    s.add_argument("dir")
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=cmd_trends)

    s = sub.add_parser("report", help="full markdown report")
    s.add_argument("dir")
    s.add_argument("--month")
    s.add_argument("--top", type=int, default=15)
    s.add_argument("-o", "--output")
    s.set_defaults(func=cmd_report)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except TrackerError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
