import contextlib
import io
import unittest

import stats
from .fake_game import COMMANDER, UNITS

TANK = UNITS + "land/tank/tank.json"


class Specs(unittest.TestCase):
    def test_a_spec_takes_what_its_base_has(self):
        tank = stats.res(TANK)
        self.assertEqual(tank["max_health"], 10)
        self.assertEqual(tank["navigation"], {"move_speed": 12, "turn_speed": 90})

    def test_the_game_wins_over_a_faction(self):
        self.assertEqual(stats.load(TANK)["build_metal_cost"], 150)
        self.assertEqual(stats.load(UNITS + "land/l_tank/l_tank.json")["build_metal_cost"], 200)

    def test_a_missing_spec_is_empty(self):
        self.assertEqual(stats.load("/pa/units/none.json"), {})

    def test_a_faction_list_holds_only_its_own(self):
        self.assertEqual(stats.unit_list("legion"), [UNITS + "land/l_tank/l_tank.json", UNITS + "land/silo/silo_ammo.json"])


class Table(unittest.TestCase):
    def test_weapons_add_up(self):
        row = dict(zip(stats.COLUMNS, stats.row(TANK)))
        self.assertEqual((row["damage"], row["range"], row["layers"]), (75, 150, ["LandHorizontal"]))

    def test_build_arm(self):
        row = dict(zip(stats.COLUMNS, stats.row(UNITS + "land/fabber/fabber.json")))
        self.assertEqual((row["build_metal"], row["build_energy"], row["makes_energy"], row["uses_energy"]), (10, 500, 1, 2))

    def test_written_and_read_back(self):
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            stats.main()
        table = stats.table()
        self.assertIn("tank metal=150", said.getvalue())
        self.assertIn(COMMANDER, table)
        self.assertNotIn(UNITS + "commanders/other/other.json", table)
        self.assertEqual(stats.worth({TANK: 2, COMMANDER: 1, "/pa/units/none.json": 5}, table), 300)
