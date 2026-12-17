# Worked example

Read this before writing variants. It was produced by following the skill on
17 Dec 2026. The checker output below is real output from
`scripts/hook_check.py`. The judgement scores are one reviewer's reading.

## Request

> Write hooks for my X thread about planning your week on Sunday night. It's
> for freelancers who keep losing Mondays to client chaos. The thread gives a
> 20-minute Sunday routine.

- Payoff: a 20-minute Sunday-night routine that protects Monday.
- Reader: freelancers whose Mondays get eaten by client requests.
- Platform: X.
- Facts: only "20-minute", which comes from the thread itself.

## Variants and scorecard

| # | Hook | Mirror | Half-guess | Surprise | Exact numbers | One breath | Checks passed |
|---|------|--------|------------|----------|---------------|------------|---------------|
| 1 | Most freelancers waste their Mondays. Here's how to plan your week. | no | no (gives away the topic) | no | n/a | yes | 1/4 |
| 2 | If your Monday is gone before you've opened your own work, your Sunday night is the fix. Here's the 20-minute routine: | yes | yes | yes (Sunday night, not Monday, is the fix) | yes (20) | yes | 5/5 |
| 3 | Sunday night planning changed everything for me. | no | no (too vague) | no | n/a | yes | 1/4 |
| 4 | Freelancers: spend 20 minutes on Sunday night and your Monday stays yours. Here's how: | yes | no (gives away the method) | no | yes | yes | 3/5 |
| 5 | The freelancers who own their Mondays do one thing on Sunday night. | yes | yes | yes | n/a | yes | 5/5 |
| 6 | Stop letting clients run your week. | no | no (too vague) | no | n/a | yes | 2/4 |
| 7 | You planned Monday. Then a client messaged at 9:04 and the plan was gone. | yes | yes | yes (9:04) | slot: needs a real or clearly illustrative time | yes | 4/5 |
| 8 | A simple productivity methodology for optimizing freelance weekly planning. | no | no | no | n/a | no (long words) | 0/4 |
| 9 | Why do your Mondays disappear? Because Sunday never happened. | yes | yes | yes | n/a | yes | 5/5 |
| 10 | I used to lose every Monday until I tried this. | partly | yes | no | n/a | yes | 2/4 |

The Pass column counts only checks that apply. "n/a" for exact numbers means
the hook uses no number.

## Checker output (checks 4 and 5)

```
$ python3 scripts/hook_check.py check hooks.txt
#1 Most freelancers waste their Mondays. Here's how to plan your week.
   words 11 | chars 67 | grade 1.6 (estimate)
   FLAG long words: freelancers
#2 If your Monday is gone before you've opened your own work, your Sunday night is the fix. Here's the 20-minute routine:
   words 22 | chars 118 | grade 3.7 (estimate)
   FLAG round numbers: 20-minute (use the real exact figure if you have one)
#3 Sunday night planning changed everything for me.
   words 7 | chars 48 | grade 7.4 (estimate)
   FLAG grade 7.4 above 6 (estimate)
   FLAG long words: everything
#4 Freelancers: spend 20 minutes on Sunday night and your Monday stays yours. Here's how:
   words 14 | chars 86 | grade 3.3 (estimate)
   FLAG long words: Freelancers
   FLAG round numbers: 20 minutes (use the real exact figure if you have one)
#5 The freelancers who own their Mondays do one thing on Sunday night.
   words 12 | chars 67 | grade 4.8 (estimate)
   FLAG long words: freelancers
#6 Stop letting clients run your week.
   words 6 | chars 35 | grade 0.5 (estimate)
   no mechanical flags
#7 You planned Monday. Then a client messaged at 9:04 and the plan was gone.
   words 15 | chars 73 | grade 0.6 (estimate)
   no mechanical flags
#8 A simple productivity methodology for optimizing freelance weekly planning.
   words 9 | chars 75 | grade 19.4 (estimate)
   FLAG grade 19.4 above 6 (estimate)
   FLAG long words: methodology, optimizing, productivity
#9 Why do your Mondays disappear? Because Sunday never happened.
   words 9 | chars 61 | grade 7.1 (estimate)
   FLAG grade 7.1 above 6 (estimate)
   FLAG long words: disappear
#10 I used to lose every Monday until I tried this.
   words 10 | chars 47 | grade 4.8 (estimate)
   FLAG long words: every

Judge by hand:
  - Mirror: does it show who the reader is or a moment from their life?
  - Half-guess: can a reader guess the direction but not the answer?
  - Surprise: is there exactly one detail the reader would not predict?
```

Notes on reading the output:

- "Freelancers" is flagged as a long word because the syllable estimate counts
  three. It is the reader's own label, so keeping it is fine. Flags are hints.
- "20-minute" is flagged as a round number. Here it is the routine's real
  length, taken from the thread, so it stays. The flag only asks you to check.
- #7's "9:04" is not a figure about results, but it is a detail. If the user
  did not live that moment, rewrite it without the time ("Then a client
  messaged and the plan was gone.") so it does not read as a real story.

## Result

```
Pick: #2 "If your Monday is gone before you've opened your own work, your Sunday night is the fix. Here's the 20-minute routine:"
Why: speaks to the freelancer's own Monday, points at Sunday night without giving the routine away, and uses the thread's real 20 minutes.
Runner-up: #9 "Why do your Mondays disappear? Because Sunday never happened."
Half-guess test: simulated (no readers available)
Slots to fill: none
```

#5 and #9 also pass all five on this reading. #2 wins because it names the
reader's moment most concretely and ties straight to the payoff.
