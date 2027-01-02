# taste.md Schema and Scope Rules

## File layout

Keep `taste.md` short, dated, and human-editable. Pair it with an optional `swipe/` folder holding screenshots, links, or excerpts of references you love.

```markdown
# Taste Profile

Updated: 2026-12-25
Swipe folder: swipe/

## Loves
- [global] Concrete physical details over abstract praise.
- [domain:product-mockups] Side window light with matte shadows.

## Hates
- [global] Hype adjectives ("revolutionary", "ultimate", "game-changing").
- [domain:product-mockups] Plastic studio reflections and floating 3D renders.

## Rules

| ID | Scope | Rule | Why (1-sentence rejection reason) | Source | Date |
| --- | --- | --- | --- | --- | --- |
| T-001 | project:coffee-mockups | Use a shallow brass dabara | Rejected v2/v3 because a tall steel tumbler hid the froth and broke the Madras filter-coffee silhouette. | coffee-mockups batch #1 (v1 won) | 2026-12-25 |
| T-002 | domain:product-mockups | Natural side window light with matte shadows | Rejected v4 because glossy overhead studio lighting made the brass look like plastic. | coffee-mockups batch #1 (v1 won) | 2026-12-25 |
| T-003 | global | Cut hype adjectives; name one concrete physical detail | Rejected v5 because "ultimate artisanal experience" sounded like generic ad copy. | coffee-mockups batch #1; saas-launch batch #1 | 2026-12-25 |
```

## Scope decision tree

Ask these three questions in order for every new rejection:

1. **Does the rule name a concrete prop, vessel, product SKU, person, brand asset, or one-off campaign detail?**
   - Examples: *"Use a shallow brass dabara"*, *"Show the 250g kraft pouch"*, *"Use the terracotta header band"*.
   - **Yes -> `project:<slug>`**. Stop here. Never mark this `global`.
2. **Does the rule govern craft choices specific to one medium or output lane, regardless of which product is featured?**
   - Examples: *"Natural side window light with matte shadows"* (`domain:product-mockups`), *"First sentence names the user problem, not the company"* (`domain:landing-copy`).
   - **Yes -> `domain:<slug>`**.
3. **Does the rule hold across unrelated mediums and projects (voice, clarity, anti-slop, structure)?**
   - Examples: *"Cut hype adjectives; name one concrete detail"*, *"Never bury the stop condition"*.
   - **Yes -> `global`**, ONLY if the user explicitly confirms it OR the `Source` column cites at least two distinct projects. Otherwise start it at `domain:<slug>` or `project:<slug>` and revisit during **Synthesize**.

`validate-taste` checks this from `Source`. Write one `<project-slug> batch #<n>` entry per batch, separated by `;`, with any note in parentheses. A `global` rule needs entries from two different project slugs (two batches of one project do not count), or a separate `user-approved` entry with an optional date: `coffee-mockups batch #1; user-approved 2026-12-25`.

## Unwritten-pattern synthesis protocol

When asked to synthesize patterns from `taste.md` and `swipe/`:

1. Read every row in `## Rules`, plus `## Loves`, `## Hates`, and filenames/notes in `swipe/`.
2. Cluster rows that share a root cause (e.g., three separate rejections all complaining about "generic", "stock", or "glossy").
3. Output a **Proposed Patterns** list:
   - Proposed rule (1 sentence)
   - Proposed scope (`domain:<slug>` or `global`)
   - Evidence: exact rule IDs (e.g., `T-002, T-006, T-009`)
4. Do not edit `taste.md` until the user approves each promotion.

## Honest review gate contract

The editor pass outputs **only** these two sections and nothing else:

```markdown
Verdict: PASS | FIX | START OVER

Findings:
- [T-003] "Experience the ultimate morning ritual" — uses hype adjective "ultimate" instead of a concrete physical detail.
- [BRIEF] Missing explicit constraint "14-day trial" from the source brief.
```

Rules for the editor pass:
- If `Verdict: PASS`, write `Findings: none`.
- Every finding must quote the exact offending text (in double quotes) and name the rule ID (`[T-xxx]`) or `[BRIEF]`.
- Keep each finding on one `- ` line. `check-review` fails any other line outside the `Verdict:` line and the `Findings:` heading.
- **Forbidden:** rewritten paragraphs, "Suggested rewrite:", "Here is an improved version:", or fenced draft blocks. Rewriting lets the reviewer quietly fix misses instead of exposing them.
