import json
from pathlib import Path
import subprocess
import sys
import unittest

from atlas_grid import make_atlas

SCRIPT = Path(__file__).with_name("atlas_grid.py")


class AtlasGridTests(unittest.TestCase):
    def test_row_major_coordinates(self):
        atlas = make_atlas(48, 32, 16, 16, prefix="walk")
        self.assertEqual((atlas["columns"], atlas["rows"]), (3, 2))
        self.assertEqual(
            atlas["frames"][3],
            {"name": "walk_003", "x": 0, "y": 16, "width": 16, "height": 16},
        )

    def test_margin_gap_and_leftover_pixels(self):
        atlas = make_atlas(42, 24, 16, 16, margin=2, gap=2)
        self.assertEqual((atlas["unused_right"], atlas["unused_bottom"]), (4, 4))
        self.assertEqual([(f["x"], f["y"]) for f in atlas["frames"]], [(2, 2), (20, 2)])

    def test_bottom_left_preserves_names_and_order(self):
        atlas = make_atlas(16, 32, 16, 16, origin="bottom-left")
        self.assertEqual([(f["name"], f["y"]) for f in atlas["frames"]],
                         [("sprite_000", 16), ("sprite_001", 0)])

    def test_bad_dimensions_and_large_output(self):
        for dims in [(16, 16, 0, 8), (8, 8, 16, 16), (200, 200, 1, 1)]:
            with self.subTest(dims=dims), self.assertRaises(ValueError):
                make_atlas(*dims)

    def test_cli_valid_json(self):
        run = subprocess.run([sys.executable, str(SCRIPT), "48", "32", "16", "16"],
                             capture_output=True, text=True, check=True)
        self.assertEqual(len(json.loads(run.stdout)["frames"]), 6)

    def test_cli_error_produces_no_json(self):
        run = subprocess.run([sys.executable, str(SCRIPT), "8", "8", "16", "16"],
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 2)
        self.assertEqual(run.stdout, "")
        self.assertIn("No complete tile", run.stderr)
