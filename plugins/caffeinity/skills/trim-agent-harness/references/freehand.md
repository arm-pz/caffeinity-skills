# Freehand: what the paper found, in the form the audit needs

Source: "Freehand: The Bitter Lesson Comes to Agent Harnesses", arXiv:2612.02442, Dec 2026. [abs](https://arxiv.org/abs/2612.02442) · [HTML](https://arxiv.org/html/2612.02442). Everything below is paraphrased from the paper; numbers are the paper's, not measured by this skill. Content was rephrased for compliance with licensing restrictions.

Open this file at step 3 (classify) and step 5 (draft the lean prompt) of SKILL.md.

## The claim

Every preset in a harness is a decision made before the model has seen the task. For weaker models presets prevent more errors than they block (a crutch). For frontier models they override better in-task decisions and still cost tokens every turn (a cage). The paper's rule: give the model a shell, its own memory and a meter, and let it decide everything else.

## The three axes the audit classifies against

| Axis | What the harness fixes in advance | Mainstream examples the paper audited | Freehand replacement (the lever) |
|---|---|---|---|
| A1 strategy | How to approach a task: workflows, tool preferences, recurring reminders | Gemini CLI ~3.9K-word prompt with a research-strategy-execution lifecycle and a loop checker from turn 30; Codex ~3.3K words (rg-first, batching, testing rules); OpenCode ~1.5K words; Claude Code read-before-edit rules and system reminders; DeepSeek Harness reminders after 3/5/8 identical calls | A ~200-word prompt that only describes the runtime and says nothing else is decided for the model. No runtime reminders. |
| A2 execution | How to act and how long to wait: wrapped tools, fixed command timeouts | Codex 23 entry points (~15.1K-token static prefix); Claude Code 22 tools (~8.5K); Gemini CLI 16 (~9.5K); DeepSeek Harness 34 (~6.5K); OpenCode 10 (~5.2K); Pi 4 (~1.2K); mini-swe-agent bash only but a hardcoded 30 s timeout | One tool, `bash(command, timeout_s?)`. Default 120 s, model may set 1 to 86,400 s per call. Replying with no tool call ends the task. Static prefix ~0.35K tokens. |
| A3 memory | What to remember: append-only history plus threshold auto-compaction and output truncation | Codex summarizes at 90% of window; DeepSeek Harness at 80% and truncates outputs over 8,192 chars; Claude Code near window minus ~33K; Pi at window minus 16,384; Gemini CLI masks tool output over 256 KiB | History lives in the environment as an editable `transcript.json` in the provider's native message format. If the model edits it, the edited version is sent next (malformed edits are reverted with an error). Images are viewed by inserting a native image block into the transcript. |
| Meter | (mainstream: none, or rules instead) | — | After each turn, one status line: turn number, current context size, cumulative input (cached) and output tokens, cost so far, minutes elapsed. It reports, never instructs. |

## What stays with the host (never cut)

Permissions, sandboxing and total budgets. They limit what the agent may do, not how it solves the task. Also low-level loop plumbing: format-error retries and hard turn/cost ceilings.

## Why deleting alone is not enough

Handing back a decision only works if the model also gets the lever for it. A shell with a fixed timeout, a history that only grows and no view of spend still leaves the model unable to decide how long to wait, what to forget, or whether progress is worth the cost. Every "cut" in an audit therefore needs a paired "replace with" unless the item is pure overhead.

## Evidence to cite (and its limits)

- 11 model-benchmark settings, 5 domains (Terminal-Bench 4, Terminal-Bench Science, Agents' Last Exam, OSWorld 2.1, AutomationBench), 3 frontier families. Freehand beat each first-party harness (Codex, Claude Code, Gemini CLI) in all 11: +5.1 pp mean score, 45% lower mean per-task cost.
- Mean over the 10 GPT-6-astra / Claude Opus 5.5 settings: Freehand 63.2% at $3.41/task; first-party 58.4% at $6.48; Pi 59.3% at $4.59; DeepSeek Harness 57.4% at $13.31; OpenCode 56.8% at $5.06. In a same-machine rerun the other harnesses took 17-62% longer.
- Ablation, swap self-managed memory for 90% auto-compaction: accuracy unchanged, cost +18% (ALE) and +5% (TB4). So A3 mainly saves cost on long tasks.
- Ablation, put Codex's prompt and tools back into Freehand: accuracy -3.8 pp (ALE) and -2.5 pp (TB4), cost +67% and +52%. So A1 and A2 drive both score and cost.
- mini-swe-agent (bash only, six-step checklist, 30 s timeout) trailed Freehand by 3.5 pp at 30% higher cost. Fewer tools alone do not explain the gain.
- A fixed 30 s timeout turned one long wait into 334 polling calls at over ten times the cost on one TB4 run.
- **Crutch-to-cage reversal:** on lower-tier models (GPT-6 Sol, Claude Sonnet 5.5, DeepSeek V4.1 Flash) the first-party harness beat Freehand by 5.1-6.7 pp on TB4. The trim advice applies to frontier-class models only.
- Short tasks (AutomationBench, ~14 turns): models left history untouched on 97.8-99.8% of tasks; savings came from leaner turns.

Limits: one paper, the authors' own harness, benchmark tasks. Treat the numbers as a reason to run an A/B on the user's own tasks, not as a promise.

## Lean prompt pattern (write it fresh, in the user's domain)

Do not copy the paper's prompt verbatim. Write about 150-250 words that only state facts about the runtime:

1. What the agent is and that one loop sends the conversation, runs the tools it calls and appends results.
2. That nothing else is decided for it: approach and context use are its own call; the goal is to finish accurately and efficiently.
3. The tool list (ideally just a shell) and that it sets each command's timeout.
4. Where the editable context file is, that edits take effect next turn, and how to view an image through it.
5. What the per-turn status line reports.
6. How the task ends (reply with no tool call) and what that reply should state: what was produced and where.
7. The host boundaries that remain (sandbox, permissions, budget caps), stated as facts, not as workflow.
