#!/usr/bin/env python3
"""Rank the pages AI answers cite, filter to the ones that could add you, draft an outreach sheet, compare reruns.

Commands:
  overlap CITATIONS.json [-o aeo/overlap.md]      pages ranked by how many questions cite them, with a verdict each
  outreach CITATIONS.json [-o aeo/outreach.md]    the pages worth contacting: owner, section, draft pitch
  compare BEFORE.json AFTER.json [-o aeo/compare.md]
                                                  what changed on the questions and engines both files sampled

Reads and writes local files only. It never fetches a page and never contacts anyone.
"""
import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit

OWNERS = ["competitor", "publisher", "community", "directory", "own-site"]
STATUS = ["recommended", "cited", "mentioned", "absent"]
ACCEPTS = ["yes", "no", "unknown"]
MIN_RUNS = 3
TRACKING = re.compile(r"^(utm_.*|gclid|fbclid|msclkid)$", re.I)


def _url(v):
    if not isinstance(v, str) or not re.match(r"^https?://[^\s/]\S*$", v):
        return False
    try:
        return bool(urlsplit(v).hostname)
    except ValueError:
        return False


def norm(url):
    """One key per page: no scheme, www, fragment, trailing slash or tracking parameters."""
    p = urlsplit(url)
    host = p.netloc.lower()
    host = host[4:] if host.startswith("www.") else host
    query = urlencode([(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True) if not TRACKING.match(k)])
    return host + p.path.rstrip("/") + (f"?{query}" if query else "")


def _text(v):
    return isinstance(v, str) and bool(v.strip())


def check(data):
    """Return (errors, warnings) for a parsed citation log."""
    errors, warnings = [], []
    if not isinstance(data, dict) or not isinstance(data.get("runs"), list) or not data["runs"]:
        return ["citation log must be an object with a non-empty 'runs' list"], warnings
    if not isinstance(data.get("pages", []), list):
        return ["pages must be a list"], warnings
    seen, sizes = set(), {}
    for i, r in enumerate(data["runs"]):
        tag = f"runs[{i}]"
        if not isinstance(r, dict):
            errors.append(f"{tag}: not an object")
            continue
        if not _text(r.get("id")) or not _text(r.get("engine")):
            errors.append(f"{tag}: needs a question id and an engine")
            continue
        if type(r.get("run")) is not int or r["run"] < 1:
            errors.append(f"{tag}: run must be a positive integer")
            continue
        key = (r["id"], r["engine"], r["run"])
        if key in seen:
            errors.append(f"{tag}: duplicate run {key}")
        seen.add(key)
        sizes[key[:2]] = sizes.get(key[:2], 0) + 1
        if r.get("own_status") not in STATUS:
            errors.append(f"{tag}: own_status must be one of {STATUS}")
        if not isinstance(r.get("cited"), list) or not all(_url(u) for u in r["cited"]):
            errors.append(f"{tag}: cited must be a list of URLs (empty if the answer cited nothing)")
    for (qid, engine), n in sizes.items():
        if n < MIN_RUNS:
            warnings.append(f"{qid} on {engine}: {n} run(s); use {MIN_RUNS} or more before ranking pages")
    page_keys = set()
    for i, p in enumerate(data.get("pages", [])):
        tag = f"pages[{i}]"
        if not isinstance(p, dict) or not _url(p.get("url")):
            errors.append(f"{tag}: needs a url")
            continue
        if norm(p["url"]) in page_keys:
            errors.append(f"{tag}: duplicate page {p['url']}")
        page_keys.add(norm(p["url"]))
        if p.get("owner") not in OWNERS:
            errors.append(f"{tag}: owner must be one of {OWNERS}")
        if type(p.get("opened")) is not bool:
            errors.append(f"{tag}: opened must be true or false")
        elif p["opened"]:
            if type(p.get("names_us")) is not bool:
                errors.append(f"{tag}: opened page needs names_us true or false")
            names = p.get("names_competitors")
            if not isinstance(names, list) or not all(_text(n) for n in names):
                errors.append(f"{tag}: opened page needs a names_competitors list (may be empty)")
            if p.get("accepts_additions") not in ACCEPTS:
                errors.append(f"{tag}: accepts_additions must be one of {ACCEPTS}")
        elif not _text(p.get("reason")):
            errors.append(f"{tag}: unopened page needs a reason")
        if type(p.get("paid", False)) is not bool:
            errors.append(f"{tag}: paid must be true or false")
        for key in ("section", "pitch"):
            if key in p and not _text(p[key]):
                errors.append(f"{tag}: {key} must be text; leave it out if you have none")
        contact = p.get("contact")
        if contact is not None and not (isinstance(contact, dict) and _text(contact.get("name"))
                                        and _url(contact.get("found_at"))):
            errors.append(f"{tag}: contact needs a name and the found_at URL that shows it; leave it out if not found")
    return errors, warnings


def verdict(page):
    """Return (keep, reason). Every rejected page gets a reason."""
    if page is None:
        return False, "not reviewed: open the page and add it to pages"
    if not page["opened"]:
        return False, f"could not open: {page['reason']}"
    if page["owner"] == "own-site":
        return False, "our own page"
    if page["owner"] == "competitor":
        return False, "owned by a competitor"
    if page["owner"] == "community":
        return False, "community thread: join in under your own name if you can help, do not pitch it"
    parts = urlsplit(page["url"])
    if parts.path in ("", "/") and not parts.query:
        return False, "homepage, not an article or listing"
    if page["names_us"]:
        return False, "already names us: check the facts instead"
    if not page["names_competitors"]:
        return False, "names no competitor, so it is not a comparison we are missing from"
    if page["accepts_additions"] == "no":
        return False, "closed to additions"
    why = f"names {', '.join(page['names_competitors'])} and not us"
    if page["accepts_additions"] == "unknown":
        why += "; not known whether it takes additions"
    if page.get("paid"):
        why += "; PAID placement, must be disclosed as sponsored"
    return True, why


def overlap(data):
    """Pages ranked by steady questions, then questions, then runs.

    Steady: on at least one engine, cited in half or more of that question's runs, with MIN_RUNS or more runs.
    """
    pages = {norm(p["url"]): p for p in data.get("pages", [])}
    sizes, hits, urls = {}, {}, {}
    for r in data["runs"]:
        group = (r["id"], r["engine"])
        sizes[group] = sizes.get(group, 0) + 1
        for u in {norm(c): c for c in r["cited"]}.items():
            urls.setdefault(*u)
            groups = hits.setdefault(u[0], {})
            groups[group] = groups.get(group, 0) + 1
    rows = []
    for key, groups in hits.items():
        page = pages.get(key)
        keep, reason = verdict(page)
        rows.append({
            "url": page["url"] if page else urls[key], "page": page, "keep": keep, "reason": reason,
            "questions": sorted({g[0] for g in groups}),
            "steady": sorted({g[0] for g, n in groups.items() if sizes[g] >= MIN_RUNS and n * 2 >= sizes[g]}),
            "runs": sum(groups.values()),
        })
    rows.sort(key=lambda r: (-len(r["steady"]), -len(r["questions"]), -r["runs"], r["url"]))
    return rows


def _header(title, data):
    qs = {r["id"] for r in data["runs"]}
    engines = sorted({r["engine"] for r in data["runs"]})
    return [f"# {title}: {data.get('site', '')}", "",
            f"Run date: {data.get('run_date', 'unknown')}. {len(qs)} questions, {len(data['runs'])} runs. "
            f"Engines: {', '.join(engines)}.", ""]


def _score(row, data):
    total = len({r["id"] for r in data["runs"]})
    return (f"cited for {len(row['questions'])} of {total} questions ({', '.join(row['questions'])}), "
            f"steady in {len(row['steady'])}, {row['runs']} of {len(data['runs'])} runs")


def render_overlap(data):
    rows = overlap(data)
    out = _header("Citation overlap", data)
    for title, keep in (("Could add us", True), ("Rejected", False)):
        out += [f"## {title}", ""]
        part = [r for r in rows if r["keep"] is keep]
        for n, r in enumerate(part, 1):
            out += [f"{n}. {r['url']}", f"   - Overlap: {_score(r, data)}", f"   - Why: {r['reason']}"]
        out += ([] if part else ["None."]) + [""]
    return "\n".join(out)


def render_outreach(data):
    rows = [r for r in overlap(data) if r["keep"]]
    out = _header("Outreach sheet", data)
    out += ["Drafts only. Nothing here has been sent; a person reviews and sends each one.", ""]
    for n, r in enumerate(rows, 1):
        p = r["page"]
        c = p.get("contact")
        gaps = [k for k in ("contact", "section", "pitch") if not p.get(k)]
        out += [f"## {n}. {r['url']}", "",
                f"- Overlap: {_score(r, data)}",
                f"- Why: {r['reason']}",
                "- Contact: " + (f"{c['name']} (found at {c['found_at']})" if c else "not found"),
                f"- Section: {p.get('section') or 'not recorded'}",
                "- State: " + (f"incomplete, missing {', '.join(gaps)}" if gaps else "ready for review"), ""]
        if p.get("pitch"):
            out += ["Draft pitch:", ""] + [f"> {line}".rstrip() for line in p["pitch"].splitlines()] + [""]
    if not rows:
        out += ["No page passed the filter. See the overlap report for the reason on each.", ""]
    return "\n".join(out)


def compare(before, after):
    """Citation and recommendation counts per question and engine, only where both files sampled it."""
    def group(data):
        g = {}
        for r in data["runs"]:
            g.setdefault((r["id"], r["engine"]), []).append(r)
        return g

    a, b = group(before), group(after)
    urls = {norm(u): u for d in (before, after) for r in d["runs"] for u in r["cited"]}
    rows = []
    for key in sorted(a.keys() & b.keys()):
        counts = []
        for runs in (a[key], b[key]):
            c = {}
            for r in runs:
                for u in {norm(x) for x in r["cited"]}:
                    c[u] = c.get(u, 0) + 1
            counts.append(c)
        na, nb = len(a[key]), len(b[key])
        changes = []
        for u in sorted(counts[0].keys() | counts[1].keys()):
            x, y = counts[0].get(u, 0), counts[1].get(u, 0)
            if x * nb != y * na:
                changes.append({"url": urls[u], "before": x, "after": y, "consistent": _consistent(x, na, y, nb)})
        ra, rb = (sum(r["own_status"] == "recommended" for r in runs) for runs in (a[key], b[key]))
        rows.append({"id": key[0], "engine": key[1], "n_before": na, "n_after": nb,
                     "rec_before": ra, "rec_after": rb, "rec_consistent": _consistent(ra, na, rb, nb),
                     "changes": changes})
    old = {norm(p["url"]): p for p in before.get("pages", []) if p.get("opened")}
    placed = [p["url"] for p in after.get("pages", [])
              if p.get("opened") and p["names_us"] and p["owner"] != "own-site"
              and norm(p["url"]) in old and not old[norm(p["url"])]["names_us"]]
    return {"rows": rows, "placed": placed, "unmatched": sorted(a.keys() ^ b.keys())}


def _consistent(x, nx, y, ny):
    """True only for a full flip: never to always or always to never, with MIN_RUNS or more runs each side."""
    return min(nx, ny) >= MIN_RUNS and ((x == 0 and y == ny) or (x == nx and y == 0))


def render_compare(before, after):
    res = compare(before, after)

    def label(ok):
        return "every run flipped" if ok else "could be normal run-to-run variation"

    out = [f"# Citation comparison: {after.get('site', '')}", "",
           f"Before: {before.get('run_date', 'unknown')}. After: {after.get('run_date', 'unknown')}.", "",
           "A change here does not show what caused it. Answers move between runs with no edit to any page.", "",
           "## Pages that now name us", ""]
    out += [f"- {u}" for u in res["placed"]] or ["- none recorded"]
    out += ["", "## By question", ""]
    for r in res["rows"]:
        line = (f"- Recommended: {r['rec_before']} of {r['n_before']} runs before, "
                f"{r['rec_after']} of {r['n_after']} after")
        if r["rec_before"] * r["n_after"] != r["rec_after"] * r["n_before"]:
            line += f" ({label(r['rec_consistent'])})"
        out += [f"### {r['id']} on {r['engine']}", "", line]
        out += [f"- {c['url']}: cited in {c['before']} of {r['n_before']} before, "
                f"{c['after']} of {r['n_after']} after ({label(c['consistent'])})" for c in r["changes"]]
        out += ([] if r["changes"] else ["- Citations: no change"]) + [""]
    if not res["rows"]:
        out += ["Nothing to compare: no question was sampled on the same engine in both files.", ""]
    if res["unmatched"]:
        out += ["## Not compared (sampled in one file only)", ""]
        out += [f"- {qid} on {engine}" for qid, engine in res["unmatched"]] + [""]
    return "\n".join(out)


def _load(path):
    """Return the parsed log, or None after printing why it cannot be used."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"FAIL cannot read {path}: {e}", file=sys.stderr)
        return None
    errors, warnings = check(data)
    for e in errors:
        print(f"ERROR {path}: {e}", file=sys.stderr)
    for w in warnings:
        print(f"WARN  {path}: {w}", file=sys.stderr)
    return None if errors else data


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("overlap", "outreach"):
        s = sub.add_parser(name)
        s.add_argument("files", nargs=1, metavar="CITATIONS")
        s.add_argument("-o", "--out")
    s = sub.add_parser("compare")
    s.add_argument("files", nargs=2, metavar=("BEFORE", "AFTER"))
    s.add_argument("-o", "--out")
    a = ap.parse_args(argv)
    logs = [_load(f) for f in a.files]
    if None in logs:
        return 1
    text = {"overlap": render_overlap, "outreach": render_outreach, "compare": render_compare}[a.cmd](*logs)
    text = text.rstrip() + "\n"
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text, encoding="utf-8")
        print(f"wrote {a.out}")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
