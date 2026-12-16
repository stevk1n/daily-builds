import unittest
from caption_check import check


def cue(n, start, end, caption):
    return f"{n}\n00:00:{start} --> 00:00:{end}\n{caption}"


class CaptionTests(unittest.TestCase):
    def test_touching_cues_with_windows_line_endings(self):
        text = cue(1, "00,000", "02,000", "<i>Hello</i>") + "\n\n" + cue(2, "02,000", "04,000", "Bye")
        self.assertEqual(check(text.replace("\n", "\r\n")), [])

    def test_nested_overlap(self):
        text = "\n\n".join((cue(1, "00,000", "10,000", "one"),
                            cue(2, "02,000", "03,000", "two"),
                            cue(3, "04,000", "05,000", "three")))
        self.assertIn((3, "overlaps cue 1 by 1000 ms"), check(text))

    def test_bad_duration(self):
        self.assertEqual(check(cue(1, "02,000", "01,000", "x")), [(1, "end must be after start")])

    def test_readability(self):
        messages = check(cue(1, "00,000", "00,100", "<b>Hello</b> world"), max_width=7)
        self.assertEqual(len(messages), 2)
        self.assertIn("110.0 chars/s", messages[1][1])

    def test_malformed_timestamp(self):
        with self.assertRaisesRegex(ValueError, "invalid SRT time range"):
            check(cue(1, "60,000", "02,000", "Hi"))

    def test_empty_input(self):
        with self.assertRaisesRegex(ValueError, "no captions"):
            check(" \n")

    def test_out_of_order_without_overlap(self):
        text = cue(1, "05,000", "06,000", "Later") + "\n\n" + cue(2, "01,000", "02,000", "Earlier")
        self.assertEqual(check(text), [(2, "starts before the previous cue")])
