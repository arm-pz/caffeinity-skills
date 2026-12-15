---
name: anthropic-claude-code-playbook
description: Apply Anthropic's 5 internal Claude Code workflows and team operating patterns to any codebase or task. Includes codebase onboarding & architecture mapping via CLAUDE.md, visual/stacktrace incident debugging with cloud console walkthroughs, cross-functional plain-text automation for finance/marketing/ops, autonomous prototyping with the 33% one-shot/auto-accept loop, and session wrap-up continuous CLAUDE.md updates. Use when the user asks to adopt Anthropic's internal Claude Code workflows, map an unfamiliar codebase like Anthropic teams do, debug incidents using dashboard screenshots or terminal logs, run plain-text non-engineering task pipelines, or set up self-updating repository documentation. Not for general git push quiz gating (use proof-before-push), CI typecheck harnesses (use portable-harness), or single-variant bioinformatics analysis.
version: 1.0.0
---

# Anthropic Claude Code Playbook

Operationalize the five core workflows and development patterns used internally across engineering, infrastructure, design, and non-technical teams at Anthropic.

Anthropic teams treat Claude Code not as a passive auto-completer, but as an autonomous agentic partner capable of executing end-to-end tasks, navigating multi-thousand-file codebases, guiding operators through visual cloud dashboards, and continuously documenting repository conventions.

---

## The 5 Core Workflows

### Workflow 1: Codebase Navigation & Architecture Mapping (Onboarding)
*Replaces static data catalogs and manual file hunting.*

1. **Locate or Initialize Context**:
   - Check repository root for `CLAUDE.md` or `.claude/`.
   - Identify build systems (`package.json`, `Cargo.toml`, `pyproject.toml`, `go.mod`).
2. **Trace Upstream & Downstream Dependencies**:
   - Identify data flow entrypoints (API routes, event handlers, CLI commands).
   - Trace pipeline inputs to database models and downstream client/dashboard consumers.
3. **Generate Component Map**:
   - Summarize the top 3-5 critical directories.
   - List key configuration files and environment variable dependencies.
   - Detail runtime commands: test, lint, dev build, and deploy.

### Workflow 2: Visual & Stacktrace Incident Debugging (Crisis Resolution)
*Cuts incident troubleshooting time from hours to minutes.*

1. **Ingest Error Telemetry**:
   - Ingest raw terminal logs, stack traces, or dashboard screenshots (e.g., GCP, AWS, Kubernetes).
2. **Visual UI Navigation Guide**:
   - If dashboard screenshots or console descriptions are provided, generate a step-by-step menu navigation path (e.g., *Console > GKE > Clusters > Cluster Details > Pod CIDR Allocation*).
   - Diagnose root-cause warnings (e.g., node IP exhaustion, quota limits, broken ingress).
3. **Produce Remediation Commands**:
   - Output exact, copy-pasteable terminal commands with variable placeholders clearly marked.
   - Provide a post-fix health check command to verify resolution.

### Workflow 3: Cross-Functional Plain-Text Automation
*Enables non-engineers (Legal, Marketing, Finance, Ops) to build and run production pipelines.*

1. **Accept Plain-Text Runbooks**:
   - Ingest non-technical specifications written in markdown or plain English (e.g., *"Query weekly subscriber churn, compute retention by cohort, and output formatted summary"*).
2. **Translate to Tool Invocations**:
   - Convert natural language requirements into deterministic scripts (Node.js/Python/Shell).
   - Execute calculations, transform data, or generate batch content variants.
3. **Format Deliverables**:
   - Output structured CSV/Excel tables, clean markdown summaries, or modular assets without requiring manual engineering review.

### Workflow 4: Autonomous Prototyping & The "Slot Machine" Heuristic
*Balances 33% one-shot speed with structured collaborative iteration.*

1. **The One-Shot Probe (33% Rule)**:
   - For focused, bounded tasks, attempt a direct end-to-end implementation with unit tests in a single autonomous pass.
2. **Evaluate & Branch**:
   - If tests pass and output matches intent: accept and proceed.
   - If the implementation drifts, gets stuck, or exceeds 2 failed correction cycles: **reset workspace state (`git checkout .`)** and switch to guided synchronous mode.
3. **Auto-Accept Testing Loop**:
   - For rapid iteration, run the verify-and-fix loop until all regression tests pass cleanly.

### Workflow 5: Continuous `CLAUDE.md` Self-Updating Loop
*Creates compounding repository intelligence that improves future sessions.*

1. **Session Retrospective**:
   - At the conclusion of any feature, bugfix, or migration, review the git diff (`git diff HEAD~1`).
2. **Extract Learned Conventions**:
   - Identify new commands, unexpected gotchas, undocumented library quirks, or refactored module paths discovered during execution.
3. **Update Repository Memory**:
   - Append or update the repository's `CLAUDE.md` with concrete rules, test commands, and architectural notes.

---

## Execution Protocol

When this skill is triggered:
1. **Clarify the Workflow**: Identify which of the 5 workflows matches the user's immediate request.
2. **Inspect Existing Context**: Look for `CLAUDE.md`, existing docs, git status, and log outputs.
3. **Execute Transparently**: State the workflow phase being executed, execute necessary commands or analysis, and show empirical verification.
4. **Offer Memory Update**: Conclude by asking if newly uncovered project patterns should be committed to `CLAUDE.md`.
