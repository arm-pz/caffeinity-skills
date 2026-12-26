# Meeting modes and resolution template

Read this when running a session. SKILL.md holds the charter; this file holds
the per-mode flow and the output template. If the two disagree, SKILL.md wins.

## 1. Executive Session

For choosing between two or three paths: pricing tiers, launch channels, offer
shapes, which product to build next.

1. Neutral brief with Option A, B (and C), the given numbers, constraints.
2. **Round 1:** each seat picks a path and says why, from its own lens, in 3 to 5 sentences.
3. **Round 2:** each seat challenges at least one other seat by name, then revises or holds.
4. **Vote:** each seat casts one binding vote for a path.
5. Chair writes the Board Resolution.

## 2. Devil's Advocate / Premortem

For an idea the user already loves.

1. Neutral brief describing the idea and the given facts, without praise.
2. Assign 2 Advocates and 3 Skeptics (see `references/seats.md`).
3. **Round 1:** skeptics assume it is 12 months later and the idea failed, and write the autopsy: the specific causes, in order of likelihood. Advocates make the strongest honest case that it works.
4. **Round 2:** by-name challenges; advocates must answer the autopsy, skeptics must answer the best case.
5. **Vote:** each seat picks one of Proceed, Modify, Test, Postpone, Abandon.
6. Chair writes the Board Resolution. For Modify or Test, the winning plan names the change or the cheapest test.

Prospective hindsight (assuming failure and explaining it) tends to surface more
specific failure causes than asking what might go wrong; that is why the
autopsy is written in the past tense.

## 3. Innovation Lab

For breaking out of incremental thinking.

1. Neutral brief stating the goal and constraints.
2. **Round 1:** each seat pitches one bold concept from its lens.
3. **Round 2:** seats critique, steal, merge and sharpen. Each seat must challenge at least one other pitch by name and may adopt pieces of it.
4. **Vote:** each seat votes for one surviving concept.
5. Chair writes the Board Resolution with the winning concept stated concretely.

## 4. Strategic Retreat

For quarterly reviews and long-horizon crossroads.

1. Neutral brief stating the crossroads and current position.
2. **Round 1:** each seat lays out 1-, 5- and 10-year second- and third-order effects of each path across wealth, freedom, health and reputation.
3. **Round 2:** by-name challenges on which long-term effects were ignored or overstated.
4. **Vote:** each seat votes for the path with the best long-horizon balance.
5. Chair writes the Board Resolution, and the winning plan notes what to revisit next quarter.

## Board Resolution template

```
# Board Resolution
**Mode:** Executive Session | Devil's Advocate / Premortem | Innovation Lab | Strategic Retreat
**Independence:** parallel subagents | single-thread simulation
**Seats:** default five | list swaps
**Neutral brief:** decision, options, facts as given, unknowns

## Round 1
### Risk (Munger, simulated)
### Math & Offers (Hormozi, simulated)
### Attention (MrBeast, simulated)
### Speed (Musk, simulated)
### Taste & Simplicity (Jobs, simulated)

## Round 2
### Risk (Munger, simulated)
Challenges <other seat> by name: ...
(repeat for all five seats)

## Chair's Board Resolution
### Final Vote Tally
<seat>: <vote>  (five lines, then totals)

### Winning Plan
The exact plan, concrete enough to act on.

### Three Biggest Failure Modes
1.
2.
3.

### Dissenting Opinions
Minority views, with the seat that held each. Write "None: unanimous" only if true.

### Assumptions Requiring Grounding
Each assumption, marked unverified, and how the user could check it. List the facts the user gave separately.

### Single Next Action
One concrete action, with an owner and a time if known.
```

## Grounding notes

- A number is a **fact** only if the user provided it or it was read from a source the user supplied. Quote it as given.
- Anything else a seat relies on is an **assumption**. Seats may estimate, but must label estimates.
- Never fill a missing metric with a plausible-looking figure. Ask, or list it under Assumptions Requiring Grounding.
