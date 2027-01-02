# Biomechanics defaults

Starting points for an adult human rig, not fixed rules. Scale stride length to the character's leg length, and change the numbers for stylized motion, creatures or non-human rigs. Angles are in degrees.

## Gait parameters

| Gait | Cadence (steps/min) | Stride length (m, two steps) | Torso lean (deg forward) | Notes |
| --- | --- | --- | --- | --- |
| Walk | 100-120 | 1.3-1.5 | 0-5 | Heel strike first; arms swing opposite the legs |
| Jog | 150-170 | 1.8-2.4 | 5-10 | Flight phase with no foot on the ground; forefoot or midfoot landing |
| Sprint | 220-280 | 4.0-4.6 | 10-20 | Longer flight, high knee lift, strong arm drive |
| Sneak | 60-90 | 0.6-1.0 | 10-25 | Low centre of mass, bent knees, toe or forefoot contact, slow weight shift |
| Turn | 80-120 | shorter on the inside leg | leans into the turn | Outside leg takes the longer step; pelvis leads, head looks into the turn |

Cadence and stride together set speed: speed (m/s) is about cadence x stride length / 120.

## Joint limits

| Joint and motion | Range (deg) | Channel name in the checker |
| --- | --- | --- |
| Wrist deviation (radial to ulnar) | -20 to 30 | `wrist_deviation` |
| Wrist flexion / extension | -70 to 80 | `wrist_flexion` |
| Wrist rotation | -90 to 90 | `wrist_rotation` |
| Elbow flexion | 0 to 150 | `elbow_flexion` |
| Shoulder flexion | -60 to 180 | `shoulder_flexion` |
| Hip flexion / extension | -30 to 125 | `hip_flexion` |
| Hip rotation | -45 to 45 | `hip_rotation` |
| Knee flexion | 0 to 150 | `knee_flexion` |
| Ankle flexion (plantarflexion to dorsiflexion) | -50 to 20 | `ankle_flexion` |
| Spine rotation | -45 to 45 | `spine_rotation` |
| Neck rotation | -80 to 80 | `neck_rotation` |

A bare joint value such as `"left_knee": 40` is read as flexion. Prefixes `left_`, `right_`, `l_` and `r_` are ignored when matching limits.

## Stance and swing

- **Stance (foot on the ground):** IK on the foot, target locked in world space from heel strike to toe off. The knee keeps a small bend; a locked straight knee reads as stiff.
- **Swing (foot in the air):** FK from the hip. The hip flexes, the knee bends to clear the ground, the ankle prepares for the next contact.
- Blend between the two over one or two frames at the switch so the foot does not pop.

## Counter-rotation, head and arm timing

- Pelvis rotates toward the forward leg; the torso rotates the other way by a similar amount (about 4-10 deg each way in a walk, more in a run).
- Head stays level and faces the direction of travel; let it lag the torso slightly rather than copying it.
- Arm swing is opposite the legs. Offset the keys so the elbow follows the shoulder by about 1-2 frames and the wrist follows the elbow by about 1-2 frames (at 24-30 fps). Wrists stay near neutral.

## Loop and preview traps

- **Duplicate end frame.** If the last exported or played frame is the same pose as frame 0, the loop holds that pose twice and hitches on every repeat. End playback one frame earlier, or delete the closing keyframe on export. `check_locomotion.py` reports this as `duplicate_end_frame`.
- **Front-view clipping.** Side views hide an arm passing through the torso. Preview from the front as well, at 0.25x speed.

## Clip JSON format

```json
{
  "name": "walk",
  "fps": 30,
  "loop": true,
  "in_place": true,
  "up_axis": "y",
  "ground_height": 0.0,
  "frames": [
    {
      "frame": 0,
      "joints": {
        "left_knee": {"flexion_deg": 12.0},
        "left_wrist": {"deviation_deg": 3.0, "flexion_deg": -2.0}
      },
      "feet": {
        "left": {"position": [0.15, 0.0, 0.1], "planted": true},
        "right": {"position": [0.15, 0.03, -0.1], "planted": false}
      }
    }
  ]
}
```

- `loop` defaults to true; `in_place` defaults to true. For a clip that travels forward, set `"in_place": false` so foot positions are not compared across the loop seam.
- In a clip that travels, a planted foot must stay still. In an in-place clip the body stays put, so a planted foot moves backward at walking speed, like a foot on a treadmill. `foot_sliding` then checks that every stance moves at one steady speed, and prints the speed it found. Compare it with cadence x stride / 120.
- The last frame should be one step before the first, so `loop_continuity` expects some movement across the seam. It allows joints and, in an in-place clip, feet up to `--loop-ratio` (3) times their typical frame-to-frame change, and never less than `--loop-angle` or `--loop-pos`. A foot jump smaller than that passes, so also watch the seam, or lower `--loop-ratio`.
- `root_speed` is optional: the speed removed to make the clip in-place, in position units per second. Without it, the checker takes the median speed of the planted feet, so it cannot see a slide that both feet share equally. When the two feet disagree, it may name both.
- The steady-speed check assumes the travel removed was a constant speed in a straight line. For a turn, a start or a stop, export the travelling version with `"in_place": false`.
- `planted` is optional. Without it, a foot within `--contact` of the ground counts as planted.
- A rig spec with no `frames` and a `joint_limits` object (`{"left_elbow.flexion_deg": [0, 145]}`) is checked for limits wider than the ranges above.

Most tools do not export this shape directly. Bake the animation, then write a short export script in the tool (for example a Blender Python script) that samples each frame and writes these fields.
