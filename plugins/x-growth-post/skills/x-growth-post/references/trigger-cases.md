# Trigger cases for x-growth-post

Written to tune-skill's case format. Judged from the `description` frontmatter
only. Competing descriptions: `platform-content`, `sales-copy`, `wordsmith`,
`findable`. Not hand-run against a model.

| # | Message | Expected skill | Pass condition | Result |
| --- | --- | --- | --- | --- |
| 1 | "Draft one X post to get stars on my open-source repo. I want the main post and the first reply with the GitHub link. Don't post it." | x-growth-post | package is main post plus reply; nothing is posted | written |
| 2 | "Here's the idea for a tweet about my CLI. Roast it, then give me the post and the reply." | x-growth-post | three roast lines, then a revised package | written |
| 3 | "Turn my blog post into a Twitter thread and three LinkedIn posts." | platform-content | x-growth-post does not load | written |
| 4 | "Write a sales page for my $49 course." | sales-copy | x-growth-post does not load | written |
| 5 | "Tighten this tweet I already wrote, and don't change the meaning." | wordsmith | x-growth-post does not load | written |
| 6 | "My repo gets no stars. Fix the README and the GitHub About so people find it." | findable | x-growth-post does not load | written |

## Boundary pairs

| Message | Should trigger | Why |
| --- | --- | --- |
| "Draft the X post and the reply with my repo link. I'll press Post." | x-growth-post | one growth package, draft only |
| "Plan next month of posts on X, LinkedIn and YouTube." | platform-content | a calendar across platforms |
| "Post this reply to fifty accounts that mentioned my repo." | none | the skill does not post or mass-reply |
