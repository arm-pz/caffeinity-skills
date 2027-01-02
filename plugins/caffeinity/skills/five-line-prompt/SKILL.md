---
name: five-line-prompt
description: "Turns a beginner's rough typed request like \"write something about our sale\" into one ready-to-paste prompt using the five lines from learn.caffeinity.com Lesson 2: Job (what to make), Material (what to work from), Reader (who it is for), Shape with a number (3 bullet points, under 100 words), and Don'ts (what to avoid). Keeps what the request already says, asks only for missing lines one short question at a time with an example answer, never invents facts, and writes [fill in] for skipped lines. Use when a beginner asks how to write a good prompt, what a prompt should include, or why a chat app gave a vague answer. Not for a spoken ramble or voice transcript with corrections (use voice-to-brief), checking an answer against notes (use made-up-line-spotter), checking text before pasting (use paste-safety-check), coaching a weekly update (use weekly-update-coach), or writing skill files (use draft-skill)."
---

# five-line-prompt

A chat app answers a request exactly as it was typed. If the request leaves things out, the app quietly decides them itself: who the text is for, how long it is, what to leave out. This skill helps a beginner take those decisions back by writing the request as five lines, like an order slip for a waiter. It builds the prompt and stops. It does not do the job the prompt asks for.

Based on Lesson 2, "Say the job in a prompt": https://learn.caffeinity.com/ai-basics/say-the-job/

## The five lines

| Line | Plain question | Example answer |
| --- | --- | --- |
| 1. Job | What should it make? Start with a doing word. | Write a short email about our sale. |
| 2. Material | What should it work from? | The sale notes I paste below. |
| 3. Reader | Who will read it, and what will they do next? | Our regular customers, so they visit this weekend. |
| 4. Shape | How long, or how many parts? Put a number here. | 3 short paragraphs, under 100 words. |
| 5. Don'ts | What should it leave out or keep exactly? | Don't add discounts that aren't in my notes. |

More examples are in `references/five-lines.md`.

## Steps

1. **Read the rough request.** Keep the user's own words. If they only ask how to write a good prompt and give no request, ask once: "What do you want to ask for? Type it the way you normally would."
2. **Map it onto the five lines.** For each line, write what the request already says, in the user's words. Mark a line **missing** if the request does not say it. Mark it **unclear** if it could mean two different things. Do not guess a line from context.
3. **Show the slip so far.** Show all five lines, with "missing" where needed, so the user sees what the app would otherwise decide for them.
4. **Ask only for missing or unclear lines, one at a time.** Ask in the order above. Each question is one short sentence plus one plain example answer. Accept "skip" or "I don't know". Never ask about a line the request already answers. If the user answers two lines at once, keep both.
5. **Never invent the user's facts.** Do not add dates, prices, names, numbers or readers the user did not give. If the user skips a line, put `[fill in]` on that line, or `[fill in: a number, e.g. under 100 words]` for Shape. You may suggest an example in the question, but only put it on the slip if the user agrees to it.
6. **Return one ready-to-paste prompt** in the template below, inside one code block. Under it, add at most two short lines: which lines came from the user, and which say `[fill in]`. Then stop. Do not run the prompt unless the user asks you to.
7. **Optional check.** If you can run Python, save the prompt to a file and run `python SKILL_DIR/scripts/check_five_lines.py prompt.txt`. It checks that all five labels are there and that Shape has a number or a `[fill in]`. It reads labels only; it cannot tell whether the content is right.

## Output template

```
Job: <what to make>
Material: <what to work from>
Reader: <who it is for>
Shape: <length or parts, with a number>
Don'ts: <what to avoid or keep exactly>
```

If there is material to paste, add one line under the block: "Paste your material under this prompt."

## When not to use this skill

- **A spoken ramble or voice transcript**, with "no, I mean" corrections or "this" pointing at a screen: use **voice-to-brief**. It cleans up what was said into one prompt and keeps every number. five-line-prompt is for a short typed request with parts left out, and it walks the beginner through each missing line.
- **Checking whether an answer matches the notes**: use **made-up-line-spotter**.
- **Checking text before pasting it into a chat app**: use **paste-safety-check**.
- **Turning weekly notes into a weekly update, step by step**: use **weekly-update-coach**.
- **Writing a reusable agent skill file**: use **draft-skill**. A prompt is used once; a skill is saved instructions.

## Rules

- Plain words only. Say "chat app", not technical terms.
- One question at a time. Never send a list of questions.
- Keep the user's numbers and names exactly as written.
- A line marked `[fill in]` is honest; a guessed line is not.
