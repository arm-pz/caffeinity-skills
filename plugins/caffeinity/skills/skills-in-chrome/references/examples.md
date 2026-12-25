# Worked examples

These drafts were written for this skill and checked with
`scripts/check_chrome_skill.py`. They have not been run inside Chrome, so treat
the outputs as expected behaviour, not recorded results.

## Example 1: a prompt retyped on recipe pages

User: "Every time I open a recipe I ask Gemini to work out the protein per serving. Save that as a Chrome skill."

Where it belongs: Chrome Skill. It reads the current page and returns text.

The original prompt was tied to one page ("how much protein is in this chili?"). The draft generalizes it to any recipe page and says what to do when servings are missing.

```
protein-per-serving/
└── SKILL.md
```

```markdown
---
name: protein-per-serving
description: Works out the protein per serving for the recipe on the current page, using its ingredients and serving count. Use when the user asks about protein, macros or nutrition for a recipe they are viewing.
---

# Protein per serving

1. Read the ingredients list and the serving count on the current recipe page.
2. Estimate the protein in each ingredient, then the total for the recipe.
3. Divide by the serving count to get protein per serving.
4. Return a short table of ingredients with estimated protein, then the total and the per-serving figure.

## Common mistakes

- If the page gives no serving count, say so and give the recipe total instead of assuming a number.
- If an ingredient has no amount, say which one and that the estimate is rough.
- Do not add nutrition claims the page does not support.
```

Test: run it on two different recipe pages, then on a page with no recipe, and check that it says the information is missing instead of inventing it.

## Example 2: comparing products across tabs

User: "I keep asking Gemini to compare the products in my open tabs against my budget."

Where it belongs: Chrome Skill. It works across shared tabs.

```markdown
---
name: compare-products-in-tabs
description: Compares the products shown in the current tab and the shared tabs side by side on price, key specs and fit for the user's needs. Use when the user asks to compare, choose between or shortlist products across open tabs.
---

# Compare products in tabs

1. Read the product name, price and main specs on the current tab and each shared tab.
2. Build one table with a column per product and a row per spec that the pages share.
3. Mark any spec a page does not list as "not listed".
4. If the user gave a budget or must-haves, add a row showing which products meet them.
5. End with a two-line summary of the trade-offs, without picking for the user unless asked.

## Common mistakes

- Do not compare specs that only one page lists without marking the others "not listed".
- Do not use prices from memory; use the prices on the pages.
```

## Example 3: a fixed document belongs in a reference file

User: "I want Gemini in Chrome to check drafts in our web editor against our team style guide."

Where it belongs: Chrome Skill with reference files. The style guide is stable context, so attach it instead of pasting it into the instructions.

```
draft-style-check/
├── SKILL.md
└── references/
    └── style-guide.pdf
```

```markdown
---
name: draft-style-check
description: Checks the draft on the current page against the team's style guide and lists each problem with a suggested fix. Use when the user asks to review, check or proof a draft against the style guide or team rules.
---

# Draft style check

1. Read the draft on the current page.
2. Open references/style-guide.pdf and check the draft against each rule.
3. List each problem: quote the text, name the rule, suggest a fix.
4. If there are no problems, say so.

## Common mistakes

- Do not rewrite the whole draft unless asked.
- Do not invent rules that are not in the style guide.
```

## Example 4: not a Chrome Skill

User: "Turn my prompts for reviewing pull requests and running the test suite into a Chrome skill."

Where it belongs: coding-agent skill. It needs a repo, git and a terminal, and Chrome does not support script files in skills. Hand off to prompts-to-skill (a list of prompts) or draft-skill (a plain idea).
