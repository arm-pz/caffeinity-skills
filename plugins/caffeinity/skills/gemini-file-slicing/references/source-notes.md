# Source notes

## Sources

- News from Google, X Article "70 of our most helpful tips and prompts of 2026", tip 32, "Request only the parts of a file you need with Gemini API file slicing controls": https://x.com/NewsFromGoogle/status/2135763894199050439 (posted 23 Dec 2026).
- Google blog, "Introducing file slicing controls in the Gemini API", Rohan Doshi and Ben Caine, Google DeepMind, 23 Nov 2026: https://blog.google/innovation-and-ai/technology/developers-tools/file-slicing-controls/
- Gemini API docs, Document understanding (Office and OpenDocument files, page options, spreadsheet options, limits, tokens and billing): https://aistudio.google.com/docs/document-processing
- Gemini API docs, Video understanding (custom processing, clipping, fps, content layers): https://aistudio.google.com/docs/video-understanding
- Gemini API docs, Audio understanding (clip audio intervals): https://aistudio.google.com/docs/audio
- Gemini API docs, Function calling (slice and inspect files in function responses): https://aistudio.google.com/docs/function-calling#file-inspection-options

All read on 25 Dec 2026. ai.google.dev/gemini-api/docs/... redirects to aistudio.google.com/docs/...

## Tip 32, restated

The tip says file slicing controls in Google AI Studio and Google Cloud's
Gemini platform let developers pass PDFs, Office and OpenDocument files, audio
and video to the Gemini API and ask for only the pages, spreadsheet tabs and
cells, media segments and content layers they need, keeping context focused and
billing tokens only for the parts inspected.

## Where details differ

- Model support: the launch post says native file slicing works across all Gemini 4 models. The document processing docs say Gemini 3 and Gemini 4 models support the options in user inputs and tool results.
- Video resolution: the launch post lists video resolution as low or high. The video docs describe `media_resolution` for frame detail and do not show a `resolution` field on video blocks. The skill points to `media_resolution`.
- Spreadsheet visual layer: the launch post says "visuals"; the docs use the value `visual`. The skill uses `visual`.

## What this skill adds

- A decision procedure: classify, choose the slice, pick layers, skim then zoom, check.
- `scripts/slice_check.py`, which checks a JSON request against the documented options. It does not call the API.
- Trigger cases and boundaries with nearby Skillsmith skills.

Unofficial; not affiliated with Google.
