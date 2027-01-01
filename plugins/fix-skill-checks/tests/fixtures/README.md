# January 1 benchmark-derived controls

The supplied benchmark was a Markdown catalog summary covering 112 skills:
69 PASS, 42 FAIL, and 1 INCOMPLETE. All 43 non-passing detailed sections were
matched to the corresponding table rows. The 259 detail entries include 254
normal findings, three harness effects, and two incomplete SkillSpector markers.

`jan01-benchmark-sanitized.json` contains 43 **reconstructed synthetic JSON
inputs**, not the evaluator's original JSON output. Only reported verdicts,
rule identifiers, severity labels, line numbers and anonymized artifact
coordinates are represented. Case, finding, occurrence and path identifiers
are synthetic. Harness effect entries use synthetic informational severity
because the Markdown gives effects rather than severity. Validator status is
reconstructed from table categories; the detailed lists are not a complete
validator lineup. No source snippets, commands, personal information, original
skill names or actual file paths appear. The benchmark's full raw reports
and original source versions were not supplied.

The tests therefore assert that every case remains HOLD, partial coverage
is visible, all 257 finding entries preserve their identities and coordinates,
both incomplete scanner markers survive (including the one case that is also
FAIL), and absent findings are not classified as fixed. This is evidence of
the helper's report handling, not a new scan, a repaired catalog, or a claim
that every original scanner finding was correct.

The separate synthetic controls in the test file cover malformed reports,
full-lineup clean reports, duplicate identities, snippet omission and comparison.
