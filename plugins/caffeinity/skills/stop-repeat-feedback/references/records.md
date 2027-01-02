# The two records

Copy the files in `examples/first-try/` and edit them.

## lessons.jsonl

One JSON object per line.

| Field | Needed | Meaning |
| --- | --- | --- |
| `id` | yes | Short and unique, such as `first-try` |
| `scope` | yes | Where it applies, such as `lessons` or `releases`. `all` loads every time |
| `rule` | yes | One sentence saying what to do |
| `evidence` | yes | What went wrong, when, and where to see it |
| `check` | no | Command that exits 0 when the live file is right |
| `control` | no | The same check pointed at a saved copy of the mistake. It must exit 1 |
| `retired` | no | Who retired it and why. A retired lesson is not loaded |

## task.json

| Field | Meaning |
| --- | --- |
| `task`, `outcome`, `builder` | Text. `outcome` is one sentence |
| `scopes` | Scopes this task touches. The gate lists the lessons it did not load, so a missing scope shows |
| `files` | `path` and `sha256` for each file, from the `hash` command. Include scripts and saved copies that the checks use |
| `round`, `max_rounds` | Whole numbers. The defaults are 1 and 3 |
| `checks` | Each has `id`, `claim`, and either `check` (with an optional `control`) or two written results |
| `lesson_results` | Written results for lessons that have no command, keyed by lesson id |
| `review` | `reviewer`, `revision`, `verdict` (`pass` or `fail`) and `disagreements` (an empty list if none; leaving it out is a problem) |
| `gaps` | What was not tested: `what`, `needs`, and `blocks`. A gap blocks unless `blocks` is false |

A written result is `{"result": "pass", "evidence": "...", "revision": "..."}`, once under `builder` and once under `reviewer`. Both are required when there is no command. With a command they are optional, but one that is not a pass still blocks.

`revision` comes from the `revision` command. It covers the files, the outcome, the scopes, the checks, the gaps and the lessons that apply. Change any of them and the earlier results are refused.

## Commands

- A list with one argument per item: `["{python}", "check.py", "page.html"]`. No shell, so no pipes or `&&`. Put those in a script.
- `{python}` becomes the Python running the gate.
- Commands run in the folder that holds `task.json`. File paths are read from there too.
- Send any output file to a temporary folder outside the project. A file a command writes inside it counts as unreviewed on the next run.
- Each has 600 seconds unless `--timeout` says otherwise.
- A control must exit exactly 1. A program that cannot start, or a Python error, is refused. Other tools may also exit 1 when they crash, so make your check exit with another code when it cannot load the file, as the example does.
