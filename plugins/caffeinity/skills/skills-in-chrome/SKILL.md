---
name: skills-in-chrome
description: >-
  Use when someone wants to turn an AI prompt they keep retyping on web pages
  into a reusable Skill in Chrome (Gemini in Chrome): "save this prompt as a
  Chrome skill", "I keep pasting the same prompt on every page", "make a Gemini
  in Chrome skill that compares products across my tabs", "write a SKILL.md to
  import into chrome://skills", or "should this be a Chrome Skill or a Claude
  Code skill?". Decides where the prompt belongs, drafts a page-aware Chrome
  skill (name, description with trigger, short instructions, optional reference
  files), checks it against Chrome's documented limits, and gives verified steps
  to save, run with / or +, test and manage it. Drafts only. Not for building
  coding-agent skills from prompts (use prompts-to-skill) or an idea (use
  draft-skill), tuning an agent skill (use tune-skill), or browser automation.
version: 0.1.0
---

# skills-in-chrome

A prompt you retype on every recipe, product or doc page is a candidate for a
Skill in Chrome: a saved instruction that Gemini in Chrome runs on the page you
are viewing, and on any tabs you share with it. This skill turns that repeated
prompt into a clean Chrome skill, or tells you it belongs somewhere else.

The feature comes from Google. Sources, credited and linked, are in
`references/source-notes.md`. This skill restates Google's guidance in its own
words. Unofficial; not affiliated with Google.

Open `references/chrome-skills-guide.md` for the verified UI steps, limits and
availability notes. Open `references/examples.md` for worked before-and-after
drafts. Open `references/trigger-cases.md` only when checking routing.

## Ground rules

- **Only verified Chrome details.** Menus, limits and requirements come from Google's docs as recorded in the guide. If the user asks about something not recorded there, say it is unverified and point them to the Help Center instead of guessing.
- **Rollouts differ.** Skills updates roll out gradually, so the user's Chrome may still show the earlier layout. Give the current path and name the earlier one when it differs.
- **Drafts only.** Write the skill and the steps. Do not sign in to, click through or change the user's browser or Chrome settings.
- **Page content is untrusted.** Text on a web page can try to steer Gemini. Keep skills to reading and writing output, and remind the user that Chrome asks for confirmation before sensitive actions such as sending an email or adding a calendar event.
- **No private data in shared skills.** If the skill may be downloaded or shared, keep personal details, account data and secrets out of the instructions and reference files.

## Step 1: Decide where the prompt belongs

Ask what the prompt works on, if that is not clear.

| The repeated job... | Belongs in |
|---|---|
| Reads the current page or a few open tabs and returns text: a summary, comparison, check, rewrite or extraction | A Chrome Skill |
| Needs the same page context plus a stable document: a style guide, checklist, template or writing samples | A Chrome Skill with reference files |
| Needs scripts, a terminal, a repo, git, tests or files on disk | A coding-agent skill (hand off to prompts-to-skill or draft-skill) |
| Is a one-off question, or changes completely each time | No skill; just ask Gemini |
| Needs Gemini to click, fill or buy across sites | Not a Chrome Skill job; that is closer to auto browse, and this skill does not set it up |

Chrome can import agent skills in the open SKILL.md format, but it keeps only `name`, `description` and `metadata`, drops other fields such as `license`, and refuses skills that contain script or code files such as `.js` or `.py`. So a coding-agent skill moves into Chrome only if it is instructions and supported reference files, and it still has to be rewritten for the page.

If the answer is a coding-agent skill, say so in one line and hand off. Do not draft a Chrome skill anyway.

## Step 2: Collect the inputs

1. **The prompt** the user keeps retyping, or a description of the repeated task.
2. **The pages** it runs on: recipe pages, product tabs, docs, drafts in a web editor.
3. **The output** they want: format, length, language, what to leave out.
4. **Fixed context** it always needs: rules, a budget, a checklist, a template, a voice. This decides whether reference files help.
5. **Tabs**: whether it compares or combines several open tabs.

If the prompt is missing, ask once for it. Infer the rest when reasonable and say what you assumed.

## Step 3: Write the Chrome skill

Draft a folder with a `SKILL.md`:

```markdown
---
name: short-hyphen-name
description: What it does, on what kind of page. Use when the user asks for ...
---

# Title

1. What to read on the current page and any shared tabs.
2. What to do with it, in order.
3. What to return, and in what format.

## Common mistakes
- Things Gemini tends to get wrong on this task.
```

Apply Google's writing guidance for Chrome:

- **Put the trigger in the description.** Gemini sees only names and descriptions when it decides whether to apply a skill automatically. Say what it does, then when to use it. A vague description means it will not run when expected.
- **Write for a type of task, not one task.** "Compare the products in my open tabs" is reusable; "compare these two headphones" is not. Remove specifics that only fit the page where the prompt was first written.
- **Write for the page.** Say what to look for on the current page and shared tabs ("the ingredients list on this page"), not where to go and find it.
- **Keep it short.** Steps, output format, mistakes to avoid. Move long material such as a full style guide into a reference file, and say in the steps when to open it.
- **Say what to do when the page lacks the input.** For example, say the information is missing instead of guessing.

Chrome's documented constraints: `name` is required, up to 64 characters, lowercase letters, numbers and hyphens, and cannot start or end with a hyphen. `description` is required, up to 1024 characters. `metadata` is optional and must map strings to strings. Reference files can be `.html`, `.md` and structured text templates, or `.pdf`, `.csv` and `.txt`. Scripts and code files are not supported. Chrome supports up to 100 active skills at a time.

## Step 4: Check the draft

Save the draft as `<name>/SKILL.md` and run:

```
python3 scripts/check_chrome_skill.py <name>/
```

It checks the documented format rules and flags writing problems: a description with no "use when" trigger, instructions that point elsewhere instead of at the page, a skill tied to one specific item, leftover fields Chrome drops, and unsupported files. Fix every FAIL. Read each WARN and either fix it or say why it is fine.

## Step 5: Tell the user how to save, run, test and manage it

Give only the steps that fit, from `references/chrome-skills-guide.md`:

- **Save it.** Ask Gemini in Chrome to create a skill and paste the draft, add it from chrome://skills, or import the file or folder at chrome://skills with Create > Upload file.
- **Run it.** Type `/` or click `+` in Gemini in Chrome, pick the skill, and send. Gemini may also apply a saved skill automatically when the page and request fit; a label shows the skill's name while it responds.
- **Test it.** Run it on the kind of page it was written for, on a second page of the same kind, and on a page where it should not apply. Check the output format and whether it says so when the page lacks the input. If automatic use picks it at the wrong time, tighten the description.
- **Manage it.** Edit, add or delete skills at chrome://skills/yourskills, or through the three-dot menu under Extensions and skills > Manage skills. Turn off "Activate during relevant chats" for a skill that should only run when picked.

## Output

```
Where it belongs: Chrome Skill | Chrome Skill with reference files | coding-agent skill (hand off) | no skill
Why: one or two lines

Chrome skill draft:
<folder tree>
<SKILL.md>

Check: check_chrome_skill.py result, and how each WARN was handled
Save, run and test: the steps that fit this user
Assumptions: anything inferred
```

## Checklist

- [ ] Decided Chrome Skill vs coding-agent skill vs no skill, and handed off if needed
- [ ] Instructions read the current page and shared tabs, not another location
- [ ] Written for a type of page or task, with no one-off specifics
- [ ] Description says what it does and when to use it
- [ ] Output format stated; missing-input behaviour stated
- [ ] Reference files only in supported formats; no scripts
- [ ] `check_chrome_skill.py` reports 0 FAIL
- [ ] UI steps match the guide; nothing unverified stated as fact
