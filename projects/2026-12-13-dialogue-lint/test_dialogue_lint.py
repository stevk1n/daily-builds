import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from dialogue_lint import lint, main


class GraphTests(unittest.TestCase):
    def test_branching_and_optional_loop(self):
        self.assertEqual(lint({"start": "intro", "nodes": {
            "intro": ["ask", "leave"], "ask": ["intro", "leave"], "leave": [],
        }}), [])

    def test_missing_target_is_not_an_ending(self):
        self.assertEqual(lint({"start": "intro", "nodes": {"intro": ["typo"]}}), [
            "Missing scene: 'intro' points to 'typo'", "No path to an ending: 'intro'",
        ])

    def test_unreachable_ending(self):
        self.assertEqual(lint({"start": "intro", "nodes": {"intro": [], "hidden": []}}),
                         ["Unreachable scene: 'hidden'"])

    def test_branch_into_trap_with_other_good_ending(self):
        self.assertEqual(lint({"start": "intro", "nodes": {
            "intro": ["trap", "end"], "trap": ["trap"], "end": [],
        }}), ["No path to an ending: 'trap'"])

    def test_large_graph_is_iterative(self):
        nodes = {str(i): [str(i + 1)] for i in range(2000)}
        nodes["2000"] = []
        self.assertEqual(lint({"start": "0", "nodes": nodes}), [])

    def test_invalid_schema(self):
        for data in (None, {"start": [], "nodes": {"a": []}},
                     {"start": "a", "nodes": {"a": "oops"}},
                     {"start": "a", "nodes": {"a": [None]}}):
            with self.subTest(data=data), self.assertRaises(ValueError):
                lint(data)

    def test_cli_statuses_and_duplicate_keys(self):
        cases = [
            ('{"start":"a","nodes":{"a":[]}}', 0, 'OK:', ''),
            ('{"start":"a","nodes":{"a":["x"]}}', 1, 'Missing scene', ''),
            ('{"start":"a","nodes":{"a":[],"a":[]}}', 2, '', 'Duplicate JSON key'),
            ('{', 2, '', 'Invalid input'),
        ]
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'graph.json'
            for body, code, out, err in cases:
                with self.subTest(body=body):
                    path.write_text(body, encoding='utf-8')
                    stdout, stderr = io.StringIO(), io.StringIO()
                    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                        self.assertEqual(main([str(path)]), code)
                    self.assertIn(out, stdout.getvalue())
                    self.assertIn(err, stderr.getvalue())


if __name__ == '__main__':
    unittest.main()
