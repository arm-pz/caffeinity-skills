# Worked examples

Open this when you write a request body. Examples 1 to 4 follow the shapes in
Google's docs and launch post, rewritten with the same documented fields.
Example 5 is the tool-result shape from the function calling docs.

## 1. Skim a Word document, then zoom in on one page

```python
from google import genai

client = genai.Client()
doc = client.files.upload(file="quarterly_report.docx")

# Skim every page as extracted text to find the section.
skim = client.interactions.create(
    model="gemini-helium",
    input=[
        {
            "type": "document",
            "uri": doc.uri,
            "mime_type": doc.mime_type,
            "processing": {
                "type": "static",
                "page_options": {"content_layers": ["page_text"]},
            },
        },
        {"type": "text", "text": "Which page has the revenue bridge chart?"},
    ],
)
print(skim.output_text)

# Reuse the same URI and inspect only that page at high resolution.
detail = client.interactions.create(
    model="gemini-helium",
    input=[
        {
            "type": "document",
            "uri": doc.uri,
            "mime_type": doc.mime_type,
            "resolution": "high",
            "processing": {
                "type": "static",
                "page_options": {
                    "start_page": 3,
                    "end_page": 3,
                    "content_layers": ["page_image"],
                },
            },
        },
        {"type": "text", "text": "Read the revenue bridge chart and footnotes on page 3."},
    ],
)
print(detail.output_text)
```

The launch post uses `gemini-4-hydrogen` for the skim and `gemini-4-neon` for
the zoom. On those models a PDF sent without `processing` bills page images
and extracted text, so the skim above sets `page_text` explicitly.

## 2. One sheet and cell range of a workbook

```python
workbook = client.files.upload(file="financial_model.xlsx")

interaction = client.interactions.create(
    model="gemini-helium",
    input=[
        {
            "type": "document",
            "uri": workbook.uri,
            "mime_type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            "resolution": "high",
            "processing": {
                "type": "static",
                "spreadsheet_options": {
                    "sheet_index": 2,
                    "visible_cells": "A1:H50",
                    "content_layers": ["data", "formulas", "visual"],
                },
            },
        },
        {"type": "text", "text": "Audit the EBITDA formulas and chart in Sheet 2 (A1:H50)."},
    ],
)
```

For a values-only question, drop `visual` and `resolution`.

## 3. Video: transcript first, then frames of one clip

```python
video_file = client.files.upload(file="keynote_recording.mp4")

scan = client.interactions.create(
    model="gemini-helium",
    input=[
        {
            "type": "video",
            "uri": video_file.uri,
            "mime_type": video_file.mime_type,
            "processing": {"type": "static", "content_layers": ["transcript"]},
        },
        {"type": "text", "text": "Find the timestamps where the speaker demos the architecture diagram."},
    ],
)

clip = client.interactions.create(
    model="gemini-helium",
    input=[
        {
            "type": "video",
            "uri": video_file.uri,
            "mime_type": video_file.mime_type,
            "processing": {
                "type": "static",
                "start_offset": "420s",
                "end_offset": "465s",
                "fps": 2.0,
                "content_layers": ["frames"],
            },
        },
        {"type": "text", "text": "Describe the architecture diagram in this clip."},
    ],
)
```

## 4. Audio clip

```python
uploaded_file = client.files.upload(file="interview.mp3")

interaction = client.interactions.create(
    model="gemini-helium",
    input=[
        {
            "type": "audio",
            "uri": uploaded_file.uri,
            "mime_type": uploaded_file.mime_type,
            "processing": {
                "type": "static",
                "start_offset": "60s",
                "end_offset": "150s",
            },
        },
        {"type": "text", "text": "Summarize the speaker's main points in this segment."},
    ],
)
```

## 5. A slice returned by a tool

```python
turn2 = client.interactions.create(
    model="gemini-helium",
    previous_interaction_id=turn1.id,
    tools=tools,
    input=[
        {
            "type": "function_result",
            "call_id": call.id,
            "name": call.name,
            "result": [
                {
                    "type": "document",
                    "uri": manual_file.uri,
                    "mime_type": "application/pdf",
                    "resolution": "high",
                    "processing": {
                        "type": "static",
                        "page_options": {
                            "start_page": call.arguments["start_page"],
                            "end_page": call.arguments["end_page"],
                            "content_layers": ["page_image"],
                        },
                    },
                }
            ],
        }
    ],
)
```

## Checking a request

Save the request body (or one content block) as JSON and run:

```
python3 scripts/slice_check.py request.json
python3 scripts/slice_check.py request.json --pages 120 --json
```

The checker reads JSON, not Python source. It flags unknown fields, bad page
or sheet numbers, offsets that are not second strings, fps outside `(0, 24]`,
layers that do not belong to the file type, and video options on non-static
processing.
