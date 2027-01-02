---
name: capture-taste
description: Captures design and writing taste from accepted versus rejected examples, records a one-sentence reason and explicit scope (project, domain or global) in taste.md, surfaces unwritten patterns, applies matching preferences to a fresh brief without overriding explicit voice-to-brief constraints, and runs a no-rewrite honest review gate. Use when comparing versions to pin down what you like or hate, building or updating a taste.md or swipe file, applying standing taste to a new brief, or auditing a draft against recorded taste rules. Not for turning a single rough spoken or typed request into a prompt (use voice-to-brief), polishing prose without a taste log (use straight-prose), generating codebase Figma rules (use figma-create-design-system-rules), or numeric LLM prompt hill-climbing (use eval-hillclimb).
---

# capture-taste

Taste is built through rejection, not by describing an aesthetic from scratch. Most people cannot specify what they want in the abstract, yet they can look at five versions, pick the one they would put their name on, and say in one sentence why each other version lost.

This skill turns those rejections into a scoped, reusable `taste.md` that survives the next fresh session, applies only the right rules to a fresh brief, preserves every explicit `voice-to-brief` constraint, and checks drafts with an honest editor gate that never rewrites.

## Modes

1. **Capture** — Compare ~5 candidate versions (or an accepted/rejected pair), pick the winner, record one sentence per rejected version with an explicit scope in `taste.md`.
2. **Synthesize** — Read `taste.md` and `swipe/` notes to surface unwritten rules the user did not realize they had; propose promotions for explicit approval.
3. **Apply** — Filter `taste.md` to the active `project:` and `domain:` plus `global`, then apply matching preferences to a fresh brief while preserving all explicit `voice-to-brief` constraints.
4. **Review** — Run a separate editor pass on a draft against the active rules and brief constraints: verdict (`PASS`, `FIX`, or `START OVER`), exact quoted misses, rule IDs, and **no rewrite**.

## Scope rules (hard)

Every entry in `taste.md` must carry one explicit scope. Full schema and decision tree are in `references/taste-schema.md`.

- **`project:<slug>`** — Concrete props, subjects, brand assets, client quirks, or one-off campaign choices (for example, *"Use a shallow brass dabara"* belongs to `project:coffee-mockups`). **Default to `project:<slug>` whenever in doubt.**
- **`domain:<slug>`** — Repeatable craft rule for one medium or lane (for example, `domain:product-mockups`, `domain:landing-copy`, `domain:code-review`).
- **`global`** — Cross-project craft or voice preference independent of any single project's subject matter (for example, *"No hype adjectives; name one concrete physical detail instead"*).

**Never promote a project-specific rejection into a universal (`global`) rule.** A rule becomes `global` only when its reason is subject-independent AND either the user explicitly approves it or the same rejection pattern appears across at least two distinct projects.

## Precedence with `voice-to-brief`

When applying `taste.md` to a fresh brief (especially one produced by `voice-to-brief`):

1. **Explicit brief constraints always win.** Every exact value (names, numbers, units, files, paths, quoted text), every keep / leave / do-not-touch item, every negation, condition, step order, and stop point from the brief must survive unchanged.
2. **Scope filter first.** Load only `global`, matching `domain:<slug>`, and matching `project:<slug>`. Never load rules from another `project:*`.
3. **Yield visibly on conflict.** If an active taste rule conflicts with an explicit brief constraint (for example, the brief says *"Use a matte ceramic tumbler for the travel SKU"* while `T-001` says *"Use a shallow brass dabara"*), obey the brief constraint and add one short line under the brief: `Yielded: <rule-id> to explicit brief constraint "<quote>"`.
4. **Never silently rewrite `taste.md`.** One-off brief overrides stay in that brief unless the user asks to update `taste.md`.

## Workflow

### 1. Capture from rejections

1. Ask for or inspect a small batch (~5 versions, or at least one winner and one rejected version).
2. Identify the **winner** the user would put their name on.
3. For each rejected version, capture **one concrete sentence** stating why it lost. Reject vague labels ("feels off", "boring") — ask what specific detail caused the rejection.
4. Classify each preference's **scope** (`project:<slug>`, `domain:<slug>`, or `global`) using the decision tree in `references/taste-schema.md`. If the rule names a project-specific prop, vessel, product, or client asset, lock it to `project:<slug>`.
5. Append dated, ID-numbered entries (`T-001`, `T-002`, ...) to `taste.md` alongside the **Loves**, **Hates**, and **Swipe folder** (`swipe/`) sections.

### 2. Synthesize unwritten patterns

When `taste.md` has accumulated rejections across sessions (5+ entries or 2+ projects):

1. Read `taste.md` and any notes in `swipe/`.
2. Group recurring reasons across rejections to surface **unwritten rules** the user has been enforcing without naming them.
3. Present each candidate pattern with the exact entry IDs that support it and a proposed scope (`domain:` or `global`).
4. Wait for the user's explicit approval before promoting any rule's scope.

### 3. Apply to a fresh brief

1. Read the fresh brief and list every explicit constraint that must survive (matching `voice-to-brief` step 2: exact values, negations, keep/leave items, conditions, step order, stop points).
2. Filter `taste.md` to `global` + matching `domain:<slug>` + matching `project:<slug>`.
3. Enrich or shape the brief with the active taste rules that do not conflict with explicit constraints.
4. Log `Applied taste:` (rule IDs used) and `Yielded:` (any rule that yielded to an explicit brief constraint). Stop before executing the brief unless the user asked to run it.

### 4. Honest review gate (no rewrites)

Run as a separate editor pass with only: the active scoped rules from `taste.md`, the brief's explicit constraints, and the draft to inspect.

Return **only**:
- **Verdict:** `PASS` | `FIX` | `START OVER`
- **Findings:** bullet list where every item quotes the exact offending line or detail and names the rule ID (e.g., `T-003`) or brief constraint it violates.
- **No rewrite.** Do not supply a fixed version, replacement paragraph, or "here is a better draft". Stopping the reviewer from rewriting keeps the verdict honest.

## Verification script

Run the deterministic checker whenever `taste.md`, an applied brief, or a review-gate output changes:

```bash
python3 scripts/taste_check.py validate-taste taste.md
python3 scripts/taste_check.py filter taste.md --project saas-launch --domain landing-copy
python3 scripts/taste_check.py check-brief --taste taste.md --project saas-launch --domain landing-copy --constraints constraints.json --brief brief.txt
python3 scripts/taste_check.py check-review review.md
```

In `constraints.json`, list each negation from the brief in full under `negations` (for example, `"negations": ["Do not mention pricing"]`, not `"mention pricing"`). `check-brief` fails when the brief no longer contains that wording.

The script checks structure, scope hygiene, cross-project isolation, explicit constraint preservation, and no-rewrite compliance. It does not judge aesthetic quality — reread the output against the user's actual rejections.

## Examples and tests

- Worked end-to-end example (coffee mockups / shallow brass dabara, cross-project isolation, `voice-to-brief` constraint preservation, honest review gate, and observable team metric): `examples/coffee-mockups-worked-example.md`
- Schema and scope decision tree: `references/taste-schema.md`
- Trigger and behavioral test cases: `evals/test-cases.md` and `evals/test_taste_check.py`

## Rules

- Rejections first: never invent an abstract aesthetic manifesto without concrete accepted/rejected examples.
- One sentence per rejection: concise, specific, observable.
- Scope defaults narrow: `project:<slug>` unless proven broader.
- Explicit `voice-to-brief` constraints outrank every taste rule.
- The review gate judges and cites; it never rewrites.
