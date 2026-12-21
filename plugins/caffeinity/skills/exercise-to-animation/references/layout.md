# Measure a white-background grid

Use a single opaque PNG with four columns and three rows. For differently shaped sheets, request or generate the intended layout first. Keep source artwork intact. Use the closest example JSON as a structural template and measure actual pixels from the top left.

| Key | Meaning |
| --- | --- |
| size | Exact original width and height in pixels |
| centers | Four horizontal center coordinates, one per column |
| tops | Three starting y coordinates, one per row |
| heights | Three crop heights. End each row at the same stationary anchor, such as the bench bottom or floor. |
| width | Even common crop width. Do not overlap adjacent columns. |
| canvas | Height after padding the top with white. At least the largest crop height. A 312 to 404 ratio fits the default preview. |
| freeze_from | Optional y pixel in the normalized 624 × 808 frame. Blend to pose 1 over the next 15 pixels. Omit whenever the lower body or an implement moves through this area. |
| holds | Twelve positive frame counts. The endpoints count once and each interior count counts twice. Total must equal 90. |

For standing exercises with vertical movement, anchor to planted feet. Locking head height during a squat destroys the motion. For side views leave both legs readable. If one row has a different scale or a cell is misaligned beyond what a common crop can fix, request a corrected sheet.

The renderer plays 1–12 then 11–2. It normalizes the white background and preserves aspect ratio. Repeated frames give deliberate holds at the ends. It creates no interpolated anatomy. The GIF uses 390 × 505 pixels and the MP4 uses a 1080 × 1920 white canvas. Source detail is limited by the resolution of each cell.

For a quick decoded review run this from the final output folder:

    ffmpeg -n -i reel.mp4 -vf "select='eq(n,0)+eq(n,21)+eq(n,45)+eq(n,69)+eq(n,89)+eq(n,90)',scale=216:384,tile=3x2" -frames:v 1 playback.png
