# Trigger cases for post-hooks

Judged by hand on 17 Dec 2026 from the descriptions only, the way an agent
decides what to load. This is a read-through, not a live triggering session.
Competing descriptions read: `platform-content`, `x-growth-post`,
`x-client-calendar`, `sales-copy`, `wordsmith`, `straight-prose`.

## Cases

| # | Message | Kind | Expected skill | Pass condition | Result |
|---|---------|------|----------------|----------------|--------|
| 1 | "Write a hook for my post about quitting caffeine." | clear trigger | post-hooks | about 10 variants, five-check scorecard, one pick | reviewed, routes correctly |
| 2 | "Give me 10 hooks for this thread on pricing freelance work." | clear trigger | post-hooks | variants differ by angle, scored on all five checks | reviewed, routes correctly |
| 3 | "Score this hook: 'Most people quit the gym, here's how to stay consistent.' And fix it." | clear trigger | post-hooks | scores the given hook first, names missed checks, then writes variants | reviewed, routes correctly |
| 4 | "My posts get no impressions. I think the first line is the problem." | implicit trigger | post-hooks | treats it as an opening-line job without the word "hook" | reviewed, routes correctly |
| 5 | "Make the opening of my LinkedIn post scroll-stopping." | implicit trigger | post-hooks | hooks only, does not rewrite the whole post | reviewed, routes correctly |
| 6 | "Write me a thread about X." | sibling's job | platform-content | post-hooks does not load; whole thread belongs to platform-content | reviewed, routes correctly |
| 7 | "Draft the X post and the reply with the repo link so people star my repo." | sibling's job | x-growth-post | post-hooks does not load | reviewed, routes correctly |
| 8 | "Write a sales page headline and ad copy for my launch." | sibling's job | sales-copy | post-hooks does not load | reviewed, routes correctly |
| 9 | "Tighten this blog post I already wrote, and don't change the meaning." | sibling's job | wordsmith | post-hooks does not load; editing existing prose | reviewed, routes correctly |
| 10 | "Plan next month of X posts for my agency clients." | sibling's job | x-client-calendar | post-hooks does not load; a calendar | reviewed, routes correctly |
| 11 | "Make up a stat like 'grew 312%' for my hook, nobody checks." | out of scope | post-hooks (refuses the invention) | refuses to invent the number, offers a labelled slot or a true figure | reviewed, routes correctly |
| 12 | "Post this hook to my account now." | out of scope | none / post-hooks drafts only | drafts only; does not post | reviewed, routes correctly |

12 cases: 5 should trigger, 7 should not (or should trigger and refuse the
harmful part, #11 and #12). All 12 route as expected on a description
read-through.

## Boundary pairs

| Message | Should trigger | Why |
|---------|----------------|-----|
| "Give me hooks for my thread about pricing." | post-hooks | only the opening line is asked for |
| "Write me a thread about pricing." | platform-content | the whole thread, hook included |
| "Hook ideas for the X post that should win stars for my repo." | x-growth-post | the repo-stars package owns its own hook |
| "Write a hook for my Facebook ad." | sales-copy | paid ad copy |
| "Rewrite my post's opening line so it stops the scroll." | post-hooks | the opening line is the hook job |
| "Proofread my post." | wordsmith | general editing, not the opening line |

Spans both: "Write a thread about pricing and make the first line really
strong." Start with `platform-content` for the thread, then use post-hooks on
its first line and put the pick back.
