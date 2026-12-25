# File slicing options (from Google's docs)

Read this when you choose a slice, need a default, a limit or a MIME type, or
the checker flags something. Sources are listed in `source-notes.md`. Field
names below are copied from the docs; descriptions are shortened.

All examples use the Interactions API (`client.interactions.create`). A
`processing` object with `"type": "static"` goes on the content block. The
docs say Gemini 3 and Gemini 4 models support these options in both user inputs
and tool results. The launch post says native file slicing works across all
Gemini 4 models.

## Documents and slides: `processing.page_options`

For PDFs, documents and presentations. All fields are optional.

| Option | Meaning |
| --- | --- |
| `start_page` | First page, 1-indexed, inclusive. Defaults to 1 when `end_page` is set. 0 or less returns an invalid argument error. Past the end of the file returns an empty slice. |
| `end_page` | Last page, 1-indexed, inclusive. Defaults to the last page when `start_page` is set, and clamps to the end if higher. Must be at least `start_page`. |
| `content_layers` | `page_image` (rendered pages), `page_text` (extracted text), or both. Defaults to `["page_image"]` when `processing` is set, and on Gemini Helium even when it is omitted. `["page_text"]` alone leaves out page images. |
| `resolution` | On the outer document block: `low` (about 280 tokens/page), `medium` (default, about 560), `high` (about 1,120). |

Docs tip: for large documents or decks, scan with `page_text` first, then
request `page_image` at `high` only for pages with charts or dense layouts.

### Office and OpenDocument MIME types

| Kind | Extension | MIME type |
| --- | --- | --- |
| Document | `.docx` | `application/vnd.openxmlformats-officedocument.wordprocessingml.document` |
| Document | `.doc` | `application/msword` |
| Document | `.dotx` | `application/vnd.openxmlformats-officedocument.wordprocessingml.template` |
| Document | `.odt` | `application/vnd.oasis.opendocument.text` |
| Slides | `.pptx` | `application/vnd.openxmlformats-officedocument.presentationml.presentation` |
| Slides | `.ppt` | `application/vnd.ms-powerpoint` |
| Slides | `.odp` | `application/vnd.oasis.opendocument.presentation` |
| Sheet | `.xlsx` | `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet` |
| Sheet | `.xls` | `application/vnd.ms-excel` |
| Sheet | `.ods` | `application/vnd.oasis.opendocument.spreadsheet` |

PDF is `application/pdf`.

### Defaults when `processing` is omitted

| Extensions | Gemini 4+ | Gemini 3 and 2.5 |
| --- | --- | --- |
| `.docx`, `.dotx`, `.odt`, `.pptx` | Page/slide images, medium, about 560 tokens/page | Extracted text plus embedded images |
| `.doc`, `.ppt`, `.odp` | Page/slide images, medium, about 560 tokens/page | Page/slide images |
| `.xlsx`, `.xls` | All sheets: values, formulas, sheet names | All sheets as CSV, values only |
| `.ods` | All sheets: values, formulas, sheet names | All sheets: values, formulas, sheet names |

PDF defaults: with `processing` omitted, Gemini 3 and 2.5 extract embedded PDF
text alongside page images at no extra token charge. Gemini Carbon, Neon and
Hydrogen send and bill both by default; set `content_layers` to
`["page_image"]` to bill images only, or use Gemini Helium, which already
sends `page_image` only. Asking for `page_text` bills the extracted text
tokens. Page image tokens show under the `image` modality in
`usage.input_tokens_by_modality`.

## Spreadsheets: `processing.spreadsheet_options`

All fields are optional.

| Option | Meaning |
| --- | --- |
| `sheet_index` | Worksheet position in tab order, 1-indexed. Omit to include all sheets, up to 50,000 cells per sheet. 0 or less, or above the sheet count, returns an invalid argument error. |
| `visible_cells` | Cell or range in A1 notation, such as `A1:G40` or `B5`. Crops all selected layers to that region. |
| `content_layers` | `data` (evaluated values), `formulas` (raw formulas), `visual` (rendered snapshot of charts and layout). Defaults to `data` and `formulas`. |
| `resolution` | On the outer document block: `low`, `medium` (default) or `high`, when the `visual` layer is included. |

## Video

Custom options work only in `"static"` mode and cannot be combined with
`"processing": "auto"`. `"auto"` is string-only and takes no custom
parameters. Gemini bills only the clipped interval and selected layers.

| Option | Meaning |
| --- | --- |
| `start_offset` | Start, a second string ending in `s`, such as `"1200s"` or `"10.5s"`. Past the video length returns `400 INVALID_ARGUMENT`. |
| `end_offset` | End, same format. Past the video length clamps to the end. |
| `fps` | Frame sampling rate in `(0, 24]`. Static mode otherwise samples at 1 FPS. |
| `content_layers` | Any combination of `frames` (billed by resolution and fps), `audio` (standard audio token rates) and `transcript` (timestamped text, billed as text). Static default is `["frames", "audio"]`. |

Resolution: the launch post says video resolution can be set to low or high.
The video docs describe frame detail through `media_resolution`, which is
independent of `processing` and can be set on the same video input. The docs
do not show a `resolution` field on video blocks, so prefer
`media_resolution` and check the [media resolution guide](https://aistudio.google.com/docs/media-resolution).

Docs tip: for long videos, request `transcript` first to find timestamps,
then inspect that clip with `frames`.

Supported video MIME types: `video/mp4`, `video/mpeg`, `video/mov`,
`video/avi`, `video/x-flv`, `video/mpg`, `video/webm`, `video/wmv`,
`video/3gpp`.

## Audio

| Option | Meaning |
| --- | --- |
| `start_offset` | Optional second string such as `"30s"` or `"12.5s"`. Defaults to `"0s"`. Past the audio length returns `400 INVALID_ARGUMENT`. |
| `end_offset` | Optional. Defaults to the end and clamps if longer. Must be greater than `start_offset`. |

Gemini bills only the clipped duration. Audio is about 32 tokens per second;
maximum 9.5 hours per prompt.

Supported audio MIME types: `audio/wav`, `audio/mp3`, `audio/aiff`,
`audio/aac`, `audio/ogg`, `audio/flac`, `audio/mpeg`, `audio/m4a`,
`audio/l16`, `audio/opus`, `audio/alaw`, `audio/mulaw`, `audio/webm`.

## Limits

- Up to 50 MB per file, 1,000 pages per PDF, or 2,000 pages or slides per Office or OpenDocument file, for inline data and Files API uploads. They apply to the full file even when slicing.
- Spreadsheets: up to 50,000 cells per sheet.
- Pages render to 2-megapixel images (288 DPI). Pixel size does not change token cost; `resolution` does.
- Plain-text formats (TXT, Markdown, HTML, XML) are extracted as text only.

## Tool results

A tool can return a sliced file inside a top-level `function_result` block,
using the same `processing` and `resolution` fields. The model receives page
counts and worksheet names automatically.

## Placement

When sending a single page, or a single video with text, put the text prompt
after the file block.
