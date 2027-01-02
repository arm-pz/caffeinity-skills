# Templates

## Questions to ask, one at a time

1. "Please paste your weekly notes." (Only if they haven't yet. If there are no notes, stop and say so.)
2. "Who will read this: your boss, your team or a client?"
3. "How long should it be? If you're not sure, I'll aim for about 6 short lines."
4. After the draft: "Does this look right? Tell me what to change, or fill in any flagged line."

Skip a question if the person already answered it.

## Fitting the reader

| Reader | Lead with | Keep light |
| --- | --- | --- |
| Boss or manager | What got done, with the numbers from the notes, and anything blocked | Small day-to-day details |
| Team | What is finished, what is handed to whom, what is stuck | Background they already know |
| Client | Progress, dates promised, what you need from them | Internal problems that don't affect them |

Only use what the notes say. If the notes don't say who something was handed to, flag it.

## Draft shape

```
Weekly update for [reader]

Done
- ...

Next
- ...

Blocked or need help
- ...
```

If a heading has nothing in the notes, write `[not in your notes — check]` under it.

## The flag

Use exactly: `[not in your notes — check]`

The checker treats a number on a line with "[not in your notes" as flagged, so the reader can see it.

## The 5-line prompt for next week

```
1. Job: write my weekly update.
2. Material: only the notes I paste below.
3. Reader: [boss / team / client].
4. Shape: about [number] short lines under Done, Next, and Blocked or need help.
5. Don'ts: don't change any number, date or name; mark anything not in my notes with [not in your notes — check].
```

The five lines follow Lesson 2, Say the job: https://learn.caffeinity.com/ai-basics/say-the-job/
The flag follows Lesson 3, Get answers you can check: https://learn.caffeinity.com/ai-basics/answers-you-can-check/

## Checker limits

`scripts/check_update.py` reads numbers and dates only. It cannot see a changed name, a changed meaning, or a made-up sentence with no numbers in it. Always read the draft against the notes yourself too.
