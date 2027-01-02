import contextlib
import copy
import io
import json
import os
import tempfile
import unittest

import lint
from .fake_game import COMMANDER, UNITS, VOCABULARY

POOL = {"test_type": "UnitPoolCount", "unit_type_string0": "Tank & Mobile", "compare0": ">=", "value0": 3}
GOOD = {
    "unit_maps/units": {"unit_map": {
        **{key: {"spec_id": UNITS + "land/mine/mine.json"} for key in lint.ENGINE_KEYS},
        "Works": {"spec_id": UNITS + "land/works/works.json"}, "Tank": {"spec_id": UNITS + "land/tank/tank.json"},
        "Silo": {"spec_id": UNITS + "land/silo/silo.json"}, "Missile": {"spec_id": UNITS + "land/silo/silo_ammo.json"},
        "Boss": {"unit_types": "Commander"}, "Hands": {"unit_types": "Fabber & Mobile"}}},
    "platoon_templates/hosts": {"platoon_templates": {"Host": {"units": [
        {"unit_types": "Tank & Mobile - Fabber", "min_count": 1, "max_count": 9, "squad": "General"}]}}},
    "fabber_builds/hands": {"build_list": [{
        "name": "Works", "to_build": "Works", "builders": ["Boss", "Hands"], "priority": 9, "instance_count": 1,
        "placement_rules": {"placement_type": "FromBaseCenter", "unit_count_rules": [{"unit_type_string": "Factory | Fabber", "range": 60}],
                            "threat": {"influence_type": "AntiSurface"}},
        "build_conditions": [[{"test_type": "CanFindPlaceToBuild", "string0": "Works"}, {"test_type": "CanDeployLandFromBase", "boolean": True}]]},
        {"name": "Silo", "to_build": "Silo", "builders": ["Hands"], "priority": 9, "instance_count": 1, "build_conditions": [[]]}]},
    "factory_builds/works": {"build_list": [
        {"name": "Tank", "to_build": "Tank", "builders": ["Works"], "priority": 5, "instance_count": -1, "build_conditions": [[]]},
        {"name": "Missile", "to_build": "Missile", "builders": ["Silo"], "priority": 5, "instance_count": -1, "build_conditions": [[]]}]},
    "platoon_builds/hosts": {"build_list": [{
        "name": "Host", "to_build": "Host", "priority": 5, "instance_count": -1, "task_type": "LandAttack", "build_conditions": [[
            POOL, {"test_type": "CanAttackWithPoolUnits", "string0": "WL_AnySurface"},
            {"test_type": "PlanetThreat", "string0": "Land", "compare0": "<", "value0": 1}]]}]},
}


def problems(change=None):
    """What lint says about the good tree after change(tree)"""
    tree = copy.deepcopy(GOOD)
    if change:
        change(tree)
    with tempfile.TemporaryDirectory() as folder:
        for name, content in {"personality": {"ai_path": "/pa/ai_x"}, **{"pa/ai_x/" + name: content for name, content in tree.items()}}.items():
            path = os.path.join(folder, name + ".json")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf8") as f:
                json.dump(content, f)
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            failed = lint.main(folder)
    return failed, said.getvalue()


def entry(tree, folder):
    return next(content for name, content in tree.items() if name.startswith(folder + "_builds"))["build_list"][0]


def test_of(tree, folder, index):
    return entry(tree, folder)["build_conditions"][0][index]


class Verdicts(unittest.TestCase):
    def test_a_good_tree(self):
        self.assertEqual(problems()[0], 0, problems()[1])

    def test_each_mistake_is_named(self):
        units = lambda t: t["unit_maps/units"]["unit_map"]
        squad = lambda t: t["platoon_templates/hosts"]["platoon_templates"]["Host"]["units"][0]
        cases = {
            "nothing builds its factory": lambda t: t["fabber_builds/hands"]["build_list"].pop(),
            "engine key missing": lambda t: units(t).pop("ControlModule"),
            "unit map exiles needs both extractors": lambda t: units(t).update(ExilesBasicMetalExtractor=units(t)["BasicMetalExtractor"]),
            "no such unit": lambda t: units(t)["Tank"].update(spec_id="/pa/units/none.json"),
            "unknown types": lambda t: units(t)["Hands"].update(unit_types="Fabbers"),
            "matches no unit": lambda t: units(t)["Hands"].update(unit_types="Fabber & Tank"),
            "malformed expression": lambda t: units(t)["Hands"].update(unit_types="Fabber &"),
            "squad keys": lambda t: squad(t).update(size=3),
            "Host squad": lambda t: squad(t).update(squad="Loose"),
            "no Mobile": lambda t: squad(t).update(unit_types="Tank"),
            "keys {": lambda t: entry(t, "fabber").update(colour="red"),
            "priority 0": lambda t: entry(t, "fabber").update(priority=0),
            "no instance_count": lambda t: entry(t, "fabber").pop("instance_count"),
            "task Dance": lambda t: entry(t, "fabber").update(task_type="Dance"),
            "a Commander cannot carry out AreaBuild": lambda t: entry(t, "fabber").update(task_type="AreaBuild"),
            "base_sort": lambda t: entry(t, "fabber").update(base_sort="Random"),
            "builder Nobody": lambda t: entry(t, "fabber")["builders"].append("Nobody"),
            "to_build Castle": lambda t: entry(t, "fabber").update(to_build="Castle"),
            "imperial_delta.json cannot build Silo": lambda t: entry(t, "fabber").update(to_build="Silo"),
            "no builder can build": lambda t: entry(t, "factory").update(to_build="Works"),
            "template Horde": lambda t: entry(t, "platoon").update(to_build="Horde"),
            "platoon with builders": lambda t: entry(t, "platoon").update(builders=["Works"]),
            "factory placement": lambda t: entry(t, "factory").update(placement_rules={}),
            "placement_type": lambda t: entry(t, "fabber")["placement_rules"].update(placement_type="Moon"),
            "placement keys": lambda t: entry(t, "fabber")["placement_rules"].update(moon=1),
            "range over 200": lambda t: entry(t, "fabber")["placement_rules"]["unit_count_rules"][0].update(range=201),
            "influence": lambda t: entry(t, "fabber")["placement_rules"]["threat"].update(influence_type="Fear"),
            "test Luck": lambda t: test_of(t, "platoon", 0).update(test_type="Luck"),
            "condition keys": lambda t: test_of(t, "platoon", 0).update(luck=1),
            "without compare0": lambda t: test_of(t, "platoon", 0).pop("value0"),
            "without boolean": lambda t: test_of(t, "fabber", 1).pop("boolean"),
            "uses the builder": lambda t: entry(t, "platoon")["build_conditions"].append([{"test_type": "CanFindPlaceToBuild", "string0": "Host"}]),
            "CanFindPlaceToBuild Silo": lambda t: test_of(t, "fabber", 0).update(string0="Silo"),
            "pool count without Mobile": lambda t: test_of(t, "platoon", 0).update(unit_type_string0="Tank"),
            "CanAttackWithPoolUnits WL_Moon": lambda t: test_of(t, "platoon", 1).update(string0="WL_Moon"),
            "PlanetThreat Fear": lambda t: test_of(t, "platoon", 2).update(string0="Fear")}
        for said, change in cases.items():
            with self.subTest(said):
                failed, text = problems(change)
                self.assertEqual(failed, 1)
                self.assertIn(said, text)

    def test_another_buildings_room_needs_the_items_own_test_beside_it(self):
        other = {"test_type": "CanFindPlaceToBuild", "string0": "Silo"}
        self.assertEqual(problems(lambda t: entry(t, "fabber")["build_conditions"][0].append(other))[0], 0)
        self.assertEqual(problems(lambda t: entry(t, "fabber")["build_conditions"].append([other]))[0], 1)

    def test_only_one_commander_speaks_for_all(self):
        text = problems(lambda t: entry(t, "fabber").update(to_build="Silo"))[1]
        self.assertIn(COMMANDER.split("/")[-1], text)
        self.assertNotIn("other.json", text)

    def test_a_faction_tree_knows_the_faction(self):
        def join(tree):
            tree["unit_maps/units"]["unit_map"]["LgTank"] = {"spec_id": UNITS + "land/l_tank/l_tank.json"}
            test_of(tree, "platoon", 0)["unit_type_string0"] = "Tank & Mobile & Custom1"
        self.assertEqual(problems(join)[0], 0)   # its missile is in the unit list, and no unit's buildable_types cover it


class Expressions(unittest.TestCase):
    def test_matches(self):
        types = {"Tank", "Mobile", "Land"}
        for text, fits in (("Tank", True), ("Bot", False), ("Tank & Bot", False), ("Tank | Bot", True), ("Bot | Tank & Mobile", True), ("Tank - Land", False),
                           ("Tank - Air", True), ("(Bot | Tank) & Land", True), ("Tank & (Air | Bot)", False), ("(Tank - (Bot | Air)) & Mobile", True)):
            with self.subTest(text):
                self.assertEqual(lint.matches(text, types), fits)

    def test_malformed(self):
        for good in ("Tank", "Tank & Land - Scout", "((Tank | Bot) & Land) | (Fabber - Air)", " Tank|Bot "):
            self.assertFalse(lint.malformed(good), good)
        for bad in ("", "Land Tank", "(Land & Tank", "Land &", "Land)", "& Land", "Land ; Tank", "()", "Land - (Tank | )"):
            self.assertTrue(lint.malformed(bad), bad)

    def test_vocabulary(self):
        words = lint.Vocabulary(VOCABULARY)
        self.assertIn("LandAttack", words.tasks)
        self.assertIn("uses the builder", words.reads["CanFindPlaceToBuild"])
