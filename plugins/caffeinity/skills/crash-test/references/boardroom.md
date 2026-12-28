# Boardroom track

Open this file when `SKILL.md` routes a request to Boardroom. The four-role panel and plan-debate do not use these rules.

Boardroom is a five-seat strategic meeting. Seats speak from fixed lenses, argue for two rounds, vote, and the chair writes a Board Resolution. The user still decides. A tally is a filter, not an oracle.

## Neutral-framing check

Run this before Round 1. A prompt that already picks a winner trains every seat to agree.

Fail the check when the user asks the room to justify a conclusion they already hold, hides the alternative, or omits the numbers that would make the choice real.

Rewrite into balanced options. Keep the user's facts. Do not invent salary, runway, prices, or conversion rates. If a needed number is missing, ask for it once, then proceed with the gap marked as unknown.

| Leading prompt | Neutral rewrite |
|---|---|
| "Tell me why I should quit to build X." | "Executive session: Option A is stay in the current role and build X on nights for six months. Option B is leave now with the stated runway. Use only the numbers I provide." |
| "This idea is great. Help me launch it." | "Devil's advocate: assume this idea has already failed twelve months from now. What killed it, and should we Proceed, Modify, Test, Postpone, or Abandon?" |
| "Which of these is the obvious winner?" | "Executive session: compare the listed paths on the same constraints. No path is preferred in the brief." |

If the user refuses the rewrite, run the meeting anyway and record **Framing: user declined neutral rewrite** in the resolution.

## Charter

Give every seat the same charter, word for word:

- Truth over harmony. Do not flatter the user, rubber-stamp the framing, or agree to keep the peace.
- Speak in 3–5 tight sentences per round. Cut throat-clearing.
- In Round 2, challenge at least one other seat's reasoning **by seat name** before revising a position or casting a vote.
- Stop after two rounds. A third round is allowed only if the user asks, and the chair must say the extra round is outside the default cap.
- Mark guesses as assumptions. Never invent metrics, quotes, customers, or sources.
- These seats are simulated strategic lenses. They are not real people, and they do not speak for anyone.

The chair does not sit as a sixth advocate. The chair frames, enforces the charter, tallies the vote, and writes the resolution.

## Meeting modes

Pick exactly one mode. If the user names it, use that name. Otherwise:

| Mode | Use when |
|---|---|
| Executive Session | Choosing among two or three concrete paths |
| Devil's Advocate / Premortem | Stress-testing an idea the user already likes |
| Innovation Lab | The current options feel incremental |
| Strategic Retreat | A quarterly or multi-year crossroads |

### Executive Session

For a choice among two or three concrete paths: pricing, a hire, a launch, a migration, a deal.

1. Neutral-framing check. State Option A / B / C with constraints and numbers.
2. **Round 1.** Each seat gives an independent position: which path, and why, from its lens. Seats do not see each other yet.
3. **Round 2.** Each seat reads the other four positions, challenges at least one named seat, then revises or holds.
4. **Vote.** Each seat casts one binding vote for a path.
5. Chair writes the Board Resolution.

### Devil's Advocate / Premortem

For an idea the user already loves. Split the five seats: **2 Advocates** and **3 Skeptics**. Default split: Math and Attention advocate; Risk, Speed, and Taste skeptize. If the user swapped seats, keep two advocates and three skeptics, and name who sits where.

Use prospective hindsight. Instruct the room that the idea has already failed twelve months from now. The job is the autopsy, not a list of vague worries.

1. Neutral-framing check. Restate the idea without the user's enthusiasm.
2. **Round 1.** Advocates write the strongest case that the idea still works. Skeptics write the failure autopsy: the trigger, the missed signal, and the cost.
3. **Round 2.** Each seat challenges at least one named seat. Advocates must answer a specific autopsy finding. Skeptics must say whether a proposed fix actually closes the failure.
4. **Vote.** Each seat votes one of: **Proceed**, **Modify**, **Test**, **Postpone**, **Abandon**.
5. Chair writes the Board Resolution. If the vote is Modify or Test, the winning plan must name the change or the experiment.

### Innovation Lab

For breaking out of incremental thinking.

1. Neutral-framing check. State the goal and the constraints, not a preferred concept.
2. **Round 1.** Each seat pitches **one** bold concept from its lens. Five pitches, no hybrids yet.
3. **Round 2.** Seats critique, steal, merge, and sharpen. Each seat must challenge at least one named pitch, then may adopt a piece of another seat's concept.
4. **Vote.** Each seat votes for a single winner. Ties go to a one-line chair tie-break on the stated goal, with the dissent kept.
5. Chair writes the Board Resolution. The winning plan is the surviving concept, not a pile of leftovers.

### Strategic Retreat

For a quarterly look at a 1-year, 5-year, and 10-year crossroads. Short-term tactics are out of scope unless they change a later horizon.

1. Neutral-framing check. State the crossroads and the horizons.
2. **Round 1.** Each seat weighs second- and third-order effects across **wealth, freedom, health, and long-term reputation**. A seat may weight those four differently; it may not ignore a horizon.
3. **Round 2.** Each seat challenges at least one named seat on a missed downstream effect.
4. **Vote.** Each seat votes for the path that holds up across the three horizons.
5. Chair writes the Board Resolution. The winning plan names what to do in the next quarter and what not to lock in.

## Vote rules

- One seat, one vote. The chair does not vote.
- Count the votes. Do not invent consensus.
- A 3–2 split is a valid result. Surface the dissent; do not smooth it.
- If a seat's Round 2 challenge never named another seat, send that seat back once. If it still will not, record the miss and continue.
- After the resolution, tell the user the vote is advisory.

## Chair's Board Resolution

Use this exact structure:

```
# Board Resolution
**Task:** one line
**Mode:** Executive Session / Devil's Advocate / Innovation Lab / Strategic Retreat
**Framing:** neutral / rewritten / user declined neutral rewrite
**Independence:** separate contexts (sub-agents) / separate contexts, mixed models / shared context (sequential)
**Seats:** default five lenses / swapped: list them

## Final Vote Tally
Seat → vote. Then the count.

## Winning plan
The exact plan that won, ready to use.

## Failure modes caught
1. ...
2. ...
3. ...

## Dissent
The losing argument, named by seat, in enough detail that the user can still choose it.

## Next action
The single next action. One step, not a roadmap.

## Confidence
High / medium / low, plus the one thing that would raise it.
```

Keep Round 1 and Round 2 transcripts available if the user asks. The resolution itself stays short.

## Independence and cost

- Sub-agents in parallel: **Independence: separate contexts**. About 11 calls.
- Mixed models: say so.
- One context, sequential seats: **Independence: shared context**. Tell the user, and lower confidence by one level.
- A single-chat prompt is weaker than separate seats. Do not claim MIT-style parallel debate unless the seats actually ran apart.

If the host can spawn sub-agents, spawn them. Use `references/boardroom-prompt.md` only when the user wants a standalone chat, or when sub-agents are unavailable and the user asked for a pasteable prompt.
