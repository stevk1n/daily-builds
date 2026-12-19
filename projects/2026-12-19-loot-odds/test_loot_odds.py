import csv
from fractions import Fraction
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from loot_odds import load_table, odds, percent


class LootOddsTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "table.csv"

    def cli(self, *args):
        return subprocess.run([sys.executable, str(Path(__file__).with_name("loot_odds.py")),
                               str(self.path), *args], capture_output=True, text=True)

    def test_two_rolls(self):
        self.assertEqual(odds(1, 2, 2), (Fraction(1, 2), Fraction(3, 4), Fraction(1, 4)))

    def test_zero_rolls(self):
        self.assertEqual(odds(1, 1, 0), (1, 0, 1))

    def test_certainty(self):
        self.assertEqual(odds(7, 7, 2), (1, 1, 0))

    def test_extreme_display(self):
        self.assertEqual(percent(Fraction(1, 2) ** 1000), "<0.000001%")
        self.assertEqual(percent(1 - Fraction(1, 2) ** 1000), ">99.999999%")
        self.assertEqual(percent(Fraction(1)), "100.000000%")

    def test_csv_quote(self):
        self.path.write_text('item,weight\n"Key, brass",7\nOre,10\n', encoding="utf-8-sig")
        self.assertEqual(load_table(self.path), {"Key, brass": 7, "Ore": 10})

    def test_invalid_table(self):
        for rows in ("", "A,0\n", "A,1\nA,2\n", '"A,4\n', "A,-1\n", "A,3,4\n"):
            with self.subTest(rows=rows):
                self.path.write_text("item,weight\n" + rows, encoding="utf-8")
                with self.assertRaises((ValueError, csv.Error)):
                    load_table(self.path)

    def test_cli(self):
        self.path.write_text("item,weight\nKey,5\nOre,95\n", encoding="utf-8")
        r = self.cli("Key", "--attempts", "20")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("At least one in 20: 64.151408%", r.stdout)
        self.assertIn("None in 20: 35.848592%", r.stdout)

    def test_cli_errors(self):
        self.path.write_text("item,weight\nKey,5\n", encoding="utf-8")
        for args in (("Gem",), ("Key", "--attempts", "1001"), ("Key", "--attempts", "-1")):
            with self.subTest(args=args):
                self.assertEqual(self.cli(*args).returncode, 2)


if __name__ == "__main__":
    unittest.main()
