# Worked example: messy weekly notes to a short update

## Before: the notes

The notes are in `weekly-notes.txt`:

```
mon - kickoff call w/ Priya re: new booking page
tues fixed login bug, 3 customers had reported it
wed wrote 12 help articles (target was 10)
thurs demo for Acme, went ok, they want pricing by 18 Dec
fri - waiting on design for booking page, blocked since wed
also: 2 support tickets still open
next wk: finish booking page copy, send Acme pricing
```

## The coaching, one question at a time

1. Coach: "Who will read this: your boss, your team or a client?"
   Person: "My manager."
2. Coach: "How long should it be? If you're not sure, I'll aim for about 6 short lines."
   Person: "Short, maybe 8 lines."
3. Coach shows the draft below and asks: "Does this look right? Tell me what to change, or fill in any flagged line."

## After: the draft (`update-good.txt`)

```
Weekly update for my manager

Done
- Kickoff call with Priya about the new booking page
- Fixed the login bug that 3 customers had reported
- Wrote 12 help articles (target was 10)
- Demo for Acme; they want pricing by 18 Dec

Next
- Finish the booking page copy
- Send Acme pricing

Blocked or need help
- Waiting on design for the booking page, blocked since wed
- 2 support tickets still open
```

Check:

```
$ python scripts/check_update.py --notes examples/weekly-notes.txt --draft examples/update-good.txt
PASS  weekly update check
  OK    every number and date in the draft is in the notes
  The check reads numbers and dates only. Read the names and the meaning yourself.
```

## What a bad draft looks like (`update-changed-numbers.txt`)

This draft changed "3 customers" to "5", moved "18 Dec" to "20 Dec", dropped the target of 10 and the 2 open tickets, and added a launch party for 15 people that is not in the notes (flagged).

```
$ python scripts/check_update.py --notes examples/weekly-notes.txt --draft examples/update-changed-numbers.txt
FAIL  weekly update check
  CHANGED or ADDED (in the draft, not in the notes):
    - 5 on draft line 5  (the notes have 3, which is missing from the draft)
    - 20 Dec on draft line 7  (the notes have 18 Dec, which is missing from the draft)
  FLAGGED (marked [not in your notes], so the reader can see it):
    - 15 on draft line 12
  LEFT OUT (in the notes, not in the draft; fine if you left it out on purpose):
    - 3 on notes line 2
    - 10 on notes line 3
    - 18 Dec on notes line 4
    - 2 on notes line 6
  The check reads numbers and dates only. Read the names and the meaning yourself.
```

## What made it work (said at the end)

- You said who reads it and how long it should be, so the AI didn't have to guess.
- Every number and date was copied from your notes, not rewritten.
- The launch party line was flagged instead of slipped in, so you could catch it.

Next week, paste your notes under this:

```
1. Job: write my weekly update.
2. Material: only the notes I paste below.
3. Reader: my manager.
4. Shape: about 8 short lines under Done, Next, and Blocked or need help.
5. Don'ts: don't change any number, date or name; mark anything not in my notes with [not in your notes — check].
```
