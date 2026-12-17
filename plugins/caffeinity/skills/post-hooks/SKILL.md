---
name: post-hooks
description: >-
  Use when someone wants the opening line of a post, thread, LinkedIn post or
  newsletter intro written or improved: "write a hook for my post", "give me 10
  hooks for this thread", "my posts get no impressions, fix the first line",
  "make this opening scroll-stopping", "score this hook", even if they never say
  "hook". Writes about 10 hook variants, scores each on five checks drawn from
  attention research (mirror the reader, let them half-guess, one surprise,
  exact numbers, readable in one breath), and picks the one that passes all
  five, with a scorecard. Never invents numbers or stories, and never posts.
  Not for whole posts, threads or content packs (use platform-content or
  x-client-calendar), X posts for repo stars (use x-growth-post), sales and ad
  headlines (use sales-copy), or general editing (use wordsmith).
version: 0.1.0
---

# post-hooks

A hook gets about a second. Eye-tracking research says readers take in only the
first lines and then skim, so every word in the first line has to earn its
place. This skill spends its effort there: it writes many opening lines, scores
each against five checks, and returns the one that passes all of them.

The five checks come from George Writes ([@georgewritess](https://x.com/georgewritess)),
in the X Article [Learn how to write scientifically addictive hooks in the next 7 minutes](https://x.com/georgewritess/status/2119450461300302195)
(article [2119025103694446592](https://x.com/i/article/2119025103694446592)).
This skill restates his method in its own words. Unofficial; not affiliated
with the author.

Helper: `python3 scripts/hook_check.py check "<hook>"` (Python 3.9+, standard
library only). It measures what a script can measure and marks the rest for
you to judge. Open `references/five-checks.md` when you score a variant or a
check is unclear. Open `references/examples.md` before writing variants, to see
the output shape and how weak lines get fixed. Open `references/source-notes.md`
only if someone asks where a claim or number comes from.

## Ground rules

- **The hook is the deliverable.** Return hook variants and a pick. Do not write the body of the post unless the user asks for it, and then hand that to the sibling that owns whole posts.
- **Truth first.** A number, result, credential or story in a hook must come from the user or the post. If a sharper hook needs a fact you do not have, write a labelled slot such as `[your real number]` and ask. Never round a real number to make it sharper, and never make one up.
- **The body must pay it off.** A hook may only promise what the post delivers. Curiosity the post never answers is clickbait, not a hook.
- **Reader, not topic.** Most people stop for themselves, not for the subject. Aim each variant at who the reader is or a moment they have lived.
- **Plain words.** Short, common words, one idea, readable aloud in one breath.
- **Drafts only.** Never post, schedule or reply anywhere.

## Inputs

Get these from the message, the draft post, or one short question:

1. **The post**: the draft, outline or topic, so you know what the hook must pay off.
2. **The reader**: who it is for, in their own situation ("solo founders who shipped twice and stalled"). If unknown, infer it from the post and say what you assumed.
3. **Platform**: X, LinkedIn, newsletter or other. It sets length and tone.
4. **Facts you may use**: real numbers, results or stories the user can stand behind.

If the post or topic is missing, ask once for it. Do not ask for the rest if you can reasonably infer it.

## Procedure

1. **Find the payoff.** Write one line: what the reader gets by reading on. Every hook must point at it.
2. **Write about 10 variants.** Vary the angle, not just the words: the reader's identity, a moment from their life, a half-guessed answer, a surprise detail, an exact number, a contrarian turn, a mistake confessed. Keep the user's voice.
3. **Score each variant on the five checks** (details in `references/five-checks.md`):
   1. **Mirror the reader.** Does it show who the reader is or a specific moment from their life, rather than talking about the topic in general?
   2. **Let them half-guess.** Can a reader guess roughly where it is going, but not the answer? Too vague (no guess possible) and too revealing (the ending is given away) both fail.
   3. **One surprise.** Is there exactly one detail the reader would not predict, with everything else kept simple so it stands out?
   4. **Exact numbers.** If it uses a number, is it the real, precise one rather than a round estimate? No number is fine; an invented one is not.
   5. **One breath.** Is it short and simple enough to read aloud in one breath and understand on the first read?
4. **Run the checker** on every variant: `python3 scripts/hook_check.py check hooks.txt`, one hook per line. Use its word count, long words, reading grade and round-number flags for checks 4 and 5. Its grade is an estimate from syllable counts, not the Hemingway Editor's score. Checks 1 to 3 are judgement; the script lists them as questions, it does not answer them.
5. **The half-guess test.** When readers are available, the source suggests showing the hook to three people and asking what they think the post says. All three right means it gives away too much; none able to guess means add one piece of context. With no readers, play the three readers yourself and say the test was simulated.
6. **Fix or drop.** Rewrite failing variants once or twice against the failed check. Drop any that need an untrue claim.
7. **Pick.** Choose the variant that passes all five. If none does, pick the closest, say which check it misses and why.
8. **Report** in the shape below.

## Output shape

```
Payoff: <one line>
Reader: <who, and whether assumed>
Platform: <platform>

| # | Hook | Mirror | Half-guess | Surprise | Exact numbers | One breath | Pass |
|---|------|--------|------------|----------|---------------|------------|------|
| 1 | ...  | yes    | yes        | no       | n/a           | yes        | 3/4  |

Pick: #<n> "<hook>"
Why: <which checks it passes, in one or two lines>
Runner-up: #<n> "<hook>"
Half-guess test: <3 readers / simulated>
Slots to fill: <labelled slots, or none>
```

When the user gives an existing hook to score or fix, score it first, name the checks it misses, then write the variants.

## Checklist before sending

- About 10 variants, with real variety in angle.
- Every number, result and story came from the user or the post, or is a labelled slot.
- The pick promises only what the post delivers.
- The checker was run, and its grade is described as an estimate.
- The scorecard shows all five checks for each variant.
- Nothing was posted.
