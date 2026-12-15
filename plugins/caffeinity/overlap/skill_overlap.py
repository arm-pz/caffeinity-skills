#!/usr/bin/env python3
"""Does this skill already exist? A keyword check with no model and no tokens.

    python3 skill_overlap.py check "a skill that drafts release notes from merged PRs"
    python3 skill_overlap.py check --json "..."            # machine-readable
    python3 skill_overlap.py build                           # refresh the index from GitHub
    python3 skill_overlap.py build --from-dir ~/clones       # ... or from local clones
    python3 skill_overlap.py embed --check                   # exit 1 if build-a-skill.js is stale

`check` scores the request against the name and description of every skill in skill-index.json
(this plugin's skills plus Anthropic's and Google's official ones) with TF-IDF cosine similarity,
and lists the close ones with what the user can do: use it as is, fork it and tweak it, or build
anyway. It never blocks; it only warns. Standard library only, so it runs anywhere Python 3.8+
does, in well under a second.

`build` rewrites skill-index.json and the generated index at the bottom of
workflows/build-a-skill.js, which runs the same match in JavaScript before workflow one drafts
anything. Keep tokenize(), score() and THRESHOLD in step with the copy in that file: the tests
compare the two.
"""
import argparse
import io
import json
import math
import re
import shutil
import subprocess
import sys
import tarfile
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLUGIN = HERE.parent
INDEX = HERE / "skill-index.json"
WORKFLOW = PLUGIN / "workflows" / "build-a-skill.js"
MANIFEST_URL = "https://raw.githubusercontent.com/arm-pz/skills-site/main/site/skills.json"

THRESHOLD = 0.22    # cosine score from which a skill counts as "already exists"
MIN_SHARED = 2      # and at least this many distinct shared terms, so one rare word is not a match
TOP = 3
TEXT_CHARS = 300    # description characters kept per skill in the index

# Official skill repos, read at their default branch. Each is checked for its own license.
OFFICIAL = [
    {"source": "anthropic", "publisher": "Anthropic", "repo": "anthropics/skills", "dir": "anthropic-skills"},
    {"source": "google", "publisher": "Google", "repo": "google/skills", "dir": "google-skills"},
    {"source": "google", "publisher": "Google", "repo": "google-gemini/gemini-skills", "dir": "gemini-skills"},
]

STOP = set("""
a about above after again all also an and any are as at be because been before being below between
both but by can could did do does doing down during each either etc few for from further get gets
had has have having here how i if in into is it its just like make makes may me more most much must
my need needs no nor not now of off on once one only or other our out over own per same say says
should so some such than that the their them then there these they this those through to too under
until up upon use used uses using very via want wants was way we were what when where whether which
while who whom why will with within without would you your yours
skill skills agent agents claude user users ask asks asked request requests help helps task tasks
dont doesnt cant wont isnt instead etc eg ie
""".split())

_TOKEN = re.compile(r"[a-z0-9]+")


def stem(t):
    if len(t) > 4 and t.endswith("ies"):
        return t[:-3] + "y"
    if len(t) > 5 and t.endswith("ing"):
        return t[:-3]
    if len(t) > 4 and t.endswith("ed"):
        return t[:-2]
    if len(t) > 3 and t.endswith("s") and not t.endswith("ss"):
        return t[:-1]
    return t


def tokenize(text):
    text = text.lower().replace("'", "").replace("’", "")
    out = []
    for t in _TOKEN.findall(text):
        if len(t) < 2 or t.isdigit() or t in STOP:
            continue
        t = stem(t)
        if t not in STOP:
            out.append(t)
    return out


def doc_text(entry):
    # The name counts twice: it is the shortest statement of what the skill does.
    name = entry["name"].replace("-", " ")
    return f"{name} {name} {entry['text']}"


def counts(tokens):
    c = {}
    for t in tokens:
        c[t] = c.get(t, 0) + 1
    return c


def vector(c, idf):
    v = {t: (1 + math.log(n)) * idf[t] for t, n in c.items() if t in idf}
    norm = math.sqrt(sum(w * w for w in v.values()))
    return {t: w / norm for t, w in v.items()} if norm else {}


def score(request, entries, threshold=THRESHOLD, top=TOP):
    """Return [(score, entry, shared_terms)] for the closest skills at or above threshold."""
    docs = [counts(tokenize(doc_text(e))) for e in entries]
    n = len(docs)
    df = {}
    for d in docs:
        for t in d:
            df[t] = df.get(t, 0) + 1
    idf = {t: math.log((n + 1) / (k + 1)) + 1 for t, k in df.items()}
    q = vector(counts(tokenize(request)), idf)
    if not q:
        return []
    hits = []
    for e, d in zip(entries, docs):
        v = vector(d, idf)
        shared = sorted(t for t in q if t in v)
        s = sum(q[t] * v[t] for t in shared)
        if s >= threshold and len(shared) >= MIN_SHARED:
            hits.append((round(s, 4), e, shared))
    hits.sort(key=lambda h: (-h[0], h[1]["name"]))
    return hits[:top]


def advice(e):
    """What the user can do with an existing skill, given who publishes it and its license."""
    who = e.get("publisher", "skillsmith")
    if e.get("source") == "skillsmith":
        head = "skillsmith already has this one."
    else:
        head = f"{who} already ships this one; using it is usually the better choice."
    if e["fork"] == "ok":
        fork = f"Fork it and tweak it: {e['license']} allows changes; keep its license file and notices."
    elif e["fork"] == "no":
        fork = f"Use it, don't fork it: its license ({e['license']}) does not allow changed copies."
    else:
        fork = "Use it as is: no license is stated for this skill, so ask its publisher before forking it."
    return {
        "headline": head,
        "use": f"Use it as is: {e['install']}",
        "fork": fork,
        "build": "Build anyway: go on with workflow one if yours does something this one does not.",
    }


def check(request, entries=None, threshold=THRESHOLD):
    entries = entries if entries is not None else load_index()
    out = []
    for s, e, shared in score(request, entries, threshold):
        out.append({"name": e["name"], "publisher": e.get("publisher"), "source": e["source"],
                    "score": s, "shared": shared, "url": e["url"], "install": e["install"],
                    "license": e["license"], "fork": e["fork"], "advice": advice(e)})
    return out


def load_index(path=INDEX):
    return json.loads(Path(path).read_text(encoding="utf-8"))["skills"]


# ---------------------------------------------------------------- building the index

def frontmatter(md):
    """A small YAML-frontmatter reader: plain, quoted and block-scalar (>, |) values."""
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", md, re.S)
    if not m:
        return {}
    lines = m.group(1).splitlines()
    out, i = {}, 0
    while i < len(lines):
        km = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", lines[i])
        i += 1
        if not km:
            continue
        key, val = km.group(1), km.group(2).strip()
        if val[:1] in (">", "|"):
            block = []
            while i < len(lines) and (not lines[i].strip() or lines[i][:1] in (" ", "\t")):
                block.append(lines[i].strip())
                i += 1
            val = (" " if val[0] == ">" else "\n").join(b for b in block if b)
        elif not val:
            block = []
            while i < len(lines) and lines[i][:1] in (" ", "\t") and not lines[i].strip().startswith("- "):
                block.append(lines[i].strip())
                i += 1
            val = " ".join(block)
        elif val[:1] in ('"', "'") and val[-1:] == val[:1] and len(val) > 1:
            val = val[1:-1]
        out[key] = val
    return out


def clip(description):
    """Keep what the skill does; drop the "Don't use for ..." sentences, which name other jobs."""
    parts = re.split(r"(?<=[.!?])\s+", " ".join(description.split()))
    keep = [p for p in parts if not re.match(r"(?i)(don'?t|do not|not for|never) ", p)]
    text = " ".join(keep) or " ".join(parts)
    return text[:TEXT_CHARS].rsplit(" ", 1)[0] if len(text) > TEXT_CHARS else text


OPEN = [("Apache License", "Apache-2.0"), ("MIT License", "MIT"), ("Permission is hereby granted", "MIT"),
        ("BSD", "BSD"), ("Mozilla Public License", "MPL-2.0")]


def license_of(files, skill_dir, root_license, declared):
    """(license name, fork: ok | no | ask) from the skill's own license file, else the repo's."""
    for name in ("LICENSE.txt", "LICENSE", "LICENSE.md"):
        text = files.get(f"{skill_dir}/{name}")
        if text is not None:
            break
    else:
        text = root_license
    if text is not None:
        head = text[:400]
        for marker, lic in OPEN:
            if marker in head:
                return lic, "ok"
        return "proprietary or source-available (see its LICENSE)", "no"
    if declared and re.match(r"(?i)(apache|mit|bsd|mpl)", declared):
        return declared, "ok"
    return "not stated", "ask"


def read_repo(files, repo, publisher, source, branch="main"):
    root_license = next((files[k] for k in ("LICENSE", "LICENSE.txt", "LICENSE.md") if k in files), None)
    out = []
    # Plugin folders repeat skills that also sit under skills/; list the skills/ copy first.
    paths = [p for p in files if p.endswith("/SKILL.md") or p == "SKILL.md"]
    for path in sorted(paths, key=lambda p: (p.startswith("plugins/"), p)):
        if path.startswith(("template/", "spec/")) or "/template/" in path:
            continue
        fm = frontmatter(files[path])
        if not fm.get("name") or not fm.get("description"):
            continue
        skill_dir = path.rsplit("/", 1)[0] if "/" in path else ""
        lic, fork = license_of(files, skill_dir, root_license, fm.get("license"))
        out.append({"name": fm["name"], "source": source, "publisher": publisher,
                    "url": f"https://github.com/{repo}/tree/{branch}/{skill_dir}".rstrip("/"),
                    "install": f"npx skills add {repo} --skill {fm['name']}",
                    "license": lic, "fork": fork, "text": clip(fm["description"])})
    return out


def files_from_dir(base):
    base = Path(base)
    keep = re.compile(r"(^|/)(SKILL\.md|LICENSE(\.txt|\.md)?)$")
    return {p.relative_to(base).as_posix(): p.read_text(encoding="utf-8", errors="replace")
            for p in base.rglob("*") if p.is_file() and ".git" not in p.parts
            and keep.search(p.relative_to(base).as_posix())}


def files_from_github(repo):
    # The same route as scripts/build_plugin.py (gh with GH_TOKEN), else a plain public download.
    if shutil.which("gh"):
        blob = subprocess.run(["gh", "api", f"repos/{repo}/tarball"], capture_output=True, check=True).stdout
    else:
        with urllib.request.urlopen(f"https://codeload.github.com/{repo}/tar.gz/HEAD", timeout=120) as r:
            blob = r.read()
    out = {}
    keep = re.compile(r"(^|/)(SKILL\.md|LICENSE(\.txt|\.md)?)$")
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as tar:
        for m in tar.getmembers():
            rel = m.name.split("/", 1)[1] if "/" in m.name else ""
            if m.isfile() and keep.search(rel):
                out[rel] = tar.extractfile(m).read().decode("utf-8", errors="replace")
    return out


def skillsmith_entries(manifest):
    """This plugin's bundled skills, with the install command and page the site publishes."""
    site = {s["name"]: s for s in (manifest or {}).get("skills", [])}
    lic = json.loads((PLUGIN / "plugin.json").read_text(encoding="utf-8")).get("license", "MIT")
    out = []
    for md in sorted((PLUGIN / "skills").glob("*/SKILL.md")):
        fm = frontmatter(md.read_text(encoding="utf-8"))
        if not fm.get("name") or not fm.get("description"):
            continue
        s = site.get(fm["name"], {})
        repo = s.get("repo") or "arm-pz/caffeinity-skills"
        out.append({"name": fm["name"], "source": "skillsmith", "publisher": "skillsmith",
                    "url": f"https://skillsmith.tech/{fm['name']}/" if s else f"https://github.com/{repo}",
                    "install": s.get("install") or f"npx skills add arm-pz/caffeinity-skills --skill {fm['name']}",
                    "license": lic, "fork": "ok", "text": clip(fm["description"])})
    return out


def build(from_dir=None, manifest=None):
    if manifest is None:
        try:
            with urllib.request.urlopen(MANIFEST_URL, timeout=60) as r:
                manifest = json.loads(r.read())
        except OSError as e:
            print(f"note: no site manifest ({e}); using plain install commands", file=sys.stderr)
            manifest = {}
    entries = skillsmith_entries(manifest)
    for o in OFFICIAL:
        files = files_from_dir(Path(from_dir) / o["dir"]) if from_dir else files_from_github(o["repo"])
        got = read_repo(files, o["repo"], o["publisher"], o["source"])
        print(f"{o['repo']}: {len(got)} skills")
        entries += got
    seen, unique = set(), []
    for e in entries:
        key = (e["source"], e["name"])
        if key not in seen:
            seen.add(key)
            unique.append(e)
    INDEX.write_text(json.dumps({
        "generator": "plugins/caffeinity/overlap/skill_overlap.py build. Do not edit by hand.",
        "sources": ["arm-pz/caffeinity-skills"] + [o["repo"] for o in OFFICIAL],
        "skills": unique}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"index: {len(unique)} skills -> {INDEX.relative_to(PLUGIN.parent.parent)}")
    embed()


# ---------------------------------------------------------------- the copy inside workflow one

BEGIN = "// ---- generated by overlap/skill_overlap.py: the skill index. Do not edit by hand. ----"
END = "// ---- end of generated skill index ----"
EMBED_KEYS = ("name", "source", "publisher", "url", "install", "license", "fork", "text")


def embedded_block(entries):
    rows = ",\n".join("    " + json.dumps({k: e[k] for k in EMBED_KEYS}, ensure_ascii=True) for e in entries)
    return f"{BEGIN}\nfunction skillIndex() {{\n  return [\n{rows},\n  ]\n}}\n{END}"


def embed(check_only=False):
    src = WORKFLOW.read_text(encoding="utf-8")
    i, j = src.find(BEGIN), src.find(END)
    if i < 0 or j < 0:
        raise SystemExit(f"{WORKFLOW.name}: generated index markers not found")
    new = src[:i] + embedded_block(load_index()) + src[j + len(END):]
    if check_only:
        if new != src:
            print(f"{WORKFLOW.name}: embedded index is stale; run skill_overlap.py embed")
            return 1
        print(f"ok   {WORKFLOW.name}: embedded index matches skill-index.json")
        return 0
    if new != src:
        WORKFLOW.write_text(new, encoding="utf-8")
        print(f"embedded the index in {WORKFLOW.name}")
    return 0


# ---------------------------------------------------------------- command line

def render(request, hits):
    if not hits:
        return "No close match in the catalog. Go ahead and build it."
    lines = [f"Close matches for: {request}", ""]
    for h in hits:
        a = h["advice"]
        lines += [f"- {h['name']} ({h['publisher']}, score {h['score']:.2f}): {h['url']}",
                  f"  {a['headline']}",
                  f"  1. {a['use']}", f"  2. {a['fork']}", f"  3. {a['build']}"]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="list existing skills close to a request")
    c.add_argument("request", nargs="+")
    c.add_argument("--json", action="store_true")
    c.add_argument("--threshold", type=float, default=THRESHOLD)
    c.add_argument("--index", default=str(INDEX))
    b = sub.add_parser("build", help="rebuild skill-index.json and the copy in build-a-skill.js")
    b.add_argument("--from-dir", help="folder holding anthropic-skills/, google-skills/, gemini-skills/ clones")
    b.add_argument("--manifest", help="local skills-site site/skills.json instead of the published one")
    e = sub.add_parser("embed", help="copy skill-index.json into build-a-skill.js")
    e.add_argument("--check", action="store_true", help="exit 1 if the copy is stale")
    a = ap.parse_args(argv)
    if a.cmd == "check":
        request = " ".join(a.request)
        hits = check(request, load_index(a.index), a.threshold)
        print(json.dumps({"request": request, "matches": hits}, indent=1) if a.json else render(request, hits))
        return 0  # a warning, never a failure
    if a.cmd == "build":
        manifest = json.loads(Path(a.manifest).read_text(encoding="utf-8")) if a.manifest else None
        build(a.from_dir, manifest)
        return 0
    return embed(check_only=a.check)


if __name__ == "__main__":
    sys.exit(main())
