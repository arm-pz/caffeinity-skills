# Anthropic Internal Claude Code Practices & Workflows

Reference guide distilled from Anthropic's public engineering reflections and field notes:
*Source: [How Anthropic teams use Claude Code | Claude by Anthropic](https://claude.com/resources/articles/how-anthropic-teams-use-claude-code)*

---

## 1. High-Velocity Codebase Orientation

### The Problem
Traditional developer onboarding relies on static wikis, stale data catalogs, and tribal knowledge scattered across Slack channels. New hires spend weeks understanding upstream sources feeding data pipelines.

### Anthropic's Approach
- Anthropic engineers and data scientists use Claude Code as a live, interactive data catalog.
- Claude parses `CLAUDE.md` files placed in repositories and sub-packages.
- Claude traces dependencies across complex pipelines:
  - From raw ingest tables / schemas
  - Through transformation DAGs and batch jobs
  - To final business intelligence dashboards
- Result: Engineers pinpoint the exact source files and line ranges for changes in minutes rather than days.

---

## 2. Infrastructure Incident Management & Visual Cloud Console Guidance

### The Problem
Cloud infrastructure incidents (e.g., Kubernetes scheduling failures, IP exhaustion, IAM misconfigurations) often require navigating complex cloud consoles (Google Cloud, AWS) under severe time pressure.

### Anthropic's Approach
- Engineers take screenshots of cloud management consoles and error dashboards.
- Screenshots and raw terminal stack traces are passed directly into Claude Code.
- Claude analyzes the visual UI state:
  - Identifies obscure warning badges (e.g., secondary CIDR range IP exhaustion).
  - Provides step-by-step menu click-through guidance for non-specialist engineers.
  - Outputs exact CLI remediation commands (e.g., subnet expansion, pod eviction, quota adjustment).
- Result: Incidents that previously required paging infrastructure specialists are resolved immediately by front-line responders.

---

## 3. Democratizing Engineering for Non-Technical Operators

### The Problem
Marketing, legal, finance, and product teams frequently encounter repetitive data manipulation or automation needs that are too small to justify an engineering sprint, yet too complex for no-code tools.

### Anthropic's Approach
- **Finance**: Team members write plain English `.txt` files describing data transformations (e.g., query revenue metrics, apply amortization schedules, output formatted spreadsheets). Claude Code executes these end-to-end.
- **Growth Marketing**: Marketers script programmatic generation of hundreds of distinct ad variations and localized landing pages.
- **Legal & Operations**: Legal teams build custom phone tree routing systems, compliance auditing checklists, and coordination apps directly using Claude Code terminal workflows.

---

## 4. Engineering Heuristics: The One-Shot Probe & Auto-Accept Loops

### The 33% One-Shot Heuristic
- For bounded, well-scoped tasks, Anthropic engineers often give Claude Code a single comprehensive prompt to write the full implementation and tests.
- Internal data reveals an ~33% one-shot success rate.
- Strategy: If it succeeds in one shot, massive time is saved. If the model struggles or strays off-course after 1-2 follow-ups, engineers immediately discard the drifted state (`git checkout .` / stash) and drop into guided, step-by-step pairing.

### Auto-Accept Mode & Autonomous Loops
- During greenfield prototyping or refactoring, engineers engage auto-accept execution.
- Claude is instructed to run tests, parse compiler / test runner outputs, and fix errors autonomously until test suites pass.

---

## 5. Compounding Team Memory: The `CLAUDE.md` Feedback Loop

### The Problem
Agents repeatedly make the same mistakes in subsequent sessions if architectural lessons are not captured.

### Anthropic's Approach
- At the end of major work sessions, teams run a retrospective prompt:
  > *"Summarize the key architectural choices, test quirks, and commands discovered during this session, and suggest updates to our `CLAUDE.md`."*
- Updates are reviewed and committed to git alongside code changes.
- Every subsequent agent session reads the updated `CLAUDE.md`, creating a self-improving development loop.
