---
name: trim-agent-harness
description: Audit an AI agent harness (system prompt, tool list, command timeouts, context compaction) and produce a trim plan that hands decisions back to a capable model, following the Freehand paper (arXiv 2612.02442) - one shell with model-set timeouts, memory as an editable file, a per-turn meter, nothing else decided in advance. Produces an inventory, a cut/replace/keep table across strategy, execution and memory, a draft lean system prompt, and an A/B plan. Use whenever the user asks why their coding agent is slow, costly or stuck polling, wants to shrink a system prompt or tool set, asks whether plain bash beats many tools, is designing or reviewing an agent loop or harness, or cites the Bitter Lesson for agents, even if they never say "harness". Not for writing or slimming a SKILL.md (use tune-skill or write-skill), running benchmarks, or reviewing permissions and sandboxing, which this keeps as they are.
---

# trim-agent-harness

A harness is the loop around a model: it sends context, runs the model's actions and returns what happened. Most harnesses also decide, before the task starts, how to approach it, which tools to use and how long to wait, and what to forget. The Freehand paper found that for frontier models those presets cost more than they save. This skill finds each preset in a real harness, says whether to cut it, replace it with a lever, or keep it, and drafts the lean version. It plans; it does not edit the harness unless the user asks.

## Rules

- **Find the model tier first.** On lower-tier models the paper's first-party harnesses beat Freehand by 5-7 points. Presets there are a crutch. If the harness runs a small, fast or older model, say so at the top and recommend keeping strategy presets; trim only pure overhead.
- **Never cut a boundary.** Permissions, sandboxing, approval gates, total budget caps and format-error retries limit *what* the agent may do, not *how*. They stay, and the report lists them as kept.
- **Every cut needs a lever.** Removing a fixed timeout means adding a timeout the model sets per call. Removing compaction means an editable history plus a meter showing context size and cost. Removing workflow rules means a prompt that describes the runtime. A cut with no lever leaves the model unable to make the decision you handed back.
- **Evidence from files, not memory.** Every finding quotes the file and line it came from. If a prompt is injected at runtime and not on disk (a config's prompt field can be a pointer), say which part you could not see instead of guessing.
- **Paper numbers are the paper's.** Cite them from `references/freehand.md` with the paper as source. Never present them as a forecast for the user's harness; the A/B plan is how they find out.
- **Plan, do not apply.** Edits to the user's harness happen only when they ask, one axis at a time, so a score change can be traced to its cause.

## Workflow

1. **Collect the harness.** Ask for, or locate: the system prompt (files and anything injected at runtime), the tool schemas or tool list, and the config holding timeouts, output truncation and compaction. Ask which model or models run it. A repo with an `AGENTS.md`, `CLAUDE.md`, an agent JSON or YAML config, or harness source code is enough to start. If the prompt is built in code (string templates in `.ts` or `.py`), rebuild the default prompt into a text file, quote the source lines it came from, and pass that file as `--prompt`; do not pass the raw source file as the prompt.
2. **Run the inventory.** From this skill's folder:

   ```
   python scripts/harness_inventory.py --prompt <prompt-file> --tools <tools.json> --config <config-file>
   ```

   Every flag is optional and `--prompt`/`--config` repeat. A JSON config's `prompt` string and `tools` list are read too, and so are a YAML config's `system_template`, `instance_template`, `system_prompt`, `prompt` and `instructions` values. Source files (`.py`, `.ts`) can go in as `--config` too: typed fields such as `timeout: int = 30` are found. The script counts prompt words and approximate tokens, lists sentences with prescriptive words (always, never, prefer, must, verify, step N, "use X for/to/instead of"), counts tools and schema size (it says "names only" when no schemas were given, and lists `@server` entries whose tools it cannot count), and lists numeric timeout and compaction/truncation settings. `MAX_*` timeouts are listed apart as ceilings: an upper bound on a model-set timeout is not a preset. It is a keyword heuristic: read each hit, drop false ones. Still grep the harness source for timeout, truncation and compaction constants yourself and quote them; the script only sees files you pass it.
3. **Classify every finding.** Open `references/freehand.md` for the axis table. Put each item under A1 strategy, A2 execution, A3 memory, or Boundary.
4. **Give each item a verdict**, one of:
   - `cut` - pure overhead the model does not need (reminders, tool-preference rules, duplicated instructions).
   - `replace` - name the lever (model-set `timeout_s`, editable transcript, status line, descriptive prompt line).
   - `keep: boundary` - a limit on what may happen.
   - `keep: crutch` - helps a weaker model; say which model.
   - `unsure` - say what would settle it.
5. **Draft the lean prompt.** Follow the "Lean prompt pattern" in `references/freehand.md`. Write it in the user's domain, about 150-250 words, describing the runtime only. Do not copy the paper's prompt. If the real prompt was not seen (injected at runtime, a pointer, a file you could not open), still draft from what is visible: the tool list, the config, the runtime it names. Head the draft `Partial draft: built from <what you saw>; not seen: <what>`, invent nothing about the unseen part, and say what to collect so the draft can be finished.
6. **Write the A/B plan.** Same task set (at least 10 real tasks from the user's work, or an existing benchmark slice), same model, old harness vs trimmed. Measure score or pass rate, cost per task, wall time, and turns. Change one axis per run if the user wants causes. State the stop rule: keep a change only if score holds and cost or time drops.

## Report

Use this shape. Keep each table cell to a phrase.

```
## Harness trim plan: <harness name>
Model tier: <model(s)> -> <frontier | lower-tier | mixed>; <one line on what that means here>
Not seen: <runtime-injected text, files you could not open, or "none">

### Inventory
<script output summary: prompt words / tokens, prescriptive sentences, tools, schema tokens, timeouts, compaction>

### Verdicts
| # | Axis | Finding (file:line) | Verdict | Lever or reason |

### Kept boundaries
<list>

### Lean prompt draft
<"Partial draft: built from ...; not seen: ..." when the prompt was not seen>
<the draft, 150-250 words>

### A/B plan
<tasks, metrics, arms, stop rule>

Source: Freehand, arXiv:2612.02442. Paper numbers are not a forecast for this harness.
```

## Hand off

- Slimming or retriggering a `SKILL.md` goes to `tune-skill`; writing a new skill goes to `draft-skill`.
- Permission, sandbox and prompt-injection review is a security review, not this audit; say so and stop.
- Running the A/B is the user's benchmark or eval tooling; this skill hands over the plan block above.
