# Validation receipt

Source inspiration: Greg Isenberg, supplied transcript from episode at https://x.com/gregisenberg/status/2135846771968655563, 15:45–22:45 (plain-text project/decision memories, date claims, flag contradictions, compact handoffs); 51:03 (test impact for small teams). This is a new implementation, not a copy of the episode or its claims.

- check-skill-overlap at 206502da969f1fcd481ed698003c2943c42af61d: pre-draft new (closest research-brief 0.163); final new (ship-second-brain 0.216, session-retrace 0.191, agent-step-graph 0.133); 892 indexed skills, all six remote sources successful; two local sources empty. See [receipt](overlap-receipt.json). This lexical score is not semantic proof.
- Boundary: ship-second-brain maintains a team-wide linked note vault; project-memory owns only the per-project current-state handoff, explicitly scoped supersession and expiry, not the vault itself. session-retrace locates old discussions; agent-step-graph tracks execution steps rather than reconstructing sourced decisions across sessions. research-brief synthesizes outside research; harness-audit inspects configuration; tune-and-ship releases existing skills.
- tune-skill check_skill.py at publisher-pinned afef3e457746e084dc4b04c46981ea2b144d99cf: 0 FAIL / 0 WARN.
- unittest: 12/12 local tests, including new Python process reading only the synthetic ledger; invalid missing source fails closed, report cannot supersede verified receipt, cross-project override rejected, expired instruction cannot revive older grant.
- Free description-only routing: 10/10 manual, see [cases](trigger-cases.md). No paid calls or live model trigger tests. Actual customer benefit remains unverified. No customer action, no secrets copied. 
