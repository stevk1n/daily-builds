import contextlib
import io
import sqlite3
import unittest

from query_quest import check, main, query


class QueryQuestTests(unittest.TestCase):
    def test_filter_and_order(self):
        self.assertTrue(check(1, "SELECT player, seconds FROM runs "
                                 "WHERE cleared AND seconds < 45 ORDER BY seconds")[0])

    def test_wrong_order(self):
        self.assertFalse(check(1, "SELECT player, seconds FROM runs "
                                  "WHERE cleared AND seconds < 45 ORDER BY seconds DESC")[0])

    def test_join_accepts_alternate_order(self):
        self.assertTrue(check(2, "SELECT title, player FROM builds JOIN runs "
                                 "ON builds.id = build_id WHERE cleared = 1 ORDER BY player DESC")[0])

    def test_group_includes_unplayed_build(self):
        self.assertTrue(check(3, "SELECT title, COUNT(runs.id) FROM builds "
                                 "LEFT JOIN runs ON builds.id = build_id GROUP BY builds.id")[0])
        self.assertFalse(check(3, "SELECT title, COUNT(*) FROM builds "
                                  "LEFT JOIN runs ON builds.id = build_id GROUP BY builds.id")[0])

    def test_rejects_non_read_actions(self):
        with self.assertRaises(sqlite3.DatabaseError):
            query("DELETE FROM runs")
        with self.assertRaises(sqlite3.DatabaseError):
            query("ATTACH DATABASE ':memory:' AS scratch")
        self.assertEqual(query("SELECT COUNT(*) FROM runs"), ((5,),))

    def test_limits_results(self):
        with self.assertRaisesRegex(ValueError, "100 rows"):
            query("SELECT a.id FROM runs a CROSS JOIN runs b CROSS JOIN runs c")

    def test_cli_outcomes(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(main([]), 0)
            self.assertEqual(main(["1", "SELECT player, seconds FROM runs "
                                      "WHERE cleared AND seconds < 45 ORDER BY seconds"]), 0)
            self.assertEqual(main(["1", "SELECT title FROM builds"]), 1)
            self.assertEqual(main(["1", "not SQL"]), 2)
        self.assertIn("Correct!", output.getvalue())


if __name__ == "__main__":
    unittest.main()
