# x-client-calendar

An agent skill that builds a dated, **client-first** content calendar for X (Twitter) from a product, its proof points and a goal such as paying clients or followers. It confirms the plan first, verifies every number against a source, reads X's own creator guidance, measures what the top-engaging recent posts in your niche actually do, then drafts every post and thread with a hook, one call to action, a media suggestion, a first-reply link, a posting time in two timezones and weekly metrics. It checks the drafts against X's length rule and your facts list. It **never posts or schedules anything**: you approve each post in your own tools.

It is honest about the odds. If a small following cannot reach the goal from posts alone, the plan says so and moves the weight to replies, warm outreach and introductions.

Works in Claude Code, Codex and Cursor. Plain Markdown plus two small Python scripts (standard library only).

## Install

```
npx skills add arm-pz/x-client-calendar --skill x-client-calendar
```

Or copy the `x-client-calendar/` folder into `~/.claude/skills/` (Claude Code), `.agents/skills/` or `.cursor/skills/`, then start a new session. Check that `x-client-calendar` appears in the agent's skill list.

Research uses X read tools if you have them connected (post search, user posts). Without them the skill falls back to web search and says how much weaker the niche evidence is.

## Try it

- "Plan 4 weeks of X posts for me. I have 33 followers and want 4 clients before Dec 24."
- "What should I tweet every weekday until Christmas so people hire me?"
- "My X account is flat. Find out what works for Claude Code accounts right now and plan around it."

## What it does

1. Restates the brief in five lines and waits for a yes.
2. Writes a facts list: each number, its source, its date.
3. Reads X's creator guidance and records what each source covers.
4. Pulls recent niche posts and runs `scripts/analyze_posts.py` (median length, media share, question and long-post counts, offer and roll-call posts, top posts).
5. Designs the cadence: offers and proof lead, one case-study thread a week, a daily reply routine.
6. Drafts each post, then runs `scripts/check_posts.py` (weighted length, weekday match, duplicates, numbers not in the facts list, emoji, hashtags).
7. Delivers the calendar with a "What X recommends" section and a "Check before posting" list.

## Layout

```
x-client-calendar/
├── SKILL.md                      # the 8-step workflow
├── LICENSE
├── CHANGELOG.md
├── references/
│   ├── research-playbook.md      # how to read creator guidance and measure the niche
│   ├── calendar-format.md        # sections, cadence, hook rules, metrics rules
│   ├── x-guidance-snapshot.md    # dated snapshot of X's guidance and ranking weights
│   └── trigger-cases.md          # 14 description-level trigger cases and boundary pairs
├── scripts/
│   ├── analyze_posts.py          # summarise saved X API responses
│   ├── check_posts.py            # check drafts before delivery
│   └── test_scripts.py           # self-check: python -I -B scripts/test_scripts.py
└── evals/
    └── evals.json                # 12 prompts with expected behaviour
```

## Boundaries

- **Handles:** a dated X calendar for a client or follower goal, built from measured niche posts and X's guidance.
- **Does not handle:** one-off posts or multi-platform packs (use `platform-content`), sales pages (`sales-copy`), editing posts you already wrote (`wordsmith`), repo discoverability (`findable`), business strategy (`strategy-memo`), or reading your own analytics export (`data-readout`).
- **Overlap to know about:** `platform-content` also claims "30-day calendars" for X. See `references/trigger-cases.md`, section "Overlap to settle".

## Test results

Version 0.1.0:

- Validator (`tune-skill`'s `check_skill.py`): 0 fail, 0 warn (with PyYAML installed; 1 warn without it).
- Script self-check: 19 pass, 0 fail.
- Trigger cases (hand-run on descriptions): 11 pass, 2 fail on overlap with other calendar skills, 1 reviewed only. None executed in a live agent.
- Not tested: the end-to-end workflow in a second agent session, and the install command, because the repo does not exist yet.

## Version

See CHANGELOG.md.
