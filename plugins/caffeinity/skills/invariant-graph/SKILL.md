---
name: invariant-graph
description: Audit architecture invariants across the full default-branch tree after merge and trace regressions to commits using persisted scorecards. Use when asked to declare or verify dependency direction, module ownership, public contracts, or undeclared external dependencies on main, or to identify when a checked invariant first broke. Do not use for PR-only review, feature implementation, or architecture redesign.
---

# Invariant Graph

Use this after merge to answer “does the whole still hold?” Keep PR Graph's pre-merge verdict separate. A trigger does not authorize a repo mutation.

1. Resolve the repository, its default branch, and the immutable commit to audit. For the pilot, pin `arm-pz/pr-graph`'s main SHA. Scan the whole declared scope at that SHA, not changed files or the working copy. Do not install or execute code from the audited checkout.
2. Read the checked-in invariant file and verify its owner and revision. Each entry needs an ID, plain-language rule, repository-relative path scope, check type and configuration, owner, and severity. Use the format in [the pilot guide](references/pilot.md). Prose-only rules are UNKNOWN, even if they look satisfied. Syntax, scope, and checker errors must surface.
3. Run a trusted, deterministic checker for each rule. Prefer a bounded import or AST check. A command checker (not part of the pilot) must be preapproved and registered by ID in the trusted runner, not arbitrary shell from the invariant file.
4. Emit a JSON scorecard per audited SHA and preserve immutable observations per commit, rule, and checker revision. PASS requires a completed check over the entire scope and no violation. FAIL requires concrete path and line evidence, plus an offending commit only if history warrants naming one. UNKNOWN covers no run, empty/unreadable scope, unsupported rules, timeout, or incomplete evidence with no proven violation. A confirmed violation can still be FAIL when another file was unreadable. Include coverage notes. Never report an unexecuted rule as PASS.
5. Attribute on the audited branch's first-parent history, using exact SHAs and the same rule definition and checker revision. Walk backward from the failing SHA through contiguous FAIL scorecards to the immediately preceding PASS. The first FAIL after that PASS introduced the current regression on this branch. If there is an UNKNOWN, missing or incomparable scorecard, or no earlier PASS, leave the introducing commit unset and show the earliest observed failure separately. Do not substitute a file's last editor for the introducing commit.
6. Triage: for low severity, prepare a narrowly scoped fix PR only when the fix is mechanical, tested, and authorized by repo policy. Route high/critical failures to the declared owner and keep the invariant incident on hold pending their decision. Do not claim a post-merge check stopped a merge or automatically revert. Any PR that edits the invariant file requires a human owner to review it. Never change a failing rule just to green the scorecard.

## Pilot

Start with five rules in one category on PR Graph, a single script that writes JSON, and one post-merge workflow run step. Record baseline scores and verify one real violation before expanding. A synthetic regression proves the checker works, not that the repo has a violation. Do not activate a workflow, propose a fix PR, or make a release claim based on an unverified assumption.

Report the SHA, counts by verdict, file:line evidence and owner, any attribution gaps, and the next action. Do not write features or redesign the architecture.
