# Description-only free trigger check

Manually routed against project-memory, ship-second-brain, session-retrace, harness-audit, research-brief, tune-and-ship (real frontmatter read), and the adjacent retry/task-intent boundaries. No model-trigger run.

| Request | Expected owner | Manual result |
| --- | --- | --- |
| Write tomorrow's handoff with the actual evidence for each decision. | project-memory | PASS |
| Pick this project back up in a fresh session. Tell me what is actually confirmed and blocked. | project-memory | PASS |
| The latest handoff says ready but the older provider screen says unsent. Reconstruct its actual state. | project-memory | PASS |
| Fifteen chat threads and conflicting decisions; leave a one-page index the next agent can use. | project-memory | PASS |
| Which decisions from yesterday expired, and what still applies to this project? | project-memory | PASS |
| Build a company-wide markdown second brain with notes on people and linked ideas. | ship-second-brain | PASS |
| Find the old Claude Code chat about the redirect. | session-retrace | PASS |
| Diagnose redundant AGENTS.md instructions against past sessions. | harness-audit | PASS |
| Retry an email after a timeout, but don't double send. | retry/reconciliation, not project-memory | PASS |
| Research disputed market forecasts for a board brief. | research-brief | PASS |

Result: 10/10 descriptions routed by hand. This is a routing desk check, not independent model accuracy.
