import json
from pathlib import Path
import subprocess
import sys
import unittest

from pixel_fit import fit


class PixelFitTests(unittest.TestCase):
    def cli(self, *args):
        return subprocess.run([sys.executable, str(Path(__file__).with_name("pixel_fit.py")),
                               *args], capture_output=True, text=True)

    def test_exact(self):
        self.assertEqual(fit((320, 180), (1920, 1080))["borders"],
                         dict(left=0, right=0, top=0, bottom=0))

    def test_non_integer_fit(self):
        self.assertEqual(fit((320, 180), (1366, 768)), {
            "scale": 4, "viewport": dict(width=1280, height=720, x=43, y=24),
            "borders": dict(left=43, right=43, top=24, bottom=24),
        })

    def test_odd_borders(self):
        self.assertEqual(fit((100, 100), (201, 203))["borders"],
                         dict(left=0, right=1, top=1, bottom=2))

    def test_height_can_limit_scale(self):
        self.assertEqual(fit((320, 180), (1920, 359))["scale"], 1)

    def test_json_cli(self):
        result = self.cli("320X180", "1920x1080", "--json")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["scale"], 6)

    def test_text_cli(self):
        result = self.cli("320x180", "1366x768")
        self.assertEqual(result.returncode, 0)
        self.assertIn("4x -> 1280x720 at (43, 24)", result.stdout)

    def test_too_small_cli(self):
        result = self.cli("320x180", "319x1080", "--json")
        self.assertEqual(result.returncode, 1)
        self.assertIn("does not fit", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_bad_dimensions(self):
        for invalid in ("0x180", "320x000", "-1x180", "320.5x180", "320", "320x180x1"):
            with self.subTest(invalid=invalid):
                result = self.cli("--", invalid, "1920x1080")
                self.assertEqual(result.returncode, 2)
                self.assertIn("positive WIDTHxHEIGHT", result.stderr)


if __name__ == "__main__":
    unittest.main()
