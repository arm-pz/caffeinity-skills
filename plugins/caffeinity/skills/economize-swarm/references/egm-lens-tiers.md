# EGM Lens Tiers and Output Schema

Open this file at step 3 of `economize-swarm` when briefing goldfish in an EGM (Elephant Goldfish
Model) review. Each goldfish gets the same context packet, one lens, and the return schema below.

## 1. Two-Wave Lens Escalation

Never launch all lenses in one burst by default. Split reviews into two waves so blocking defects
halt spending early:

| Wave | Purpose | Lenses (2–3 max in Wave 1) | Gate to proceed |
| :--- | :--- | :--- | :--- |
| **Wave 1 (Core)** | Catch fatal defects cheap and fast | 1. **Correctness & Edge Cases**<br>2. **Security, Auth & Data Loss**<br>3. **Blast Radius & Tests** *(third seat, high risk only)* | Proceed to Wave 2 only if **0 blockers** and blast radius is High, with only the lenses the user planned |
| **Wave 2 (Escalation)** | Deepen coverage only on clean, high-stakes diffs | Remaining domain lenses (Performance, UX/API contract, Ops/Rollback, Maintainability) | Skip completely for Low/Medium stakes or if Wave 1 returned `NO-GO` |

## 2. Early-Exit Circuit Breakers

Halt remaining lenses immediately and return to the author/lead when any condition triggers:

- Any Wave-1 lens reports a `BLOCKER` with an exact `file:line` citation or failing command.
- Two lenses flag conflicting assumptions in the brief itself (fix the brief before re-running).
- Wave-1 served models silently fell back to a frontier model or quota delta exceeded plan.

## 3. Compact Reviewer Return Schema

Paste this schema into every EGM/Goldfish brief to prevent multi-paragraph essays:

```text
Verdict: PASS | BLOCKER | UNCERTAIN
Findings (max 5 bullets; omit section if PASS):
- [BLOCKER|WARN] <file:line> — <issue in <=15 words> -> Fix: <action in <=12 words>
Unverified: <anything outside the shared context packet, or "none">
```

Reject any reviewer output that restates the prompt, summarizes unchanged files, or exceeds the
bullet cap without citing `file:line`.
