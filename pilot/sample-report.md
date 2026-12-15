## reel-style-kit is ready to inspect

Turns 5 to 10 reference Reels or TikToks into a measured style spec and a Remotion kit that renders new 1080x1920 videos.

Source: https://x.com/berlified/status/2130209821827981759

### Checked by the pilot

| Check | Result | Detail |
| --- | --- | --- |
| Folder name is kebab-case | pass | reel-style-kit |
| Skill validator (tune-skill check_skill.py) | pass | 0 fail, 1 warn (977 description chars, 66 body lines); WARN description is 977 characters, close to the 1024 limit |
| Python parses: scripts/analyze_refs.py | pass | compiles |
| Eval cases written | pass | 3 cases, none marked should_trigger |
| README credits the source | pass | links the post |
| No secrets or keys in the files | pass | none found |
| No symlinks | pass | none |
| Size | pass | 15 files, 29 KB |

### What the agent says it ran

These are the run's own notes; the pilot didn't repeat them.

- analyze_refs.py on synthetic videos and a broken file: worked; added a --every timeline after scene detection missed text-card swaps
- Rendered a 3-scene test with the Remotion kit: rendered in 13 s

### Not tested

- Whether the skill triggers on real prompts: the eval cases are written, but nobody ran them live.
- The full skill-eval-suite: it needs real sessions, so it runs in Workflow 10 once you use the skill.

### Defaults the run chose for you

- Took draft-skill's default shape instead of waiting for a yes

### Run cost

Not measured: the run left no cost record.

### Get it

Download `reel-style-kit.zip` from the run's Artifacts. Read it first. To keep it in your own GitHub, private by default:

```
unzip reel-style-kit.zip && cd reel-style-kit
git init && git add . && git commit -m "Add reel-style-kit skill"
gh repo create reel-style-kit --private --source . --push
```
