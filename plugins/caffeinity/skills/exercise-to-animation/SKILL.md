---
name: exercise-to-animation
description: >-
  Create or reuse a 12-pose exercise sheet and export a looping GIF and a nine-second vertical MP4. Use when someone asks for an animated gym exercise, a white-background Ironsmith demonstration, a catalogue exercise reel, or says “animate this exercise sheet” or “do Arnold press on white” in a workout illustration context. Not for training advice, general video editing, rigging a 3D model, analyzing existing footage, or planning B-roll for a reel (use reel-cutaway-storyboard).
---

# Exercise to Animation

Make a flipbook from complete stills. Preserve each figure, the grip and the equipment as drawn. Keep the camera fixed. Never cut a limb from the figure or simulate an articulated body by bending a flat image.

## 1. Choose the input

Use an attached exercise sheet first. If the user asks for the original demonstration, use the exact matched pair below. For a new variation, follow step 2. Keep catalogue IDs as strings so leading zeroes survive.

| Exercise | Sheet | Layout |
| --- | --- | --- |
| 2137 · seated Arnold press, palms rotate | `assets/2137.png` | `assets/2137.json` |
| 0405 · seated dumbbell shoulder press, palms forward | `assets/0405.png` | `assets/0405.json` |

For another Ironsmith ID, read the corresponding JSON in ElVagabond/Ironsmith under catalogue/exercises on GitHub. For a name, find the entry in catalogue/browse first. Check the movement clip under catalogue/media/clip when accessible. Use it as a reference only. If access fails, use supplied instructions or request the missing reference when the movement remains ambiguous. Never invent an ID. Ask a single question only when choosing between variants would change the motion.

## 2. Design only the missing artwork

For new work, read `references/art-direction.md` for the three-pose check and grid instructions. Use an available image generator. If the user asks for mocks first, show those and stop. If a matching sheet already exists, skip generation unless the user requests a change.

If the environment lacks image generation, supply the prepared prompt and identify the sheet needed to continue. If local execution is unavailable, provide the artwork and render instructions and mark the media unrendered.

## 3. Extract and inspect

Use Python 3.9+ with FFmpeg (libx264) and ffprobe. Resolve bundled paths from this skill's directory. Work in a new output folder outside the skill. For a custom sheet, read `references/layout.md` and measure a fresh layout. Do not assume equal grid cells or reuse a press preset for a different image.

Run `scripts/render.py` first with --preview for new layouts. Example from the skill directory, replacing the output path with a fresh writable path:

    python3 scripts/render.py assets/2137.png assets/2137.json ../arnold-review --preview

Open review.png and check all poses in order. Look for wrist flips, additional fingers or weights, missing limbs, jumps in apparent weight size, cropped edges, moving background and changes to the highlighted muscle. Fix crops in the layout. Regenerate faulty artwork when allowed. Report any remaining issues before treating it as instructional material.

## 4. Render and deliver

Run the same command without --preview into a different new directory:

    python3 scripts/render.py assets/2137.png assets/2137.json ../arnold-final

Read checks.json. Verify one three-second GIF cycle and three repetitions in a nine-second silent MP4. Inspect decoded samples at the bottom, midpoint, top, return and loop boundary. Distinguish 12 unique drawings from the 30 fps playback rate. Never report clinical or biomechanical validation from a file check.

Show the GIF and link both files unless the user requested fewer. Preserve the source sheet, layout, review and checks for repeat runs. Record the exercise, angle, any unresolved visual issues and what was measured. For a request that also needs B-roll, pass the finished MP4 and timestamps to reel-cutaway-storyboard after rendering.
