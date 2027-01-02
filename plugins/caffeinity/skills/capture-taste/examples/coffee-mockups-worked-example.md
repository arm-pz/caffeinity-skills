# Worked Example: Coffee Mockups -> Scoped Taste -> Fresh Briefs

This example walks through the full `capture-taste` loop on a real recurring workflow (visual mockups + launch copy for a small product team), showing how a project-specific preference (*"Use a shallow brass dabara"*) stays isolated from other projects while cross-project taste carries forward and explicit `voice-to-brief` constraints stay intact.

---

## Step 1: Compare 5 versions and log 1-sentence rejections

The team generated 5 hero mockup candidates for the **Madras Filter Coffee** line (`project:coffee-mockups`, `domain:product-mockups`).

- **Winner (v1):** Overhead-angled shot of filter coffee poured into a shallow brass dabara on a dark teak table, natural side window light, matte shadows, caption naming the 80/20 chicory roast.
- **Rejected v2:** Tall stainless steel tumbler hid the froth and broke the traditional Madras filter-coffee silhouette.
- **Rejected v3:** Deep soup-bowl brass dish looked oversized next to the tumbler instead of a shallow brass dabara.
- **Rejected v4:** Glossy overhead studio lighting made the brass surface look like coated plastic.
- **Rejected v5:** Caption opened with *"Experience the ultimate artisanal coffee ritual"*, which sounded like generic ad copy.

---

## Step 2: Record into `taste.md` with explicit scope

| ID | Scope | Rule | Why (1-sentence rejection reason) | Source | Date |
| --- | --- | --- | --- | --- | --- |
| T-001 | project:coffee-mockups | Use a shallow brass dabara | Rejected v2/v3 because a tall steel tumbler or deep bowl broke the Madras filter-coffee silhouette and hid the froth. | coffee-mockups batch #1 (v1 won) | 2026-12-25 |
| T-002 | domain:product-mockups | Natural side window light with matte shadows; reject plastic studio gloss | Rejected v4 because glossy overhead studio lighting made the brass look like coated plastic. | coffee-mockups batch #1 (v1 won) | 2026-12-25 |
| T-003 | global | Cut hype adjectives ("ultimate", "revolutionary", "artisanal"); name one concrete physical detail | Rejected v5 because "ultimate artisanal coffee ritual" sounded like generic ad copy. | coffee-mockups batch #1; saas-launch batch #1 | 2026-12-25 |

**Why the scopes differ:**
- `T-001` (`project:coffee-mockups`) names a concrete physical vessel specific to this product line. Promoting it to `global` would pollute unrelated projects (like a SaaS landing page or hardware datasheet).
- `T-002` (`domain:product-mockups`) governs lighting craft for product photography regardless of the product being photographed.
- `T-003` (`global`) governs voice across every project and medium, confirmed across two distinct projects.

### Pattern synthesis (after 2+ sessions)

When asked to read `taste.md` and `swipe/` for unwritten rules:

> **Proposed unwritten pattern (needs user approval before adding):**
> - **Candidate rule:** Ground every visual or copy claim in one verifiable material or measurement (wood grain, roast ratio, latency number) rather than mood words.
> - **Proposed scope:** `global`
> - **Supporting evidence:** `T-002`, `T-003`, plus `swipe/teak-lighting-ref.jpg`.

---

## Step 3A: Apply to a DIFFERENT project (cross-project isolation test)

**Fresh brief from `voice-to-brief`** (`project:saas-launch`, `domain:landing-copy`):

> Write the hero headline and subhead for `SyncPulse`. Keep the `14-day trial` number exact. Do not touch the pricing table. Stop after the headline and subhead.

**Scope filter result:**
- Included: `T-003` (`global`)
- Excluded: `T-001` (`project:coffee-mockups` — wrong project), `T-002` (`domain:product-mockups` — wrong domain)

**Applied brief:**

```text
Write the hero headline and subhead for SyncPulse. Lead with one concrete product detail (no hype adjectives such as "ultimate" or "revolutionary"). Keep the 14-day trial number exact. Do not touch the pricing table. Stop after the headline and subhead.
```

- `Applied taste:` `T-003`
- `Excluded scopes:` `T-001` (`project:coffee-mockups`), `T-002` (`domain:product-mockups`)
- `Yielded:` none

Notice: *"shallow brass dabara"* never appears, and every explicit `voice-to-brief` constraint (`SyncPulse`, `14-day trial`, `Do not touch the pricing table`, `Stop after the headline and subhead`) survives verbatim.

---

## Step 3B: Apply to the SAME project when the brief explicitly overrides a taste rule

**Fresh brief from `voice-to-brief`** (`project:coffee-mockups`, `domain:product-mockups`):

> Mock up the travel SKU. Use a matte ceramic tumbler instead of brass. Keep the steel decoction dripper unchanged. Preview 1 frame first.

**Scope filter result:**
- Included: `T-001` (`project:coffee-mockups`), `T-002` (`domain:product-mockups`), `T-003` (`global`)
- Conflict detected: `T-001` (*"Use a shallow brass dabara"*) conflicts with explicit brief constraint *"Use a matte ceramic tumbler instead of brass"*. Explicit brief constraint wins.

**Applied brief:**

```text
Preview 1 frame of the travel SKU mockup. Use a matte ceramic tumbler instead of brass. Keep the steel decoction dripper unchanged. Light with natural side window light and matte shadows (no plastic studio gloss). If any caption appears, name one concrete physical detail and avoid hype adjectives. Stop after the 1-frame preview.
```

- `Applied taste:` `T-002`, `T-003`
- `Yielded:` `T-001` to explicit brief constraint *"Use a matte ceramic tumbler instead of brass"*

---

## Step 4: Honest review gate (no rewrite)

Suppose a draft for Step 3A came back as:

> **SyncPulse — The ultimate team sync tool.**
> Start your free trial today and transform your workflow. We also simplified your pricing table below.

Running the separate editor pass against `T-003` and the explicit brief constraints returns **only**:

```markdown
Verdict: FIX

Findings:
- [T-003] "The ultimate team sync tool" — uses hype adjective "ultimate" instead of naming one concrete product detail.
- [BRIEF] "Start your free trial today" — dropped the exact constraint "14-day trial".
- [BRIEF] "We also simplified your pricing table below." — violated explicit constraint "Do not touch the pricing table".
```

No rewritten headline is provided. The author fixes the draft against the quoted failures and re-runs the gate.

---

## Step 5: Observable commercial improvement (small-team verification)

A small agency or product team running 10 recurring creative/copy briefs per month can verify `capture-taste` on two concrete, countable metrics without any subjective survey:

1. **Fewer repeated taste-correction rounds per brief:** Track review comments in Slack or PR threads that repeat an already-stated preference (e.g., *"too glossy"*, *"cut the hype adjectives"*, *"wrong vessel"*). Baseline without `taste.md`: **3–4 revision rounds per brief**. Target with `capture-taste` + honest review gate: **<=1 revision round per brief** (at least 50% fewer review turns before approval).
2. **Zero cross-project rule leaks:** Run `python3 scripts/taste_check.py check-brief ...` across 10 consecutive briefs spanning >=2 projects; verify **0** occurrences of a `project:<A>` rule leaking into `project:<B>` and **0** dropped `voice-to-brief` explicit constraints.
