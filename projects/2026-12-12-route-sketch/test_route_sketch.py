import unittest

from route_sketch import draw_route, find_route, parse_map


class RouteSketchTests(unittest.TestCase):
    def test_avoids_expensive_shortcut(self):
        rows, start, goal = parse_map("S99G\n....")
        cost, path = find_route(rows, start, goal)
        self.assertEqual(cost, 5)
        self.assertEqual(len(path) - 1, 5)
        self.assertEqual(draw_route(rows, path), "S99G\n****")

    def test_walls_and_no_diagonal_movement(self):
        self.assertIsNone(find_route(*parse_map("S#\n#G")))

    def test_goal_adjacent(self):
        self.assertEqual(find_route(*parse_map("SG")), (1, ((0, 0), (0, 1))))

    def test_shorter_route_wins_when_costs_tie(self):
        self.assertEqual(find_route(*parse_map("S3G\n...")), (4, ((0, 0), (0, 1), (0, 2))))

    def test_bad_shape_and_markers(self):
        for text in ("", "S.G\n..", "S.GS", "...G"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_map(text)

    def test_invalid_tile_reports_coordinates(self):
        with self.assertRaisesRegex(ValueError, "row 2, column 2"):
            parse_map("S.G\n.?.")
