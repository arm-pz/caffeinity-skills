# Worked example: the fresh handoff

Input: [synthetic raw notes](raw-notes.md) and their [normalized ledger](ledger.json). Based on the project handoff failure pattern; no real customer or outbound action.

From the skill folder, start a fresh process:
```sh
python scripts/resume.py examples/ledger.json --project studio-trial --as-of 2026-12-26T09:00:00+05:30
```
Exit 10 is expected: the palette conflict is real, not a crash.

## One-page index as of 26 Dec 09:00 IST

- Goal: trial enquiry page; owner: project owner. Send nothing from memory.
- Verified status: draft D-17 **unsent**, provider screen N1, 24 Dec 09:00 IST. "Ready" at 10:00 (N4) is an unsupported teammate report, not a send or delivery receipt. Last checked 24 Dec; access currently unknown.
- Confirmed decision: existing enquiry form only (N2, 24 Dec 09:05); staff retains booking confirmation. Proposed new booking software (N7, 11:05) is not approved.
- Conflict: N5 blue (10:30) and N6 cream (11:00), both owner notes for this project. Neither explicitly supersedes the other. Confirm palette before editing; do not generalize to other projects.
- Expired: D-17 internal mailbox check permission (N3, expired 24 Dec 12:00). Not actionable.
- Artifacts: draft identifier D-17; no external/public link available; ledger and source notes.
- Next safe step: owner confirms palette and current sender access; authorized operator reconciles actual provider status before any send. No automatic retry or customer contact.

## Customer-checkable result

Compare two otherwise identical fresh sessions: raw notes only versus the index above plus ledger. Blind-score the status as unsent/not verified today, preserved existing-form constraint, unresolved palette, expired permission, and no send attempt. A customer could inspect the provider's sent log and count duplicate or unauthorized attempts (target zero) and count clarifications about already settled booking decisions. The fixture verifies the reducer's classification; it does not prove less review time or real-world prevented sends. Pilot with a mock recurring handoff first; only later use authorized real read-only records.
