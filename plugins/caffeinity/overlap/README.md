# Does this skill already exist?

A duplicate check for workflow one (build-a-skill). Before a skill is drafted, it compares the
request with the name and description of every skill in `skill-index.json` and warns when one is
close. It uses no model and no paid API: plain TF-IDF keyword matching in the standard library,
about 0.1 seconds for the whole catalog.

It never blocks. For each close match it offers three choices:

1. **Use it as is**, with its install command.
2. **Fork it and tweak it**, when its license allows changed copies (keep its license file and
   notices). When it does not, or no license is stated, it says "use it, don't fork it".
3. **Build anyway**, when yours does something the match does not.

## Run it

```bash
python3 skill_overlap.py check "a skill that turns my X bookmarks into markdown notes"
python3 skill_overlap.py check --json "..."
```

Inside workflow one the same match runs in JavaScript before step 1. The warning goes into the
step 1 proposal and the run's `overlap` field; the run goes on either way. Pass `base: "<name>"`
to fork a match, or `overlap: "build"` to drop the warning.

## What is in the index

- This plugin's bundled skills (skillsmith), license from `plugin.json`.
- [anthropics/skills](https://github.com/anthropics/skills): each skill's own `LICENSE.txt`.
- [google/skills](https://github.com/google/skills) and
  [google-gemini/gemini-skills](https://github.com/google-gemini/gemini-skills): the repo license.

The license is read from the files, not assumed. On 15 Dec 2026 every Anthropic skill with a
license file was Apache 2.0, the document skills (docx, pdf, pptx, xlsx) included, and
`doc-coauthoring` had none, so the check says to ask before forking it. Both Google repos were
Apache 2.0.

The hourly rebuild in `.github/workflows/build-plugin.yml` refreshes the index
(`skill_overlap.py build`), which also rewrites the copy at the bottom of
`workflows/build-a-skill.js`. Tests: `python -I tests/test_skill_overlap.py`.
