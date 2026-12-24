# 12 Claude Code tips, ready to paste

Boris Cherny created Claude Code. On 23 December 2026 Boris posted [a thread on X](https://x.com/bcherny/status/2135821781680509089) about how they use it now, and it's worth reading in full.

This is my own write-up of it. For each tip you get what to do, something to paste, and the catch I'd want to know first. The catches come from the [Claude Code docs](https://code.claude.com/docs), checked on 24 December 2026. This guide is unofficial and has no link to Anthropic or Boris.

**Only have ten minutes? Do tip 4.** It's one file, and it stops Claude from telling you something works when nobody has tried it.

## 1. Hand over whole projects

Stop running five terminal tabs and switching between them. Give one project a goal, send it work as it comes up, and let it start the threads.

Paste this as your first message in a new project:

```text
Goal: [one line, such as "every page loads in under 2 seconds on a phone"].

Here is the first batch:
1. [task]
2. [task]
3. [task]

Start on all of them. Only stop me for decisions that change what users see,
cost money, or can't be undone.
```

**The catch:** a project uses up your plan faster than a single session. It's also still rolling out on Pro, Max and Ultra, so you may see a waitlist. ([docs](https://code.claude.com/docs/en/claude-projects))

## 2. Let it run in the cloud

A cloud session keeps going after you close your laptop. From your terminal, inside the repo:

```bash
claude --cloud "Fix the login bug described in issue 42 and open a draft PR"
```

**The catch:** it's a different computer. It has your repo and not your laptop's setup, so anything you installed by hand has to go in the cloud environment's setup script. ([docs](https://code.claude.com/docs/en/claude-code-on-the-web))

## 3. Stop clicking yes

In auto mode a second model reviews what Claude is about to do and blocks what looks risky. You stop approving commands one by one. It's now the starting mode in new versions of the terminal app and VS Code. In older ones, press `Shift+Tab` until you reach it.

**The catch:** if you type "don't push" in the chat, Claude can lose that line when a long conversation gets compacted. Put anything that really matters in a rule. This goes in `.claude/settings.json`:

```json
{
  "permissions": {
    "deny": ["Bash(git push *)"]
  }
}
```

A rule matches the command as it's written, so a push typed another way can get past it. Protect your main branch on GitHub too. ([docs](https://code.claude.com/docs/en/permission-modes))

## 4. Make it check its own work

Boris says this "might be the one tip that is still as relevant today as it was a year ago."

Claude can write the code for a Pay button, run the tests, say "done", and never notice that the cookie banner covers the button on a phone. You fix that by telling it to open the page and press the button.

Save this as `.claude/skills/verify/SKILL.md` and change the parts in brackets:

```markdown
---
name: verify
description: Check a change by running the app and using it the way a customer would. Use before saying a change is done and before every commit. Not for changes to docs or tests alone.
---

Before you say done:

1. Start the app with `[npm run dev]` and wait until it answers at [http://localhost:3000].
2. Open the page you changed on a phone screen, 390 pixels wide. Then open it on a desktop screen.
3. Do what a customer does there, start to finish. [For a shop: add an item, open checkout, press Pay with a test card.] Never use a real card or a live account.
4. Try to break it. Press the button twice, leave a field empty, go back halfway.
5. Say what you did and what you saw, with a screenshot. If a step failed, say "not done", fix the cause and start again from step 2.

If you can't open the app, say so. Don't call the change done.
```

Claude needs a browser for this. The [Chrome extension](https://code.claude.com/docs/en/chrome) works (start with `claude --chrome`), and so does Playwright if your repo already has it.

No page to open? Swap steps 2 and 3:

- **API:** call the endpoint with a good request, a bad one and one with no login. Show all three answers.
- **Command line tool:** run the built version, not the source. Try an empty input and a huge one.
- **Data job:** run it on a small copy. Compare the row counts before and after, then open five rows and read them.

**The catch, and it's a good one:** the name matters. If a skill called `verify` is in your repo when a session starts, Claude is told to run it before each commit, apart from changes to docs or tests. Call it `check-my-app` and you lose that. You need version 2.1.286 or later. ([docs](https://code.claude.com/docs/en/skills))

## 5. Put the chores on a schedule

Dead code, flaky tests and old docs never feel urgent, so they never get done. Type this in Claude Code:

```text
/schedule every Monday at 9:07am, find code nothing uses any more, remove it,
run the tests, and open one draft PR with a plain list of what went and how you
know it was unused
```

**The catch:** the docs now call these scheduled tasks, and some menus still say routines. They run at most once an hour, and anything they do on GitHub or Slack shows up under your name. Ask for a draft PR so you see it first. ([docs](https://code.claude.com/docs/en/routines))

## 6. Say what you want and skip the how

Write it the way you'd ask a good colleague. Say what finished looks like and leave the steps out.

Instead of:

```text
Open checkout.js, find the function that adds up the total, add a console.log,
run it, then tell me what it prints so I can decide what to change.
```

Try:

```text
Some customers get a total that's off by a few cents. Find out why, fix the cause,
and add a test that would have caught it.
```

**The catch:** short doesn't mean vague. Leave out the steps, but keep the limits it can't guess, like "don't change the public API".

## 7. Plug in your tools

When Claude makes a bad call, ask what it couldn't see. It was often in your issue tracker, your logs or a chat thread. To connect a tool:

```bash
claude mcp add --transport http notion https://mcp.notion.com/mcp
```

Then type `/mcp` in a session to sign in.

**The catch:** in a project, cloud threads don't read your repo's `.mcp.json`. They use the connectors on your claude.ai account, so add the tool there as well. ([docs](https://code.claude.com/docs/en/mcp))

## 8. Write your rules down in the repo

Boris keeps three files: `docs/PRODUCT.md`, `docs/DESIGN.md` and `docs/SECURITY.md`. Here's a short version of each to fill in.

```markdown
# PRODUCT.md
Who it's for: [one kind of person, in one line]
What they come to do: [the one job]
We always: [such as "show the full price before checkout"]
We never: [such as "ask for an account before someone can buy"]
```

```markdown
# DESIGN.md
It should feel: [three plain words]
Copy this screen when unsure: [path to your best page]
Every button: [shape, size, how it's worded]
We never: [such as "use a pop-up for an error"]
```

```markdown
# SECURITY.md
What we protect: [such as "customer addresses and order history"]
Who might try to get it: [such as "someone with a normal account who edits the URL"]
Always check: [such as "the order belongs to the person asking for it"]
Not a worry here: [such as "the marketing pages are public, so don't lock them down"]
```

That last line in SECURITY.md is there because Claude can be too careful when nobody has told it what's safe.

**The catch:** Claude won't read these at the start of a session just because they exist. Add these lines to your `CLAUDE.md`:

```markdown
@docs/PRODUCT.md
@docs/DESIGN.md
@docs/SECURITY.md
```

Keep the files short, because they're loaded every time. ([docs](https://code.claude.com/docs/en/memory))

## 9. Let it review the code

Before you open a pull request:

```text
/code-review medium
```

Add `--fix` if you want it to repair what it finds. `low` reports only what it's most sure of, and higher levels look wider.

**The catch:** `/code-review` works on any plan. The version that reviews every pull request on GitHub by itself is for Team and Enterprise. A clean review also doesn't mean the app works, because a review reads the code and tip 4 runs it. ([docs](https://code.claude.com/docs/en/code-review-local))

## 10. Give it a number to hit

"Make it faster" has no finish line. This does:

```text
The product page takes [2.4 seconds] to load on a phone. Get it under [1 second].
Measure first, change one thing at a time, measure again, and keep going until you
hit it. Show me the before and after for each change.
```

**The catch:** say how to measure it, or you may get a number from a fast laptop with everything already cached.

## 11. Ask for a picture of the code

When you open a codebase you don't know, ask for something to look at:

```text
Make an interactive page that shows what happens when a customer presses Pay, from
the button to the database. Let me click each step to see the file it lives in.
Mark the parts you're not sure about.
```

**The catch:** the page is private until you share it. Look at what it shows about your system before you make a public link. ([docs](https://code.claude.com/docs/en/artifacts))

## 12. Ask for what looks too hard

Take the thing you were about to ask for and make it one size bigger:

| You were going to ask | Ask this |
| --- | --- |
| Fix this failing test | Fix every failing test, and tell me what they had in common |
| Fix this bug | Read this month's bug reports, group them, and fix the biggest group |
| Write this function | Build the feature, and stop only for the decisions you can't undo |

**The catch:** a bigger job needs a better check. Set up tip 4 before you try this one.

## Do these three first

1. Add the `verify` file from tip 4 and change the brackets.
2. Put one chore on a schedule with tip 5.
3. Take the next thing you ask for and make it one size bigger.

Something in here wrong or out of date? Tell me and I'll fix it.

---

Source: [Boris Cherny's thread on X](https://x.com/bcherny/status/2135821781680509089), 23 December 2026. The explanations, prompts and files here are mine, and you can use the files under the MIT license.
