#!/usr/bin/env python3
"""Inventory an agent harness: prompt size, prescriptive rules, tools, timeouts, compaction.

Standard library only. Reads files, never edits them. Prints a plain-text report
so two runs on the same files give the same output.

Usage:
  python harness_inventory.py --prompt system.md [--prompt more.md]
                              [--tools tools.json] [--config agent.json ...]

--prompt  Text file holding the system prompt (repeatable).
--tools   JSON: a list of tool schemas or names, or an object with a "tools" list.
--config  Any text/JSON/YAML/TOML file to scan for timeouts and compaction
          settings (repeatable). A JSON config with a "prompt" string or a
          "tools" list is also used as prompt/tools input.

Exit codes: 0 report printed, 2 bad input.
"""
import argparse
import json
import re
import sys

# Words that tell the model HOW to work (axis A1). shortcut: English only,
# a keyword heuristic; a human still judges each hit.
RULE_RE = re.compile(
    r"\b(always|never|must|do not|don't|prefer|make sure|you should|before (?:you|editing|making|running)"
    r"|first,|step \d|checklist|lifecycle|verify|remember to|important:"
    # Tool-preference rules: "Use read to ... instead of cat", "Use edit for ...".
    r"|use \w+ (?:instead of|only for|for|to)\b)",
    re.IGNORECASE,
)
# Key names that fix execution time or memory policy in advance (axes A2, A3).
# Optional type between key and value covers Python/TS fields such as
# `timeout: int = 30`; `_` is a digit separator (`2_147_483_647`).
_TYPE = r"(?::\s*[A-Za-z_][\w\[\]|., ]*?\s*)?"
_NUM = r"(\d[\d_]*(?:\.\d+)?%?)"
TIMEOUT_RE = re.compile(r"([\w.\-]*timeout[\w.\-]*)\"?\s*" + _TYPE + r"[:=]\s*\"?" + _NUM, re.IGNORECASE)
COMPACT_RE = re.compile(
    r"([\w.\-]*(?:compact|summar|threshold|truncat|max_output|context_limit|auto_compress"
    r"|reserve|keep_?recent|max_?lines|max_?bytes|max_?tokens)[\w.\-]*)\"?\s*" + _TYPE + r"[:=]\s*\"?" + _NUM,
    re.IGNORECASE,
)
# Truncation written as a template test, e.g. Jinja `{% if output | length < 10000 %}`.
LENGTH_CMP_RE = re.compile(r"\blength\s*<=?\s*(\d[\d_]*)")
# YAML keys whose value is prompt text (mini-swe-agent, SWE-agent style configs).
YAML_PROMPT_RE = re.compile(
    r"^(\s*)(system_template|instance_template|system_prompt|prompt|instructions)\s*:\s*(.*)$"
)
MAX_RULE_LINES = 25


def is_ceiling(key):
    # A MAX_* timeout is an upper bound on what the model may set, not a preset.
    return re.search(r"(?:^|[._\-])max", key, re.IGNORECASE) is not None


def yaml_prompts(text):
    """Yield (key, value) for prompt-like YAML keys. shortcut: line-based, not a
    full YAML parser; handles inline values and | / > block scalars, which is
    what agent configs use. Upgrade to a parser if nested flow styles appear."""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        m = YAML_PROMPT_RE.match(lines[i])
        i += 1
        if not m:
            continue
        indent, key, rest = len(m.group(1)), m.group(2), m.group(3).strip()
        if rest[:1] in ("|", ">"):
            body = []
            while i < len(lines):
                line = lines[i]
                if line.strip() and len(line) - len(line.lstrip()) <= indent:
                    break
                body.append(line.strip())
                i += 1
            value = "\n".join(body).strip()
        else:
            value = rest.strip("'\"")
        if value:
            yield key, value


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError as exc:
        print(f"error: cannot read {path}: {exc}", file=sys.stderr)
        sys.exit(2)


def tokens(text):
    # shortcut: ~4 chars per token; use the provider's tokenizer for exact counts.
    return round(len(text) / 4)


def tool_names(data):
    if isinstance(data, dict):
        data = data.get("tools", [])
    names = []
    for item in data if isinstance(data, list) else []:
        if isinstance(item, str):
            names.append(item)
        elif isinstance(item, dict):
            fn = item.get("function", item)
            names.append(str(fn.get("name", "?")))
    return names


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--prompt", action="append", default=[])
    ap.add_argument("--tools")
    ap.add_argument("--config", action="append", default=[])
    args = ap.parse_args(argv)
    if not (args.prompt or args.tools or args.config):
        ap.print_usage(sys.stderr)
        return 2

    prompt_parts, tools, tool_text, settings = [], [], "", []

    for path in args.prompt:
        prompt_parts.append((path, read(path)))

    if args.tools:
        tool_text = read(args.tools)
        try:
            tools = tool_names(json.loads(tool_text))
        except json.JSONDecodeError as exc:
            print(f"error: {args.tools} is not JSON: {exc}", file=sys.stderr)
            return 2

    for path in args.config:
        text = read(path)
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            data = None
        if isinstance(data, dict):
            if isinstance(data.get("prompt"), str) and not data["prompt"].startswith("file://"):
                prompt_parts.append((f"{path}#prompt", data["prompt"]))
            if isinstance(data.get("tools"), list) and not tools:
                tools = tool_names(data)
                tool_text = json.dumps(data["tools"])
        elif path.lower().endswith((".yaml", ".yml")):
            for key, value in yaml_prompts(text):
                prompt_parts.append((f"{path}#{key}", value))
        for n, line in enumerate(text.splitlines(), 1):
            for m in TIMEOUT_RE.finditer(line):
                kind = "ceiling" if is_ceiling(m.group(1)) else "timeout"
                settings.append((kind, path, n, m.group(0).strip()))
            for m in COMPACT_RE.finditer(line):
                settings.append(("memory", path, n, m.group(0).strip()))
            for m in LENGTH_CMP_RE.finditer(line):
                settings.append(("memory", path, n, m.group(0).strip()))

    print("# Harness inventory")
    print()
    print("## A1 prompt (strategy)")
    total_words = 0
    for path, text in prompt_parts:
        words = len(text.split())
        total_words += words
        print(f"- {path}: {words} words, ~{tokens(text)} tokens")
    print(f"- total prompt words: {total_words} (Freehand reference: ~200)")
    hits = []
    for path, text in prompt_parts:
        for n, line in enumerate(text.splitlines(), 1):
            # A prompt stored as one long line still yields one hit per sentence.
            for sentence in re.split(r"(?<=[.!?])\s+", line):
                if RULE_RE.search(sentence):
                    hits.append(f"  {path}:{n}: {sentence.strip()[:160]}")
    print(f"- prescriptive sentences: {len(hits)}")
    for h in hits[:MAX_RULE_LINES]:
        print(h)
    if len(hits) > MAX_RULE_LINES:
        print(f"  ... {len(hits) - MAX_RULE_LINES} more")
    print()
    print("## A2 tools (execution)")
    print(f"- tool count: {len(tools)} (Freehand reference: 1, bash with a model-set timeout)")
    if tools:
        print(f"- names: {', '.join(tools)}")
    servers = [t for t in tools if t.startswith("@")]
    if servers:
        print(f"- MCP server entries: {len(servers)} ({', '.join(servers)}); each holds many tools, not counted")
    if tool_text:
        raw = json.loads(tool_text)
        raw = raw.get("tools", []) if isinstance(raw, dict) else raw
        names_only = isinstance(raw, list) and all(isinstance(t, str) for t in raw)
        if names_only:
            print(f"- schema size: names only, no schemas given (~{tokens(tool_text)} tokens of names)")
        else:
            print(f"- schema size: ~{tokens(tool_text)} tokens")
    timeouts = [s for s in settings if s[0] == "timeout"]
    print(f"- fixed timeout settings: {len(timeouts)}")
    for _, path, n, text in timeouts:
        print(f"  {path}:{n}: {text}")
    ceilings = [s for s in settings if s[0] == "ceiling"]
    if ceilings:
        print(f"- timeout ceilings (upper bounds, not presets): {len(ceilings)}")
        for _, path, n, text in ceilings:
            print(f"  {path}:{n}: {text}")
    print()
    print("## A3 memory")
    mem = [s for s in settings if s[0] == "memory"]
    print(f"- compaction/truncation settings: {len(mem)}")
    for _, path, n, text in mem:
        print(f"  {path}:{n}: {text}")
    if not args.config:
        print("- no --config given: timeouts and compaction were not scanned")
    return 0


if __name__ == "__main__":
    sys.exit(main())
