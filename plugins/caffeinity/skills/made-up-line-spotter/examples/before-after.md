# Worked example: a weekly update checked against the notes

Made-up shop and week, written for this example.

## Before

The user pastes an AI-written update and the notes it came from (see `answer.txt` and `notes.txt`).

**AI answer**

```
Here's your update:
- The export bug was fixed on Tuesday.
- We closed 12 support tickets this week.
- The new checkout page went live on Thursday.
- Customers have been pleased with the faster checkout.
- The team spent two days planning the spring sale.
- Next week we will start on the returns page.
- The export bug has been fixed, so reports are back to normal.
```

**Notes**

```
Mon: standup. Export bug still open, Sam looking at it.
Tue: export bug fixed by Sam. Closed 9 support tickets.
Wed: planning meeting for the spring sale, half a day.
Thu: new checkout page went live. Two customers wrote in about a slow login.
Fri: started sketching the returns page.
```

## Helper hint (optional)

```
$ python scripts/spot_lines.py --answer examples/answer.txt --notes examples/notes.txt
```

The helper lists candidate note lines by shared words. It gives no marks. For example, it points the "12 support tickets" claim at the note that says 9, and hints that 12 is not in that note.

## After

```
Made-up line check

1. "The export bug was fixed on Tuesday."
   Mark: in the notes
   Notes say: "Tue: export bug fixed by Sam."

2. "We closed 12 support tickets this week."
   Mark: contradicts the notes
   Answer says: "We closed 12 support tickets this week."
   Notes say: "Tue: export bug fixed by Sam. Closed 9 support tickets."

3. "The new checkout page went live on Thursday."
   Mark: in the notes
   Notes say: "Thu: new checkout page went live."

4. "Customers have been pleased with the faster checkout."
   Mark: not in the notes
   Notes say: nothing about this (Thursday only mentions two customers writing in about a slow login)

5. "The team spent two days planning the spring sale."
   Mark: contradicts the notes
   Answer says: "The team spent two days planning the spring sale."
   Notes say: "Wed: planning meeting for the spring sale, half a day."

6. "Next week we will start on the returns page."
   Mark: not in the notes
   Notes say: "Fri: started sketching the returns page." (the notes say sketching has started, not what happens next week)

7. "The export bug has been fixed"
   Mark: in the notes
   Notes say: "Tue: export bug fixed by Sam."

8. "so reports are back to normal."
   Mark: not in the notes
   Notes say: nothing about reports

Check by hand, most important first
1. The answer says 12 support tickets; the notes say 9. Which number is right?
2. The answer says two days of planning; the notes say half a day. Which is right?
3. Did any customer say they were pleased with the faster checkout? The notes don't say.
4. Are reports back to normal since the export fix? The notes don't say.
5. Will the returns page start next week? Friday only says sketching started.
6. Claim 7 says the export bug "has been fixed" with no day. The notes give Tuesday. Fine to keep, but add the day if the reader needs it.

Tally: 3 in the notes, 3 not in the notes, 2 contradict the notes (out of 8 claims).

"Not in the notes" means your notes don't say it, not that it is false.
```

Note how the last line of the answer, "The export bug has been fixed, so reports are back to normal.", became two claims (7 and 8): the fix is in the notes, but "reports are back to normal" is not.
