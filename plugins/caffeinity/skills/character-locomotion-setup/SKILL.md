---
name: character-locomotion-setup
description: Sets up believable walk, jog, sprint, sneak and turn cycles for a rigged 3D character, and checks an exported clip for the faults that make motion look like a puppet. Starts from gait numbers (cadence, stride length, torso lean) and anatomical joint limits, plants feet with IK while the swing leg is driven from the hip, adds pelvis and torso counter-rotation, a steady head and delayed arm follow-through, then runs a script over the keyframes for joint-limit breaks, foot sliding, joint snapping, a loop seam that jumps, and a last frame that repeats the first. Use when an AI video or 3D tool gives a walk that looks stiff, puppet-like, sliding or twitchy, when hands or wrists twist, when a loop hitches or freezes for a moment, or when someone asks how to prompt or rig a natural walk cycle. Not for 2D sprite sheets, for game movement code such as speed, acceleration or jump timing, or for facial animation and lip sync.
---

# character-locomotion-setup

Asking a model to "make it walk naturally" tends to give stiff, puppet-like steps, bent wrists, broken hands and feet that slide, whichever model you use. What helps is telling it how a body actually moves, in numbers, and then checking the result instead of trusting the preview.

Method adapted from Max ([@maxt3chno](https://x.com/maxt3chno/status/2137178032917930148)), with two loop and preview traps added by [@Che0dan](https://x.com/Che0dan/status/2137478770647027996). Starting numbers are in `references/biomechanics-defaults.md`; open it before step 2.

## Set up the motion

1. **Study the gait first.** Before any keyframe or prompt, look at reference of the movement you need (walk, jog, sprint, sneak, turn) and note how the feet, hips, torso and arms relate. Write down what you saw.
2. **Give each movement numbers.** Set cadence (steps per minute), stride length and torso lean for each gait, using the table in the reference as a starting point and adjusting for the character's size and style.
3. **Set joint limits.** Give rotation limits for each joint, including wrist deviation and elbow flexion, so nothing bends past what a body can do. Keep wrists close to neutral during a normal walk.
4. **Split stance from swing.** While a foot is on the ground, lock it with IK so it stays planted. While the leg swings forward, drive it from the hip (FK). Switch at heel strike and toe off.
5. **Counter-rotate and steady the head.** Turn the pelvis and the torso in opposite directions, and keep the head level and facing forward instead of bobbing with the torso.
6. **Offset the arm timing.** Let the shoulder lead, the elbow follow a little later and the wrist later still, so the arms swing with follow-through rather than moving as one rigid piece.
7. **Write the checks into the request.** Ask for no foot sliding, no joint snapping and a loop that joins cleanly, and say how you will check them.

Put steps 2 to 7 into the prompt or rig notes as concrete values, not adjectives.

## Check the export

Export the clip as JSON in the format shown in the reference (joint angles in degrees per frame, foot positions, `fps`, `loop`). Then run:

    python SKILL_DIR/scripts/check_locomotion.py clip.json
    python SKILL_DIR/scripts/check_locomotion.py clip.json --json

It reports joint-limit breaks, a planted foot that drifts (in an in-place clip, one that leaves the steady backward speed of the planted feet), sudden angular-speed spikes, a loop seam that jumps, and a last frame that repeats the first. Exit 0 means pass, 1 means at least one check failed, 2 means the file could not be read. A rig spec that only lists `joint_limits` is checked for limits wider than the anatomical ranges. Override limits with `--limits FILE` for stylized or non-human rigs.

## Two traps to check by hand

- **Loop hitch.** If the last exported frame repeats the first, the pose is held for two frames and the loop freezes for a moment every time it repeats. End the playback on the frame just before the repeated start pose, or remove the closing keyframe on export. The script flags this as `duplicate_end_frame`.
- **Front-view clipping.** A side view hides an arm passing through the torso. Preview from the front as well as the side, at 0.25x speed.

## Report

Say which gait and numbers you used, the script verdict with each failed check and its frames, what you saw in the front and side previews, and what you changed. A check that did not run is not a pass. The script reads numbers only; it cannot judge style, weight or appeal, so still watch the clip.
