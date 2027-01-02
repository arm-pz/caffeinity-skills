# PR Graph pilot

The example manifest declares five **proposed Python sibling-import boundaries** on the five entry-point scripts. The allowed existing edges are `pre_pass → dup_check` and `stop_record → merge_gate`. Owner `arm-pz` is proposed for the pilot and should be confirmed before installation. These boundaries don't require new features or break existing dependencies. They cover static Python imports only: dynamic imports, resolved module identity, non-Python adapters, module ownership, public contracts and external dependencies are not measured by this pilot.

Copy the example manifest into the audited repository only after its owner approves it. Invoke this package's trusted, pinned runner outside that checkout:

```sh
python /trusted/invariant-graph/scripts/audit.py \
  --repo /checkouts/pr-graph --ref "$AUDITED_MAIN_SHA" \
  --manifest /trusted/policy/pr-graph.invariants.json \
  --history /scorecards/pr-graph
```

Each required entry in the nonempty paths list is an exact path or a Python fnmatch glob over Git-tracked files, with wildcards allowed to span slashes. A selector matching nothing creates an UNKNOWN unless there is already a proven violation. The scanner never follows symlinks or checks out audited code. The deny list matches a static module name or dotted descendant. It is deliberately not a Python import resolver.

Each rule has `id`, `rule`, `paths`, `owner`, `severity`, and optional `check`. In v1 only `{"type":"python-deny-import","modules":["module_name"]}` executes. For the other categories, keep check specs unverified until reviewed checkers exist. A malformed manifest or failure to resolve the commit fails the whole run without producing a scorecard: treat it as UNKNOWN at the workflow level, never green. Runner exit 0 means a report was produced, not that its rules passed.

Keep a separate authenticated history root per repository. The runner writes an immutable JSON observation at `<commit>/<checker-fingerprint>/<rule-signature>.json` per fully observed rule and emits a combined scorecard to stdout (schema 2). Attributions are derived at report time, so backfilling history can improve them without modifying observations. A different rule definition (even with the same ID) or checker source/Python version gets a separate record. UNKNOWN and any other result with coverage gaps stay in stdout only and do not reserve a history slot. Capture stdout separately if you need attempt logs. Incomplete history is still an attribution gap. Identical definitive reruns are no-ops; a conflicting write fails explicitly without overwriting history. Use a local filesystem supporting atomic hard links for the runner directory, and preserve the same create-only semantics when restoring or publishing to durable storage. Only trust records produced by the approved runner. V1 draft files named just `<commit>.json` aren't read by schema 2; backfill with the pinned revision if needed. If a push lands multiple commits, either backfill them safely or report the gap and leave the introducing commit unset.

## One post-merge step

Add a single audit run step to an existing workflow triggered by `push` on `main`, after trusted runner/policy and prior scorecards are available. Use a checkout with full first-parent history. The pre-provisioned scorecard directory must be durable across runs (the runner itself does not upload to a store). Use read-only repository credentials and no PR head code; choose `GITHUB_SHA` from that main push, not a later main tip:

```yaml
- name: Record main invariants
  run: |
    python "$RUNNER/scripts/audit.py" --repo "$GITHUB_WORKSPACE" \
      --ref "$GITHUB_SHA" --manifest "$TRUSTED_MANIFEST" --history "$SCORECARDS"
```

For the pilot, triage the JSON manually. This step does not change GitHub branch protections, open a fix PR, or declare a post-merge hold automatically. Confirm one real violation before expanding. Do not tighten a policy arbitrarily to manufacture a failure.

## Trigger cases

- Trigger: “Audit PR Graph’s architecture boundaries on main and report file:line evidence.”
- Trigger: “Find the first main commit that broke our checked-in dependency rule from saved scorecards.”
- Trigger: “Set up post-merge invariants for the five PR Graph scripts.”
- Trigger with an UNKNOWN outcome: “This prose says packages should stay simple. Record it as an invariant but we don't have an executable check.”
- Do not trigger: “Review this PR diff before it merges.”
- Do not trigger: “Implement a new PR Graph feature and refactor the architecture.”
- Do not trigger: “Check which agent skills are installed and whether their token budget is high.”
- Implicit trigger: “Every merge goes green, but I still don’t know whether the five scripts on main have started depending on each other in the wrong direction. Can you check the current tree and tell me when it started?”
