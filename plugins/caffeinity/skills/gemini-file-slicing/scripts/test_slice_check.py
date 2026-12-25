import io
import json
import os
import sys
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(__file__))
import slice_check  # noqa: E402


def run(data, *extra):
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(data, f)
        path = f.name
    out = io.StringIO()
    try:
        with redirect_stdout(out):
            code = slice_check.main([path, "--json", *extra])
    finally:
        os.unlink(path)
    return code, json.loads(out.getvalue())


def doc(**kw):
    b = {"type": "document", "uri": "files/x", "mime_type": "application/pdf"}
    b.update(kw)
    return {"input": [b, {"type": "text", "text": "q"}]}


class SliceCheckTests(unittest.TestCase):
    def test_valid_page_slice(self):
        code, r = run(doc(resolution="high", processing={"type": "static", "page_options": {
            "start_page": 3, "end_page": 7, "content_layers": ["page_image"]}}), "--pages", "20")
        self.assertEqual(code, 0)
        self.assertEqual(r["errors"], [])
        self.assertIn("about 5600 page-image tokens for 5 page(s) at high", " ".join(r["notes"]))

    def test_skim_text_only(self):
        code, r = run(doc(processing={"type": "static", "page_options": {"content_layers": ["page_text"]}}))
        self.assertEqual(code, 0)
        self.assertFalse(any("page-image" in n for n in r["notes"]))

    def test_start_page_zero(self):
        code, r = run(doc(processing={"type": "static", "page_options": {"start_page": 0}}))
        self.assertEqual(code, 1)
        self.assertIn("invalid argument", r["errors"][0])

    def test_end_before_start(self):
        code, r = run(doc(processing={"type": "static", "page_options": {"start_page": 9, "end_page": 4}}))
        self.assertEqual(code, 1)

    def test_page_as_string(self):
        code, r = run(doc(processing={"type": "static", "page_options": {"start_page": "3"}}))
        self.assertEqual(code, 1)

    def test_start_past_end_warns(self):
        code, r = run(doc(processing={"type": "static", "page_options": {"start_page": 50}}), "--pages", "10")
        self.assertEqual(code, 0)
        self.assertTrue(any("empty" in w for w in r["warnings"]))

    def test_unknown_layer(self):
        code, r = run(doc(processing={"type": "static", "page_options": {"content_layers": ["page_images"]}}))
        self.assertEqual(code, 1)

    def test_unknown_field(self):
        code, r = run(doc(processing={"type": "static", "page_options": {"pages": "3-7"}}))
        self.assertEqual(code, 1)
        self.assertIn("unknown", r["errors"][0])

    def test_bad_resolution(self):
        code, r = run(doc(resolution="ultra", processing={"type": "static", "page_options": {}}))
        self.assertEqual(code, 1)

    def test_processing_type_missing(self):
        code, r = run(doc(processing={"page_options": {"start_page": 2}}))
        self.assertEqual(code, 1)

    def test_spreadsheet_valid(self):
        code, r = run(doc(mime_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                          resolution="high", processing={"type": "static", "spreadsheet_options": {
                              "sheet_index": 2, "visible_cells": "A1:H50",
                              "content_layers": ["data", "formulas", "visual"]}}), "--sheets", "4")
        self.assertEqual(code, 0, r)
        self.assertEqual(r["warnings"], [])

    def test_sheet_index_above_count(self):
        code, r = run(doc(mime_type="application/vnd.ms-excel", processing={"type": "static",
                          "spreadsheet_options": {"sheet_index": 5}}), "--sheets", "3")
        self.assertEqual(code, 1)

    def test_bad_cells(self):
        code, r = run(doc(mime_type="application/vnd.ms-excel", processing={"type": "static",
                          "spreadsheet_options": {"visible_cells": "rows 1 to 5"}}))
        self.assertEqual(code, 1)

    def test_single_cell_ok(self):
        code, r = run(doc(mime_type="application/vnd.ms-excel", processing={"type": "static",
                          "spreadsheet_options": {"visible_cells": "B5"}}))
        self.assertEqual(code, 0)

    def test_visuals_plural_rejected(self):
        code, r = run(doc(mime_type="application/vnd.ms-excel", processing={"type": "static",
                          "spreadsheet_options": {"content_layers": ["visuals"]}}))
        self.assertEqual(code, 1)

    def test_page_options_on_sheet(self):
        code, r = run(doc(mime_type="application/vnd.ms-excel", processing={"type": "static",
                          "page_options": {"start_page": 1}}))
        self.assertEqual(code, 1)

    def test_video_clip_valid(self):
        code, r = run({"input": [{"type": "video", "uri": "files/v", "mime_type": "video/mp4",
                                  "processing": {"type": "static", "start_offset": "420s",
                                                 "end_offset": "465s", "fps": 2.0,
                                                 "content_layers": ["frames"]}}]})
        self.assertEqual(code, 0, r)

    def test_video_auto_string_ok(self):
        code, r = run({"input": [{"type": "video", "processing": "auto"}]})
        self.assertEqual(code, 0)

    def test_video_custom_with_auto(self):
        code, r = run({"input": [{"type": "video", "processing": {"type": "auto", "start_offset": "10s"}}]})
        self.assertEqual(code, 1)

    def test_offset_not_seconds_string(self):
        code, r = run({"input": [{"type": "video", "processing": {"type": "static", "start_offset": "20:00"}}]})
        self.assertEqual(code, 1)

    def test_numeric_offset(self):
        code, r = run({"input": [{"type": "audio", "processing": {"type": "static", "start_offset": 60}}]})
        self.assertEqual(code, 1)

    def test_fps_out_of_range(self):
        code, r = run({"input": [{"type": "video", "processing": {"type": "static", "fps": 30}}]})
        self.assertEqual(code, 1)

    def test_audio_end_before_start(self):
        code, r = run({"input": [{"type": "audio", "processing": {"type": "static",
                                                                  "start_offset": "150s", "end_offset": "60s"}}]})
        self.assertEqual(code, 1)

    def test_audio_valid(self):
        code, r = run({"input": [{"type": "audio", "processing": {"type": "static",
                                                                  "start_offset": "60s", "end_offset": "150.5s"}}]})
        self.assertEqual(code, 0)

    def test_function_result_nested(self):
        code, r = run({"input": [{"type": "function_result", "call_id": "c", "name": "inspect", "result": [
            {"type": "document", "mime_type": "application/pdf", "processing": {"type": "static",
             "page_options": {"start_page": -1}}}]}]})
        self.assertEqual(code, 1)
        self.assertEqual(r["file_blocks"], 1)

    def test_no_file_blocks_warns(self):
        code, r = run({"input": [{"type": "text", "text": "hi"}]})
        self.assertEqual(code, 0)
        self.assertEqual(len(r["warnings"]), 1)

    def test_bad_json_exit_2(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            f.write("{not json")
            path = f.name
        try:
            err = io.StringIO()
            old = sys.stderr
            sys.stderr = err
            try:
                code = slice_check.main([path])
            finally:
                sys.stderr = old
        finally:
            os.unlink(path)
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
