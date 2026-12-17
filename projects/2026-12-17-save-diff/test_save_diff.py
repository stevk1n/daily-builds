import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from save_diff import changes


class SaveDiffTests(unittest.TestCase):
    def test_ignores_key_order(self):
        self.assertEqual(list(changes({"a": 0, "b": 1}, {"b": 1, "a": 0})), [])

    def test_distinguishes_null_and_missing(self):
        self.assertEqual(list(changes({"old": None}, {"new": None})), [
            {"type": "added", "path": "/new", "after": None},
            {"type": "removed", "path": "/old", "before": None},
        ])

    def test_escapes_pointer(self):
        self.assertEqual(list(changes({"a/b~": 1}, {"a/b~": 2}))[0]["path"], "/a~1b~0")

    def test_list_indices(self):
        diff = list(changes({"bag": ["ore", "wood"]}, {"bag": ["gem"]}))
        self.assertEqual([(x["type"], x["path"]) for x in diff],
                         [("changed", "/bag/0"), ("removed", "/bag/1")])
        self.assertEqual(list(changes([], [None])),
                         [{"type": "added", "path": "/0", "after": None}])

    def test_type_changes(self):
        self.assertEqual(list(changes(True, 1)),
                         [{"type": "changed", "path": "", "before": True, "after": 1}])

    def run_cli(self, left, right):
        script = Path(__file__).with_name("save_diff.py")
        with tempfile.TemporaryDirectory() as directory:
            a, b = (Path(directory) / name for name in ("a.json", "b.json"))
            a.write_text(left, encoding="utf-8")
            b.write_text(right, encoding="utf-8")
            result = subprocess.run([sys.executable, str(script), str(a), str(b)],
                                    capture_output=True, text=True, check=False)
            self.assertEqual(a.read_text(encoding="utf-8"), left)
            self.assertEqual(b.read_text(encoding="utf-8"), right)
            return result

    def test_cli_no_difference(self):
        result = self.run_cli('{"coins":1}', '{ "coins": 1 }')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), [])

    def test_cli_changes(self):
        result = self.run_cli('{"coins":1}', '{"coins":2}')
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(json.loads(result.stdout)[0]["after"], 2)

    def test_cli_invalid(self):
        for invalid in ('{"a":1,"a":2}', '{"a": NaN}', '{', '1e999'):
            with self.subTest(invalid=invalid):
                result = self.run_cli("null", invalid)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn("save diff:", result.stderr)
