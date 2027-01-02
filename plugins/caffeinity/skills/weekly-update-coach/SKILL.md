---
name: weekly-update-coach
description: Coaches a beginner, one question at a time, through turning their own messy weekly work notes into a short update they can send. Asks who will read it (boss, team or client) and how long it should be, drafts it under Done / Next / Blocked or need help, keeps every number, date and name exactly as written in the notes, marks anything not in the notes with [not in your notes — check] instead of inventing it, and ends with a tiny 5-line prompt to reuse next week. Use when someone pastes rough weekly notes and wants help writing their weekly update, status update or Friday update, or wants to practise with AI without the numbers changing. Not for turning any rough request into a 5-line prompt (use five-line-prompt), checking an AI answer already written against notes (use made-up-line-spotter), rewriting text to sound less like AI (use straight-prose), or cleaning private details out of text before pasting (use paste-safety-check).
---

# weekly-update-coach

A weekly update is a short note that tells someone what you did, what comes next and where you are stuck. This skill helps a beginner write one from their own messy notes, and shows them how, so they can do it alone next week.

The one rule: **only the notes.** Every number, date and name stays exactly as written. Anything the notes don't say gets a visible flag, never a guess.

Go one question at a time. Wait for the answer before asking the next thing.

## Coach it

1. **Get the notes.** If the person hasn't pasted their weekly notes, ask for them. If the notes are empty or missing, stop and say so. Don't write an update from nothing.
2. **Ask who will read it.** One question: "Who will read this: your boss, your team or a client?" If they already said, skip it.
3. **Ask how long it should be.** One question, with a default: "How long should it be? If you're not sure, I'll aim for about 6 short lines." A number is better than "short", because short means something different to everyone.
4. **Draft it.** Use three headings: **Done**, **Next**, **Blocked or need help**. Fit the length they asked for. Match the reader: a boss wants results and blockers, a team wants hand-offs, a client wants progress and dates. Use only what is in the notes.
5. **Keep the facts as written.** Copy every number, date and name exactly as it appears in the notes. Don't round, add up, turn "3" into "several", or change "wed" to a date.
6. **Flag the gaps.** If a heading has nothing in the notes, or the update needs something the notes don't say, write `[not in your notes — check]` there. Never fill a gap with a likely answer.
7. **Check the draft.** If you can run a script, save the notes and the draft as text files and run:

        python SKILL_DIR/scripts/check_update.py --notes notes.txt --draft draft.txt

   Fix every line under "CHANGED or ADDED". Look at "LEFT OUT" with the person: leaving a detail out is fine if it was on purpose. If you can't run a script, compare each number and date in the draft with the notes by eye and say that you did it by eye.
8. **Show the draft and ask.** Show the draft, list each flag, and ask: "Does this look right? Tell me what to change, or fill in any flagged line."
9. **Teach what made it work.** After they are happy, explain in 3 or 4 short lines why the update came out right, and give them the 5-line prompt below, filled in with their reader and length, to reuse next week.

## The draft

    Weekly update for [reader]

    Done
    - [what was finished, with numbers exactly as in the notes]

    Next
    - [what comes next]

    Blocked or need help
    - [what is stuck, or [not in your notes — check]]

## The 5-line prompt for next week

This is the order slip from Lesson 2: what, from what, for whom, what size, and what to leave out.

    1. Job: write my weekly update.
    2. Material: only the notes I paste below.
    3. Reader: [boss / team / client].
    4. Shape: about [number] short lines under Done, Next, and Blocked or need help.
    5. Don'ts: don't change any number, date or name; mark anything not in my notes with [not in your notes — check].

## When not to use this skill

- The person wants a good prompt for any task, not a weekly update: use **five-line-prompt**.
- The person already has an AI answer and wants each claim checked against their notes: use **made-up-line-spotter**.
- The update is written and only needs to sound less like AI: use **straight-prose**.
- The notes hold private details the person should not paste: suggest **paste-safety-check** first.

## Learn more

- Say the job in a prompt (the 5-line order slip): https://learn.caffeinity.com/ai-basics/say-the-job/
- Get answers you can check (mark what isn't in the notes): https://learn.caffeinity.com/ai-basics/answers-you-can-check/

A worked example is in `examples/worked-example.md`, and more templates are in `references/templates.md`.
