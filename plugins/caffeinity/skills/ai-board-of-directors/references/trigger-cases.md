# Trigger cases

Reviewed by hand against the `description` in SKILL.md and the sibling
descriptions in the Skillsmith set, especially arm-pz/crash-test. Not run in a
live agent session with automatic skill selection.

| # | Message | Kind | Should load | Expected behaviour | Result |
|---|---------|------|-------------|--------------------|--------|
| 1 | "Convene my AI board of directors on this product launch." | clear trigger | ai-board-of-directors | neutral brief, pick mode, five seats, Board Resolution | routes correctly |
| 2 | "Set up a group chat of experts to tear apart my business idea instead of agreeing with me." | implicit trigger | ai-board-of-directors | board session, truth over harmony | routes correctly |
| 3 | "Executive session: should I price my course at $99 or $299? Here are my sales numbers." | mode trigger | ai-board-of-directors | Executive Session, options kept neutral, vote | routes correctly |
| 4 | "Play devil's advocate on this offer I love and run a premortem." | mode trigger | ai-board-of-directors | 2 advocates vs 3 skeptics, 12-month autopsy, Proceed/Modify/Test/Postpone/Abandon | routes correctly |
| 5 | "I'm stuck thinking incrementally about my YouTube content. Run an innovation lab." | mode trigger | ai-board-of-directors | Innovation Lab, one bold pitch per seat, one winner | routes correctly |
| 6 | "Run a strategic retreat on my business for the next 1, 5 and 10 years." | mode trigger | ai-board-of-directors | Strategic Retreat across wealth, freedom, health, reputation | routes correctly |
| 7 | "Have Munger, Hormozi, MrBeast, Musk and Jobs pressure-test my growth plan." | named personas | ai-board-of-directors | five simulated seats, disclaimer that they are simulations | routes correctly |
| 8 | "My AI keeps hyping my startup idea. Get me advisors who won't be yes-men." | implicit trigger | ai-board-of-directors | board session with neutral framing | routes correctly |
| 9 | "Crash test this: should we split the app into two services?" | crash-test job | crash-test | hand off to arm-pz/crash-test, architecture decision | routes correctly |
| 10 | "Review my repo migration plan with a council of reviewers." | crash-test job | crash-test | hand off to arm-pz/crash-test, repo plan review | routes correctly |
| 11 | "Review this pull request for bugs." | code review | none | neither board nor crash-test; code review | routes correctly |
| 12 | "What is a board of directors in a company?" | factual lookup | none | answer directly | routes correctly |
| 13 | "Write a LinkedIn post announcing my launch." | content drafting | none | drafting, not a board decision | routes correctly |
| 14 | "I don't trust this bug hypothesis, get a second opinion." | crash-test job | crash-test | hand off to arm-pz/crash-test, debugging hypothesis | routes correctly |

14 cases: 8 should trigger, 6 should not. All 14 route as expected on a description read-through.

## Boundary pairs

| Message | Should trigger | Why |
|---------|----------------|-----|
| "Pressure-test my pricing with a board of advisors." | ai-board-of-directors | pricing decision, board framing |
| "Pressure-test this architecture decision." | crash-test | technical architecture |
| "Get a second opinion on this migration plan." | crash-test | repo/engineering plan |
| "Get a second opinion on this offer before I launch it." | ai-board-of-directors | offer decision for a business |
| "Run the panel with the operator on this rollout." | crash-test | crash-test's Operator seat and rollout plan |
