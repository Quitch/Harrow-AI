import json
import os
import tempfile
import unittest

import build
import races
from conditions import count, entry, ratio, rules

ALL = "legion+bugs+exiles"
EVERY_OPTION = {"blue": "3", "cramp": "0.65", "crowd": "2", "crowd_safe": "1.0", "pads": "4", "yard": "1", "silo": "2", "won_silo": "2", "float_silo": "2",
                "cross2": "2", "sea_fab": "3", "probe": "1", "grab": "0.9", "kill": "0.5", "calm": "250", "fab_safe": "1.2", "lake": "0.1", "dash": "1",
                "fly": "1", "picket": "2", "swift": "1", "swift_n": "2", "wave": "0.5"}
NOTHING = dict.fromkeys(("fab_free", "vfab", "late", "fall", "sink", "shore", "won_cannon", "swim", "step2", "gate_any", "crowd", "umb", "anti", "sky",
                         "recon", "grid", "deep_com", "deep_area", "adv_mex"), "0")


def make(**given):
    params, factions = build.settle(given)
    parts = build.lists(params)
    for race in params["races"].split("+") if params["races"] else ():
        races.add(race, build.lists({**params, **races.RACES[race]["params"], **factions.get(race, {})}), *parts[:3])
    return parts


def named(entries):
    return {item["name"].replace("Harrow ", "", 1): item for item in entries}


class Whole(unittest.TestCase):
    """Rules that hold for every tree, whatever the settings"""

    def check_tree(self, parts):
        units, fabbers, factories, platoons, templates = parts
        for item in fabbers + factories:
            with self.subTest(item["name"]):
                self.assertLessEqual(set(item["builders"]), set(units))
                self.assertGreater(item["priority"], 0)
                if "to_build" in item:
                    self.assertIn(item["to_build"], units)
                if item.get("task_type") == "AreaBuild":
                    self.assertFalse([b for b in item["builders"] if "Commander" in b])
        for item in fabbers:
            for test in (t for g in item["build_conditions"] for t in g if t["test_type"] == "CanFindPlaceToBuild"):
                self.assertEqual(test["string0"], item["to_build"])
        for item in platoons:
            self.assertIn(item["to_build"], templates)
        for entries in (fabbers, factories, platoons):
            names = [item["name"] for item in entries]
            self.assertEqual(len(names), len(set(names)), "two entries share a name")

    def test_defaults(self):
        self.check_tree(make())

    def test_every_option_on(self):
        self.check_tree(make(**EVERY_OPTION))

    def test_every_option_off(self):
        self.check_tree(make(**NOTHING))

    def test_factions(self):
        self.check_tree(make(races=ALL))
        self.check_tree(make(races=ALL, **EVERY_OPTION))

    def test_only_used_templates(self):
        for given in ({}, EVERY_OPTION, NOTHING):
            parts = make(**given)
            self.assertEqual(set(parts[4]), {item["to_build"] for item in parts[3]})


class Options(unittest.TestCase):
    def test_options_add_their_entries(self):
        added = {"blue": "Opening Works Sea 2", "cramp": "Cramped Tank Works", "pads": "Pad Field", "yard": "Orbit Yard", "silo": "Silo", "won_silo": "Silo Won",
                 "float_silo": "Silo Float"}
        before = named(make()[1])
        for option, name in added.items():
            with self.subTest(option):
                self.assertNotIn(name, before)
                self.assertIn(name, named(make(**{option: "2"})[1]))

    def test_one_missile_entry_for_any_silo(self):
        rockets = [item for item in make(silo="2", won_silo="1", float_silo="1")[2] if item["to_build"] == "HwRocket"]
        self.assertEqual(len(rockets), 1)

    def test_blue_limits_air_fabbers_on_water(self):
        dry, blue = (named(make(blue=b)[2])["Air Hands"]["build_conditions"] for b in ("0", "3"))
        self.assertEqual(len(blue), 2 * len(dry) + 1)

    def test_lake_limits_sea_works_and_warships(self):
        parts = make(lake="0.1", blue="3")
        for item in parts[1] + parts[2]:
            made = item.get("to_build", "")
            if made in ("BasicNavalFactory", "HwNarwhal", "HwBarracuda", "HwOrca", "HwLeviathan"):
                with self.subTest(item["name"]):
                    tests = [json.dumps(group) for group in item["build_conditions"]]
                    small, share, navy = (sum(mark in group for group in tests) for mark in (
                        '"compare0": "<", "value0": 6', '"unit_type_string0": "Naval & Mobile & Offense", "unit_type_string1": "(Tank', '"string0": "Naval"'))
                    self.assertTrue(small and share and navy)

    def test_age_is_another_way_to_the_advanced_factory(self):
        groups = [len(named(make(age=age)[1])["Heavy Works"]["build_conditions"]) for age in ("0", "16")]
        self.assertEqual(groups, [1, 2])

    def test_grab_counts_the_army_and_not_the_pool(self):
        parts = make(grab="0.9", grab_n="8")
        self.assertNotIn("UnitPoolCount", [test["test_type"] for test in named(parts[3])["Grab"]["build_conditions"][0]])
        self.assertEqual(8, parts[4]["HarrowGrab"]["units"][0]["min_count"])

    def test_squads(self):
        squads = {name: [row["squad"] for row in make(**given)[4]["HarrowBand"]["units"]]
                  for name, given in (("plain", {}), ("dash", {"dash": "1"}), ("stand", {"stand": "1"}))}
        self.assertEqual((squads["plain"][0], squads["stand"][0], squads["dash"][:2]), ("General", "Close", ["General", "Fast"]))

    def test_deep_mine_task(self):
        self.assertEqual(named(make()[1])["Deep Mine"]["task_type"], "AreaBuild")
        self.assertNotIn("task_type", named(make(deep_area="0")[1])["Deep Mine"])
        self.assertNotIn("task_type", named(make()[1])["Deep Mine Commander"])

    def test_probes_never_form_and_never_match_a_real_test(self):
        plain, probed = make()[3], make(probe="1")[3]
        probes = probed[len(plain):]
        self.assertTrue(probes)
        real = [json.dumps(t, sort_keys=True) for item in plain for g in item["build_conditions"] for t in g]
        for item in probes:
            test, never = item["build_conditions"][0]
            self.assertEqual((never["test_type"], never["value0"]), ("PlanetCount", 50000))
            self.assertNotIn(json.dumps({k: v for k, v in test.items() if k != "debug"}, sort_keys=True), real)


class Factions(unittest.TestCase):
    def setUp(self):
        self.units, self.fabbers, self.factories = make(races=ALL)[:3]

    def test_a_faction_builds_its_own(self):
        self.assertEqual(self.units["HwLgAnt"]["spec_id"], races.RACES["legion"]["units"]["HwAnt"])
        self.assertEqual(named(self.factories)["Lg Ant"]["builders"], ["HwLgBasicVehicleFactory"])

    def test_types_carry_the_faction_mark(self):
        for tag, race in (("Lg", "legion"), ("Bg", "bugs"), ("Ex", "exiles")):
            mark = races.RACES[race]["mark"]
            self.assertIn(mark, self.units["Hw%sFabs" % tag]["unit_types"])
            own = [item for item in self.fabbers if item["name"].startswith("Harrow %s " % tag)]
            self.assertTrue(own)
            self.assertNotIn("Custom58", json.dumps(own))

    def test_missing_roles_leave_entries_out(self):
        self.assertNotIn("HwGrenadier", races.RACES["legion"]["units"])
        self.assertNotIn("Lg Grenadier", named(self.factories))

    def test_a_unit_from_another_factory(self):
        moved = races.RACES["bugs"]["units"]["HwSkitter"]
        self.assertEqual(named(self.factories)["Bg Skitter"]["builders"], ["HwBg" + moved["works"]])

    def test_bug_orbital_fabbers_make_no_extractors(self):
        for item in self.fabbers:
            if item["name"].startswith("Harrow Bg") and "MetalExtractor" in item.get("to_build", ""):
                self.assertFalse([b for b in item["builders"] if "OrbitalFab" in b])

    def test_extra_units(self):
        for unit in races.RACES["bugs"]["more"]:
            self.assertEqual(self.units["HwBg" + unit["name"]]["spec_id"], unit["unit"])
            self.assertIn("Bg " + unit["name"], named(self.factories))

    def test_a_faction_can_have_its_own_setting(self):
        _, factions = build.settle({"races": ALL, "bugs.first": "air"})
        self.assertEqual(factions, {"bugs": {"first": "air"}})


class Command(unittest.TestCase):
    def test_settings_take_the_default_type(self):
        params, _ = build.settle({"late": "3", "won": "0.5", "first": "tank"})
        self.assertEqual((params["late"], params["won"], params["first"]), (3, 0.5, "tank"))
        self.assertIsInstance(params["late"], int)

    def test_unknown_setting(self):
        with self.assertRaises(SystemExit):
            build.settle({"no_such_setting": "1"})

    def test_faction_settings_that_would_change_nothing(self):
        for given in ({"bugs.first": "tank"}, {"races": "legion", "legoin.first": "tank"}, {"races": "legion+legion"},
                      {"races": "bees"}, {"races": "legion", "legion.neural": "2"},
                      {"races": "legion", "legion.att_min": "9"}):
            with self.subTest(given), tempfile.TemporaryDirectory() as out, self.assertRaises(SystemExit):
                build.main(out, given)

    def test_debug_stays_on_the_entry(self):
        with tempfile.TemporaryDirectory() as out:
            build.main(out, {"dbg": "^Harrow Heavy Works$"})
            with open(os.path.join(out, "pa", "ai_harrow", "fabber_builds", "harrow_hands.json"), encoding="utf8") as f:
                entries = json.load(f)["build_list"]
        self.assertEqual([e["name"] for e in entries if '"debug"' in json.dumps(e)], ["Harrow Heavy Works"])

    def test_files(self):
        with tempfile.TemporaryDirectory() as out:
            build.main(out, {"races": "legion", "legion.first": "tank", "dbg": "^Harrow Ant$"})
            root = os.path.join(out, "pa", "ai_harrow")
            paths = [os.path.join(place, name) for place, _, names in os.walk(root) for name in names]
            found = sorted(os.path.relpath(path, root).replace("\\", "/") for path in paths)
            self.assertEqual(found, ["ai_config.json", "fabber_builds/harrow_hands.json", "factory_builds/harrow_works.json",
                                     "platoon_builds/harrow_hosts.json", "platoon_templates/harrow_hosts.json", "unit_maps/harrow_units.json"])
            with open(os.path.join(root, "factory_builds", "harrow_works.json"), encoding="utf8") as f:
                marked = [item["name"] for item in json.load(f)["build_list"] if item.get("debug")]
            self.assertEqual(marked, ["Harrow Ant"])
            with open(os.path.join(out, "personality.json"), encoding="utf8") as f:
                self.assertEqual(json.load(f)["ai_path"], "/pa/ai_harrow")


class Pieces(unittest.TestCase):
    def test_entry_leaves_out_what_is_not_set(self):
        bare = {"name": "Harrow A", "instance_count": 1, "priority": 5, "build_conditions": [[]], "builders": ["X"]}
        self.assertEqual(entry("A", None, 5, ["X"], [[]]), bare)

    def test_rules(self):
        near = rules(near=("Factory", 60), apart=("Defense", 45), threat=False)
        self.assertEqual([(r["compare_type"], r["range"]) for r in near["unit_count_rules"]], [(">=", 60), ("<", 45)])
        self.assertNotIn("threat", near)
        self.assertNotIn("unit_count_rules", rules())

    def test_tests(self):
        self.assertEqual(count("Tank", "<", 3)["boolean"], True)
        self.assertEqual(ratio("Tank", "Bot", ">", 0.5)["unit_type_string1"], "Bot")
