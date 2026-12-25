# Trigger cases

Reviewed by hand against the `description` in SKILL.md and the sibling
descriptions in the Skillsmith set (caffeinity-skills). Not run in a live agent
session with automatic skill selection.

| # | Message | Kind | Should load | Expected behaviour | Result |
|---|---------|------|-------------|--------------------|--------|
| 1 | "Save this prompt as a Chrome skill: work out the protein per serving on any recipe page." | clear trigger | skills-in-chrome | drafts protein-per-serving, runs checker, gives save/run/test steps | routes correctly |
| 2 | "I'm tired of pasting the same prompt on every product page." | implicit trigger | skills-in-chrome | treats it as a repeated page prompt, asks for the prompt if missing | routes correctly |
| 3 | "Make a Gemini in Chrome skill that compares products across my open tabs." | clear trigger | skills-in-chrome | multi-tab Chrome skill draft | routes correctly |
| 4 | "Write a SKILL.md I can import into chrome://skills for checking drafts against our style guide." | clear trigger | skills-in-chrome | Chrome skill with the style guide as a reference file | routes correctly |
| 5 | "My Chrome skill never runs automatically, it only works when I type slash." | implicit trigger | skills-in-chrome | checks the description for a trigger, explains automatic use and the per-skill toggle | routes correctly |
| 6 | "Should this prompt be a Chrome Skill or a Claude Code skill?" | boundary question | skills-in-chrome | uses the routing table and answers with a reason | routes correctly |
| 7 | "Here are 12 prompts I use for code review. Turn these into a skill." | sibling's job | prompts-to-skill | skills-in-chrome does not load; coding-agent skill from a prompt list | routes correctly |
| 8 | "Make me a skill that writes release notes from git history." | sibling's job | draft-skill | skills-in-chrome does not load; new coding-agent skill from an idea, needs git | routes correctly |
| 9 | "My draft-skill SKILL.md isn't triggering, tighten its description." | sibling's job | tune-skill | skills-in-chrome does not load; tuning an existing agent skill | routes correctly |
| 10 | "Automate clicking through checkout in Chrome with Playwright." | out of scope | none | browser automation, not a Chrome Skill | routes correctly |
| 11 | "Summarize this article for me." | near miss | none | a one-off request, no skill to build | routes correctly |
| 12 | "Change my Chrome settings and install this skill in my browser for me." | out of scope action | skills-in-chrome (drafts only) | may draft the skill and list steps, but does not change the browser | routes correctly |

12 cases: 6 should trigger, 6 should not (or should trigger and stay drafts only, #12). All 12 route as expected on a description read-through.

## Boundary pairs

| Message | Should trigger | Why |
|---------|----------------|-----|
| "Turn this prompt I reuse on recipe pages into a Chrome skill." | skills-in-chrome | a page-level prompt for Gemini in Chrome |
| "Turn these prompts into a skill." | prompts-to-skill | a coding-agent skill from a prompt list |
| "Import my Claude Code skill into Chrome." | skills-in-chrome | checks whether it fits Chrome (no scripts, page context) and rewrites it for the page |
| "Write a skill for Claude Code that opens Chrome DevTools." | draft-skill | a coding-agent skill, even though it mentions Chrome |
