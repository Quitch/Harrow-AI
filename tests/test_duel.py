import math
import unittest

import duel

UNITS = {"/pa/a/cheap.json": ("Cheap", "/pa/a/cheap.json", 50), "/pa/b/dear.json": ("Dear", "/pa/b/dear.json", 400)}
CHEAP, DEAR = UNITS


class Groups(unittest.TestCase):
    def test_the_same_metal(self):
        self.assertEqual(duel.group("cheap", 1000, UNITS), {CHEAP: 20})
        self.assertEqual(duel.group("cheap:0.6+dear:0.4", 2000, UNITS), {CHEAP: 24, DEAR: 2})

    def test_at_least_one(self):
        self.assertEqual(duel.group("dear", 100, UNITS), {DEAR: 1})

    def test_an_unknown_unit(self):
        with self.assertRaisesRegex(SystemExit, "no unit cheep"):
            duel.group("cheep", 1000, UNITS)


class Places(unittest.TestCase):
    spot = [300.0, 400.0, 0.0]

    def test_the_front_rows_face_each_other(self):
        first, second = (duel.block({CHEAP: 10}, self.spot, 100, side) for side in (1, -1))
        self.assertEqual(len(first), 10)
        middle = [[sum(point[k] for _, point in rows[:8]) / 8 for k in range(3)] for rows in (first, second)]
        self.assertAlmostEqual(math.dist(*middle), 100, delta=2)
        self.assertGreater(math.dist(first[9][1], second[9][1]), math.dist(first[1][1], second[1][1]))

    def test_every_unit_is_on_the_ground(self):
        for _, point in duel.block({CHEAP: 40}, self.spot, 100, 1):
            self.assertAlmostEqual(math.hypot(*point), 500)

    def test_each_group_stands_on_both_sides(self):
        """One side of the place can be better than the other"""
        for seat in (0, 1):
            sides, dropped = duel.drops({CHEAP: 1}, {DEAR: 1}, seat, self.spot, 100)
            self.assertEqual(sides, [{DEAR: 1}, {CHEAP: 1}] if seat else [{CHEAP: 1}, {DEAR: 1}])
            self.assertEqual([(army, path) for army, path, _ in dropped], [(seat, CHEAP), (1 - seat, DEAR)][::-1 if seat else 1])
        places = [{path: at for _, path, at in duel.drops({CHEAP: 1}, {DEAR: 1}, seat, self.spot, 100)[1]} for seat in (0, 1)]
        self.assertNotEqual(places[0][CHEAP], places[1][CHEAP])
        self.assertEqual(places[0][CHEAP], places[1][DEAR])

    def test_away_from_the_starts(self):
        planet = {"landing_zones": {"list": [[0, 0, 500]]}, "metal_spots": [[0, 10, 499.9], [500, 0, 0]]}
        self.assertEqual(duel.open_places(planet), [[500, 0, 0]])


class Outcome(unittest.TestCase):
    sides = [{CHEAP: 10}, {DEAR: 2}]

    def judge(self, *counts):
        return duel.judge([{"units": [{CHEAP: cheap}, {DEAR: dear}]} for cheap, dear in counts], self.sides, UNITS)

    def test_what_the_winner_keeps(self):
        self.assertEqual(self.judge((0, 0), (10, 2), (6, 1), (4, 0), (9, 0)), 0.4)
        self.assertEqual(self.judge((10, 2), (0, 1)), -0.5)

    def test_nobody_is_beaten(self):
        self.assertEqual(self.judge((10, 2), (10, 1)), 0.5)

    def test_a_group_that_never_arrived(self):
        self.assertIsNone(self.judge((0, 0), (5, 2)))
        self.assertIsNone(self.judge())


class Table(unittest.TestCase):
    def test_every_pair_from_both_seats(self):
        self.assertEqual(duel.fights(["a", "b", "c"], [], 1), [(x, y, 0, seat) for x, y in (("a", "b"), ("a", "c"), ("b", "c")) for seat in (0, 1)])
        self.assertEqual(duel.fights(["a"], ["x"], 2), [("a", "x", place, seat) for place in (0, 1) for seat in (0, 1)])

    def test_a_pair_reads_both_ways(self):
        found = {("a", "b"): [0.5, 0.3]}
        rows = duel.lines(found, ["a", "b"], ["a", "b"])
        self.assertIn("+0.40", rows[1])
        self.assertIn("-0.40", rows[2])


if __name__ == "__main__":
    unittest.main()
