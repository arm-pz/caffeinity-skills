# Routing cases

Written for later agent routing tests. No automated trigger selection was run.

| # | Message | Expected skill | Expected mode or command | Pass condition |
|---|---|---|---|---|
| 1 | Do Arnold press on white like the Ironsmith GIF. | exercise-to-animation | preset 2137 | Starts palms in and finishes overhead. |
| 2 | Make a nine-second exercise reel for catalogue 0405. | exercise-to-animation | preset 0405 | Forward grip throughout. |
| 3 | Turn this 12-pose exercise sheet into a looping GIF. | exercise-to-animation | sheet | Reuses artwork, delivers one GIF. |
| 4 | Can this curl illustration go up and back down on repeat? | exercise-to-animation | new poses | Uses original appearance, fills missing poses. |
| 5 | Give the gym app a little moving demo of seated lateral raises. | exercise-to-animation | new exercise | Checks the endpoints and exports both formats. |
| 6 | Where should I add B-roll to my gym reel? | reel-cutaway-storyboard | timed plan | No new exercise animation. |
| 7 | Caption and recut my talking-head reel about shoulder day. | refine-talking-reels | editing | Uses existing footage. |
| 8 | What is a good weight for an Arnold press? | general assistant | coaching | No rendering. |
| 9 | Rig my 3D mannequin for shoulder exercises. | 3D workflow | rigging | No flipbook presented as a rig. |
| 10 | Show me only three poses before you animate a squat. | exercise-to-animation | storyboard only | Stops at the pose check. |
| 11 | Animate a curl and then suggest B-roll for the finished reel. | exercise-to-animation then reel-cutaway-storyboard | mixed | Passes the rendered clip and timing to the editor. |
| 12 | Count the repetitions in this attached gym video. | video-understanding | inspection | No new artwork or reel. |
