import io
from pathlib import Path
import subprocess
import sys
import unittest

from frame_budget import frame_times, analyse


class Tests(unittest.TestCase):
    def parse(self, text):
        return frame_times(io.StringIO(text))

    def test_read_extra_columns(self):
        self.assertEqual(self.parse("map,frame_ms\na,5\nb,7.5\n"), [5, 7.5])

    def test_reject_bad_input(self):
        for text in ("other\n4\n", "frame_ms,frame_ms\n2,3\n", "frame_ms\n",
                     "frame_ms\nnan\n", "frame_ms\ninf\n", "frame_ms\n0\n",
                     "map,frame_ms\nmap-one\n"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.parse(text)

    def test_ranges_and_boundary(self):
        self.assertEqual(analyse([20, 30, 16, 40, 16, 21, 22], 16)[2],
                         [(1, 2), (4, 4), (6, 7)])

    def test_percentile_uses_nearest_rank(self):
        self.assertEqual(analyse(list(range(1, 21)), 100)[:2], (10.5, 19))

    def test_one_frame_and_no_hitches(self):
        self.assertEqual(analyse([10], 10), (10, 10, []))

    def test_cli_example(self):
        root = Path(__file__).resolve().parent
        p = subprocess.run([sys.executable, "frame_budget.py", "example.csv", "--fps", "60"],
                           cwd=root, text=True, capture_output=True, check=True)
        self.assertIn("Over budget: 3/6 (50.0%)", p.stdout)
        self.assertIn("2-3, 6", p.stdout)


if __name__ == "__main__":
    unittest.main()
