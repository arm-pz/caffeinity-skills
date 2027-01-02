# Trigger test cases

Status: **dry run 2026-12-28, by hand.** Each message was routed from the description alone. Nothing was triggered live.

| # | Message | Should trigger | Expected | Result |
| --- | --- | --- | --- | --- |
| 1 | "The AI walk cycle looks like a puppet. The feet slide and the wrists are twisted." | yes | triggers; sets gait numbers and joint limits, then checks the export | pass |
| 2 | "How do I prompt a natural walk cycle for my 3D character?" | yes | triggers; studies the gait, gives cadence, stride and lean, writes checks into the request | pass |
| 3 | "My run loop hitches for a split second every time it repeats." | yes | triggers; checks for a duplicate end frame and trims the loop | pass |
| 4 | "Can you rig the walk so the planted foot stays locked and the swing comes from the hip?" | yes | triggers; IK stance, FK swing | pass |
| 5 | "The character's arms clip through the torso when walking." | yes | triggers; front preview at 0.25x speed plus side view | pass |
| 6 | "Make a sneak cycle for this rig that doesn't look stiff." | yes | triggers; sneak gait numbers, low centre of mass | pass |
| 7 | "Check this exported animation JSON for joint snapping and broken loops." | yes | triggers; runs check_locomotion.py | pass |
| 8 | "The jog looks robotic, the arms move as one piece with the shoulders." | yes | triggers; arm timing offsets for follow-through | pass |
| 9 | "Turn this sprite sheet into a 2D walk animation." | no | does not trigger; 2D sprite work | pass |
| 10 | "Make the player controller accelerate smoothly and add coyote time." | no | does not trigger; game movement code | pass |
| 11 | "Lip sync this character to the voiceover." | no | does not trigger; facial animation | pass |
| 12 | "Review PR 42" | no | does not trigger; code review | pass |
| 13 | "Write a blog post about animation trends." | no | does not trigger; writing | pass |
| 14 | "Generate a 3D model of a chair from this photo." | no | does not trigger; 3D modelling, no locomotion | pass |

8 should trigger, 6 should not.
