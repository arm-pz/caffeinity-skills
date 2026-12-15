#!/usr/bin/env python3
"""Self-check: python3 -I scripts/test_build_match_cut.py  (needs Pillow and ffmpeg)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_match_cut as b  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

SCRIPT = Path(__file__).parent / "build_match_cut.py"
PREVIEW = Path(__file__).parent / "preview_anchor.py"


def circle_image(path, size, centre, radius, colour):
    im = Image.new("RGB", size, (30, 30, 30))
    ImageDraw.Draw(im).ellipse([centre[0] - radius, centre[1] - radius, centre[0] + radius, centre[1] + radius], fill=colour)
    im.save(path)


def shot(name, cx, cy, r, **kw):
    d = {"file": name, "cx": cx, "cy": cy, "r": r, "title": "t", "library": "Test", "license": "CC0",
         "source_url": "https://example.org/x"}
    d.update(kw)
    return d


class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        circle_image(self.dir / "a.png", (800, 600), (200, 150), 80, (250, 40, 40))     # off-centre, edge-adjacent
        circle_image(self.dir / "b.png", (1200, 900), (900, 700), 200, (40, 250, 40))   # big, bottom right
        circle_image(self.dir / "c.png", (300, 300), (150, 150), 20, (40, 40, 250))     # small, needs upscale

    def tearDown(self):
        self.tmp.cleanup()

    def manifest(self, shots, **kw):
        m = {"output": "out.mp4", "size": [400, 400], "fps": 10, "seconds": 3, "shots": shots}
        m.update(kw)
        return m

    def test_license_gate(self):
        for ok in (
            "CC0",
            "CC0 1.0",
            "CC0 1.0 Universal",
            "Public Domain Mark 1.0",
            "Public domain",
            "PDM",
            "No known copyright restrictions",
            "No known restrictions on publication",
            "PD-US",
            "Public domain (NASA)",
            "Public domain (The Met Open Access, CC0)",
            "CC0 1.0 (Internet Archive licenseurl: creativecommons.org/publicdomain/zero/1.0/)",
            "https://creativecommons.org/publicdomain/zero/1.0/",
        ):
            self.assertTrue(b.license_ok(ok), ok)
        for bad in (
            "",
            "CC BY 4.0",
            "CC-BY-SA",
            "All rights reserved",
            "Rights reserved - free text",
            # strings that the 0.1.0 substring gate wrongly accepted:
            "Non-free; not public domain",
            "Attribution 4.0 International (CC BY 4.0), CC0 remix",
            "Copyrighted, all rights reserved. Public domain in some countries",
            "Public domain in some countries",
            "CC BY-SA 4.0",
            "GFDL",
        ):
            self.assertFalse(b.license_ok(bad), bad)

    def test_clean_creator(self):
        self.assertEqual(b.clean_creator("Unknown artistUnknown artist"), "Unknown artist")
        self.assertEqual(b.clean_creator("Unknown authorUnknown author"), "Unknown author")
        self.assertEqual(b.clean_creator("<a href='/wiki/x'>Joselodos</a>"), "Joselodos")
        self.assertEqual(b.clean_creator("Regiomontanus"), "Regiomontanus")
        self.assertEqual(b.clean_creator(""), "")

    def test_validate_flags_problems(self):
        m = self.manifest([shot("a.png", 200, 150, 80, license="CC BY 4.0"), shot("missing.png", 1, 1, 5)])
        errors, _ = b.validate(m, self.dir)
        text = "\n".join(errors)
        self.assertIn("licence", text)
        self.assertIn("file not found", text)
        errors, _ = b.validate(self.manifest([shot("a.png", 200, 150, 80)]), self.dir)
        self.assertIn("at least 2 shots", errors[0])
        errors, _ = b.validate(self.manifest([shot("a.png", 9000, 150, 80), shot("b.png", 900, 700, 200)]), self.dir)
        self.assertTrue(any("outside" in e for e in errors))
        errors, _ = b.validate(self.manifest([{"file": "a.png"}, shot("b.png", 900, 700, 200)]), self.dir)
        self.assertTrue(any("missing 'cx'" in e for e in errors))
        errors, warns = b.validate(
            self.manifest(
                [shot("a.png", 200, 150, 80, license="Non-free; not public domain"), shot("b.png", 900, 700, 200)]
            ),
            self.dir,
        )
        self.assertTrue(any("licence" in e for e in errors))

    def test_coverage_warning(self):
        # A near-full-frame circle on a square image cannot cover a 400x400 frame at r=0.28.
        circle_image(self.dir / "fill.png", (400, 400), (200, 200), 190, (200, 200, 40))
        m = self.manifest(
            [shot("fill.png", 200, 200, 190), shot("b.png", 900, 700, 200)],
            target={"cx": 0.5, "cy": 0.5, "r": 0.28},
        )
        errors, warnings = b.validate(m, self.dir)
        self.assertFalse(errors)
        self.assertTrue(any("does not cover" in w for w in warnings), warnings)
        m["target"] = {"cx": 0.5, "cy": 0.5, "r": 0.5}
        errors, warnings = b.validate(m, self.dir)
        self.assertFalse(errors)
        self.assertFalse(any("does not cover" in w for w in warnings), warnings)

    def test_default_target_radius(self):
        self.assertEqual(b.DEFAULT_TARGET["r"], 0.38)

    def test_frame_plan_sums(self):
        self.assertEqual(sum(b.frame_plan(7, 30, 5)), 150)
        self.assertEqual(b.frame_plan(3, 10, 1), [4, 3, 3])
        self.assertEqual(b.mid_shot_frames([13, 13, 12]), [6, 19, 32])

    def test_shape_lands_on_target(self):
        target = {"cx": 0.5, "cy": 0.5, "r": 0.25}
        for name, cx, cy, r, col in (("a.png", 200, 150, 80, (250, 40, 40)), ("b.png", 900, 700, 200, (40, 250, 40)),
                                     ("c.png", 150, 150, 20, (40, 40, 250))):
            with Image.open(self.dir / name) as im:
                frame = b.place(im, shot(name, cx, cy, r), (400, 400), target)
            self.assertEqual(frame.size, (400, 400))
            # centre pixel carries the shape colour, and a point 0.8 radii out still does; 1.3 radii out does not
            def near(p):
                return all(abs(p[i] - col[i]) < 40 for i in range(3))
            self.assertTrue(near(frame.getpixel((200, 200))), name)
            self.assertTrue(near(frame.getpixel((200 + 80, 200))), name)
            self.assertFalse(near(frame.getpixel((200 + 130, 200))), name)

    def test_cli_check_and_render(self):
        m = self.manifest([shot("a.png", 200, 150, 80), shot("b.png", 900, 700, 200), shot("c.png", 150, 150, 20)])
        mp = self.dir / "manifest.json"
        mp.write_text(json.dumps(m))
        r = subprocess.run([sys.executable, str(SCRIPT), "check", str(mp)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse((self.dir / "out.mp4").exists())
        r = subprocess.run([sys.executable, str(SCRIPT), "render", str(mp)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("review frames (mid-shot):", r.stdout)
        probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
                                "stream=nb_read_frames,width,height", "-of", "json", str(self.dir / "out.mp4")],
                               capture_output=True, text=True)
        s = json.loads(probe.stdout)["streams"][0]
        self.assertEqual((s["width"], s["height"], int(s["nb_read_frames"])), (400, 400, 30))
        credits = self.dir / "out.credits.md"
        self.assertTrue(credits.is_file())
        self.assertFalse((self.dir / "credits.md").exists())
        self.assertIn("1. t, Test, CC0.", credits.read_text())
        self.assertIn("Video: out.mp4", credits.read_text())

    def test_cli_rejects_bad_licence(self):
        m = self.manifest([shot("a.png", 200, 150, 80, license="CC BY 4.0"), shot("b.png", 900, 700, 200)])
        mp = self.dir / "manifest.json"
        mp.write_text(json.dumps(m))
        r = subprocess.run([sys.executable, str(SCRIPT), "render", str(mp)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertFalse((self.dir / "out.mp4").exists())

    def test_end_card_extends_render(self):
        m = self.manifest(
            [shot("a.png", 200, 150, 80, creator="Unknown artistUnknown artist"), shot("b.png", 900, 700, 200)],
            end_card={"text": "skillsmith.tech", "subtitle": "draft · tune · release", "seconds": 2, "bg": "#14100d", "ring": True},
        )
        mp = self.dir / "manifest.json"
        mp.write_text(json.dumps(m))
        r = subprocess.run([sys.executable, str(SCRIPT), "render", str(mp)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
                                "stream=nb_read_frames,duration", "-of", "json", str(self.dir / "out.mp4")],
                               capture_output=True, text=True)
        s = json.loads(probe.stdout)["streams"][0]
        # 3 s of shots at 10 fps = 30 frames, plus 2 s end card = 50
        self.assertEqual(int(s["nb_read_frames"]), 50)
        credits = (self.dir / "out.credits.md").read_text()
        self.assertIn("by Unknown artist,", credits)
        self.assertNotIn("Unknown artistUnknown artist", credits)
        # last frame should be the dark end card, not a placed shot
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(self.dir / "out.mp4"),
                        "-vf", "select=eq(n\\,49)", "-frames:v", "1", "-fps_mode", "passthrough",
                        str(self.dir / "end.png")], check=True)
        pix = Image.open(self.dir / "end.png").getpixel((20, 20))
        self.assertLess(sum(pix), 80, pix)  # near #14100d

    def test_preview_anchor(self):
        m = self.manifest([shot("a.png", 200, 150, 80), shot("b.png", 900, 700, 200)])
        mp = self.dir / "manifest.json"
        mp.write_text(json.dumps(m))
        r = subprocess.run([sys.executable, str(PREVIEW), str(mp)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        sheet = self.dir / "preview-anchors.png"
        self.assertTrue(sheet.is_file())
        im = Image.open(sheet)
        self.assertEqual(im.size[0] % 3, 0)  # 3-column grid for 2 shots
        # magenta ring is drawn somewhere on the first tile
        w = im.width // 3
        found = any(
            (p := im.getpixel((x, y)))[0] > 200 and p[1] < 80 and p[2] > 200
            for y in range(0, im.height, 3) for x in range(0, w, 3)
        )
        self.assertTrue(found)


if __name__ == "__main__":
    unittest.main(verbosity=2)
