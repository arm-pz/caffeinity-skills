#!/usr/bin/env python3
"""Check a Gemini API file slicing request against the documented options.

Reads a JSON file holding an Interactions API request body, a list of content
blocks, a single content block, or a function_result block. Reports errors
(options the docs reject or do not define) and warnings (valid but probably
not what was meant), plus a rough page-image token estimate for documents.

Standard library only, Python 3.9+. Does not call the API.

Usage:
    python3 slice_check.py request.json [--pages N] [--sheets N] [--json]
"""
import argparse
import json
import re
import sys

DOC_LAYERS = {"page_image", "page_text"}
SHEET_LAYERS = {"data", "formulas", "visual"}
VIDEO_LAYERS = {"frames", "audio", "transcript"}
RESOLUTIONS = {"low", "medium", "high"}
PAGE_TOKENS = {"low": 280, "medium": 560, "high": 1120}
OFFSET_RE = re.compile(r"^(\d+(?:\.\d+)?)s$")
CELL_RE = re.compile(r"^\$?[A-Za-z]{1,3}\$?\d+(?::\$?[A-Za-z]{1,3}\$?\d+)?$")
SHEET_MIMES = {
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "application/vnd.ms-excel",
    "application/vnd.oasis.opendocument.spreadsheet",
}
FILE_TYPES = {"document", "video", "audio"}


class Report:
    def __init__(self):
        self.errors = []
        self.warnings = []
        self.notes = []
        self.blocks = 0

    def err(self, where, msg):
        self.errors.append(f"{where}: {msg}")

    def warn(self, where, msg):
        self.warnings.append(f"{where}: {msg}")

    def note(self, where, msg):
        self.notes.append(f"{where}: {msg}")


def offset_seconds(value):
    if not isinstance(value, str):
        return None
    m = OFFSET_RE.match(value)
    return float(m.group(1)) if m else None


def check_layers(rep, where, layers, allowed, label):
    if not isinstance(layers, list) or not layers:
        rep.err(where, f"content_layers must be a non-empty list of {label}")
        return []
    bad = [x for x in layers if x not in allowed]
    if bad:
        rep.err(where, f"content_layers {bad!r} not valid for {label}; allowed: {sorted(allowed)}")
    if len(set(map(str, layers))) != len(layers):
        rep.warn(where, "content_layers repeats a value")
    return [x for x in layers if x in allowed]


def check_page_options(rep, where, opts, block, pages):
    if not isinstance(opts, dict):
        rep.err(where, "page_options must be an object")
        return
    for k in opts:
        if k not in {"start_page", "end_page", "content_layers"}:
            rep.err(where, f"unknown page_options field '{k}'")
    start, end = opts.get("start_page"), opts.get("end_page")
    for name, v in (("start_page", start), ("end_page", end)):
        if v is None:
            continue
        if isinstance(v, bool) or not isinstance(v, int):
            rep.err(where, f"{name} must be an integer (1-indexed)")
        elif v <= 0:
            rep.err(where, f"{name} is {v}; 0 or less returns an invalid argument error")
    if isinstance(start, int) and isinstance(end, int) and not isinstance(start, bool) and end < start:
        rep.err(where, f"end_page {end} is before start_page {start}")
    if pages is not None:
        if isinstance(start, int) and start > pages:
            rep.warn(where, f"start_page {start} is past the end of a {pages}-page file; the slice is empty")
        if isinstance(end, int) and end > pages:
            rep.warn(where, f"end_page {end} is past the end; it clamps to page {pages}")
    layers = None
    if "content_layers" in opts:
        layers = check_layers(rep, where, opts["content_layers"], DOC_LAYERS, "documents (page_image, page_text)")
    res = block.get("resolution")
    if res == "high" and layers == ["page_text"]:
        rep.warn(where, "resolution only affects page images, and content_layers is page_text only")
    # token estimate
    if layers is None or "page_image" in layers:
        first = start if isinstance(start, int) and start > 0 else 1
        last = end if isinstance(end, int) else pages
        if last is not None and pages is not None:
            last = min(last, pages)
        if last is not None and isinstance(first, int) and last >= first:
            n = last - first + 1
            per = PAGE_TOKENS.get(res if res in RESOLUTIONS else "medium", 560)
            rep.note(where, f"about {n * per} page-image tokens for {n} page(s) at {res or 'medium'} (estimate)")
        elif pages is None and start is None and end is None:
            rep.note(where, "whole file sent as page images; pass --pages to estimate tokens")


def check_sheet_options(rep, where, opts, block, sheets):
    if not isinstance(opts, dict):
        rep.err(where, "spreadsheet_options must be an object")
        return
    for k in opts:
        if k not in {"sheet_index", "visible_cells", "content_layers"}:
            rep.err(where, f"unknown spreadsheet_options field '{k}'")
    idx = opts.get("sheet_index")
    if idx is not None:
        if isinstance(idx, bool) or not isinstance(idx, int):
            rep.err(where, "sheet_index must be an integer (1-indexed tab position)")
        elif idx <= 0:
            rep.err(where, f"sheet_index is {idx}; 0 or less returns an invalid argument error")
        elif sheets is not None and idx > sheets:
            rep.err(where, f"sheet_index {idx} is above the sheet count {sheets}; invalid argument error")
    cells = opts.get("visible_cells")
    if cells is not None and (not isinstance(cells, str) or not CELL_RE.match(cells.strip())):
        rep.err(where, f"visible_cells {cells!r} is not A1 notation such as 'A1:H50' or 'B5'")
    layers = None
    if "content_layers" in opts:
        layers = check_layers(rep, where, opts["content_layers"], SHEET_LAYERS, "spreadsheets (data, formulas, visual)")
    if "resolution" in block and layers is not None and "visual" not in layers:
        rep.warn(where, "resolution applies to the visual layer, which is not selected")


def check_offsets(rep, where, proc):
    vals = {}
    for name in ("start_offset", "end_offset"):
        if name in proc:
            s = offset_seconds(proc[name])
            if s is None:
                rep.err(where, f"{name} {proc[name]!r} must be a second string ending in 's', such as '90s' or '12.5s'")
            vals[name] = s
    a, b = vals.get("start_offset"), vals.get("end_offset")
    if a is not None and b is not None and b <= a:
        rep.err(where, f"end_offset {proc['end_offset']} must be greater than start_offset {proc['start_offset']}")


def check_block(rep, block, where, pages, sheets):
    if not isinstance(block, dict):
        return
    btype = block.get("type")
    if btype == "function_result":
        result = block.get("result")
        items = result if isinstance(result, list) else [result]
        for i, item in enumerate(items):
            check_block(rep, item, f"{where}.result[{i}]", pages, sheets)
        return
    if btype not in FILE_TYPES:
        return
    rep.blocks += 1
    proc = block.get("processing")
    mime = block.get("mime_type", "")

    if btype == "video":
        if isinstance(proc, str):
            if proc not in {"auto", "static", "agentic"}:
                rep.err(where, f"processing '{proc}' is not one of auto, static, agentic")
            return
        if proc is None:
            return
        if not isinstance(proc, dict):
            rep.err(where, "video processing must be an object or 'auto'/'static'/'agentic'")
            return
        ptype = proc.get("type")
        custom = [k for k in ("start_offset", "end_offset", "fps", "content_layers") if k in proc]
        if ptype != "static" and custom:
            rep.err(where, f"custom video options {custom} need processing type 'static', got {ptype!r}")
        elif ptype not in {"static", None}:
            rep.err(where, f"video processing type {ptype!r} is not 'static'")
        for k in proc:
            if k not in {"type", "start_offset", "end_offset", "fps", "content_layers"}:
                rep.err(where, f"unknown video processing field '{k}'")
        check_offsets(rep, where, proc)
        if "fps" in proc:
            fps = proc["fps"]
            if isinstance(fps, bool) or not isinstance(fps, (int, float)) or not (0 < fps <= 24):
                rep.err(where, f"fps {fps!r} must be a number in (0, 24]")
        if "content_layers" in proc:
            check_layers(rep, where, proc["content_layers"], VIDEO_LAYERS, "video (frames, audio, transcript)")
        if "resolution" in block:
            rep.warn(where, "the docs do not show 'resolution' on video blocks; they use 'media_resolution'")
        return

    if btype == "audio":
        if proc is None:
            return
        if not isinstance(proc, dict):
            rep.err(where, "audio processing must be an object")
            return
        if proc.get("type") != "static":
            rep.err(where, f"audio processing type must be 'static', got {proc.get('type')!r}")
        for k in proc:
            if k not in {"type", "start_offset", "end_offset"}:
                rep.err(where, f"unknown audio processing field '{k}'")
        check_offsets(rep, where, proc)
        return

    # document
    if "resolution" in block and block["resolution"] not in RESOLUTIONS:
        rep.err(where, f"resolution {block['resolution']!r} must be low, medium or high")
    is_sheet = mime in SHEET_MIMES
    if proc is None:
        if is_sheet:
            rep.note(where, "no processing: all sheets with values, formulas and sheet names on Gemini 4")
        return
    if isinstance(proc, str):
        rep.err(where, f"document processing must be an object, not the string '{proc}'")
        return
    if not isinstance(proc, dict):
        rep.err(where, "document processing must be an object")
        return
    if proc.get("type") != "static":
        rep.err(where, f"document processing type must be 'static', got {proc.get('type')!r}")
    for k in proc:
        if k not in {"type", "page_options", "spreadsheet_options"}:
            rep.err(where, f"unknown document processing field '{k}'")
    if "page_options" in proc and "spreadsheet_options" in proc:
        rep.warn(where, "both page_options and spreadsheet_options are set; use one per file")
    if "page_options" in proc:
        if is_sheet:
            rep.err(where, "page_options on a spreadsheet; use spreadsheet_options")
        check_page_options(rep, where, proc["page_options"], block, pages)
    if "spreadsheet_options" in proc:
        if mime and not is_sheet:
            rep.warn(where, f"spreadsheet_options on mime_type '{mime}', which is not a spreadsheet type")
        check_sheet_options(rep, where, proc["spreadsheet_options"], block, sheets)
    if "page_options" not in proc and "spreadsheet_options" not in proc:
        rep.warn(where, "processing is set but has no page_options or spreadsheet_options")


def collect(data):
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        if "input" in data and isinstance(data["input"], list):
            return data["input"]
        return [data]
    return []


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check a Gemini file slicing request.")
    ap.add_argument("file", help="JSON file, or - for stdin")
    ap.add_argument("--pages", type=int, help="page or slide count of the document")
    ap.add_argument("--sheets", type=int, help="sheet count of the workbook")
    ap.add_argument("--json", action="store_true", help="print JSON")
    args = ap.parse_args(argv)
    try:
        if args.file == "-":
            raw = sys.stdin.read()
        else:
            with open(args.file, encoding="utf-8") as fh:
                raw = fh.read()
        data = json.loads(raw)
    except (OSError, json.JSONDecodeError) as e:
        print(f"ERROR cannot read JSON: {e}", file=sys.stderr)
        return 2
    rep = Report()
    for i, block in enumerate(collect(data)):
        check_block(rep, block, f"input[{i}]", args.pages, args.sheets)
    if rep.blocks == 0:
        rep.warn("input", "no document, video or audio blocks found")
    if args.json:
        print(json.dumps({"errors": rep.errors, "warnings": rep.warnings, "notes": rep.notes,
                          "file_blocks": rep.blocks}, indent=2))
    else:
        for e in rep.errors:
            print("ERROR " + e)
        for w in rep.warnings:
            print("WARN  " + w)
        for n in rep.notes:
            print("NOTE  " + n)
        print(f"{len(rep.errors)} error, {len(rep.warnings)} warn, {rep.blocks} file block(s)")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main())
