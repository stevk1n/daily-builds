from pathlib import Path
import tempfile
import unittest

from locale_lens import compare, read_table


class LocaleLensTests(unittest.TestCase):
    def test_reordered_placeholders_and_literal_braces(self):
        self.assertEqual(compare({"a": "{player} {{ok}} {count}"},
                                 {"a": "{count} {player}"}), [])

    def test_placeholder_multiplicity(self):
        self.assertIn("placeholder mismatch", compare({"a": "{x} {x}"}, {"a": "{x}"})[0][1])

    def test_missing_extra_and_blank(self):
        self.assertEqual(compare({"a": "A", "b": "B"}, {"b": " ", "c": "C"}),
                         [("a", "missing translation"), ("b", "blank translation"),
                          ("c", "extra translation")])

    def test_invalid_even_if_other_key_missing(self):
        issues = compare({"a": "Hello {"}, {"b": "{player.name}"})
        self.assertTrue(any("invalid source" in msg for _, msg in issues))
        self.assertTrue(any("invalid target" in msg for _, msg in issues))

    def test_duplicate_keys_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "strings.json"
            path.write_text('{"a":"A","a":"B"}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate key"):
                read_table(path)

    def test_non_string_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "strings.json"
            path.write_text('{"a":3}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "flat JSON"):
                read_table(path)
