---
name: cut-trial-variants
description: Turn one source video or list video into 3-5 genuinely distinct Instagram trial reel variants with an overlap budget, unique captions, a spaced posting schedule, and a 48-hour scorecard. Use whenever the user says turn this into trial reels, make versions that will not get flagged as duplicates, test one video five ways, or plan trial cut order and captions, even if they never say trial reels. Not for posting to Instagram (publishing tool), clipping long videos (clipping skill), general editing, or diagnosing why a reel flopped (analytics).
---

# cut-trial-variants

## Boundary

Owns: one source video -> distinct trial cuts, captions, schedule, winner selection.
Stops: shooting, general editing, publishing. Hand publishing to a posting tool with the finished cuts, captions, and schedule as the payload. Hand long-video clipping to a clipping skill. Hand flop diagnosis to analytics, except comparing this skill's own variants at 48 hours.

## Workflow

1. Inventory the source. List usable segments with start/end seconds, hooks filmed, cutaways, and list items. If only one hook and no spare takes exist, say so before promising 5 variants; 3 honest variants beat 5 near-duplicates.
2. Plan variants before rendering. Each variant gets a different opening item or hook, a different body order, and swapped cutaways. A new hook over an identical body is not a variant, because duplicate detection appears to scan beyond the opening.
3. Budget overlap. Run `scripts/overlap_check.py` on the segment plan. Target under 30 percent shared seconds between any pair and under 9 shared seconds in a 30-second cut. These are heuristics, not Instagram-published thresholds; label them as such in the report. Read `references/rules.md` when justifying any rule to the user.
4. Write unique captions. Rewrite the whole caption per cut, not one word. Keep the promise aligned with that cut's opening item.
5. Schedule safely. Default maximum 5 trial reels per day unless the user provides evidence their account cap is higher. Never recommend 30 per day. Space variants at least 3 hours apart, strongest and most distinct cut first.
6. Render or spec. If a renderer is available (ffmpeg, Remotion, Palmier Pro), render 9:16 cuts, preferring under 30 seconds. If none is available, deliver a timecoded edit spec per cut and label rendering unverified.
7. Score at 48 hours. Record views, shares, saves, follows, and any in-app duplicate notice per cut in the scorecard. Declare a winner only on a clear margin; otherwise report inconclusive. Retest a winner no sooner than 60 days, as a fresh cut, not a re-upload.

## Guardrails

- Never guarantee reach, a pass rate, or that a cut will not be flagged.
- Warn that breaching an account-specific daily cap can reportedly block trial reels for 30 days.
- Do not reuse another creator's footage, captions, or audio fingerprint tricks to evade detection. Variants must be the user's own material, meaningfully re-edited.
- Report which checks ran, which were only written, and what was not verified.

## Output

A folder per source video containing: variant plan, rendered cuts or edit specs, one caption file per cut, posting schedule, overlap report, and a blank 48-hour scorecard.
