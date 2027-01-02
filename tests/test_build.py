import json
import os
import re
import runpy
import sys
import tempfile
import unittest
from unittest import mock

import build
import races
from conditions import (
    BOARDERS_2, BOMBERS, CATALYSTS, DEEP_EXTRACTORS, ENGINES, EXTRACTORS, FABBERS, FABBERS_2, FERRIES, FLAGS, FLAK, HEAVY_WORKS, HERE, HOME_ARMY, HOME_BASE, MARKS, ONE_PLANET, ORBITAL_FABBERS, TANK_WORKS, SHIELDS, SILOS, UMBRELLAS, WORKS, count, count_all,
    elsewhere, enemy_commander, enemy_ratio, energy_below, entry, in_base, metal_banked, no, ratio, rules, seen, yes)

ALL = "legion+bugs+exiles"
PLAIN = {"exiles.flag": "0", "exiles.quiet": "0", "exiles.quiet_air": "0"}   # the Exiles without the settings for an enemy on another planet, which the other factions don't all share
EVERY_OPTION = {"crowd": "2", "gate_any": "2", "probe": "2", "calm": "250", "com_near": "45", "lend_com": "0.1", "orb_lead": "2", "orb_mine": "6", "deep_first": "5", "adv_per": "0.35"}
NOTHING = dict.fromkeys(("fab_free", "vfab", "late", "fall", "sink", "shore", "won_cannon", "swim", "gate_any", "gate_first", "gate_mex", "crowd", "umb",
                         "anti", "sky", "recon", "grid", "adv_mex", "blue", "lake", "stand", "ferry", "pad_soon", "cross_go", "cross_keep", "hold2",
                         "mine_area", "fac_alone", "quiet"), "0")


def make(**given):
    return build.tree(*build.settle(given))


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

    def test_a_group_of_one_faction_takes_only_its_units(self):
        rovers = make(races=ALL)[4]["HarrowRovers"]["units"][0]["unit_types"]
        self.assertTrue(rovers.endswith("& (Custom6)"), rovers)
        self.assertNotIn("HarrowRovers", make(races="legion")[4])
        self.assertNotIn("Custom6", make(races=ALL, rovers="4")[4]["HarrowRovers"]["units"][0]["unit_types"])

    def test_one_faction_attacks_from_one_unit_on(self):
        def loners(**given):
            groups = named(make(**given)[3])["Band"]["build_conditions"]
            return [next(test for test in group if test["test_type"] == "UnitPoolCount")["unit_type_string0"] for group in groups[1:]]
        self.assertEqual(loners(races=ALL), ["(Tank | Bot) & Land & Offense & Mobile & (Custom6) - AirDefense - Scout"])
        self.assertEqual(loners(races=ALL, lone="1"), ["(Tank | Bot) & Land & Offense & Mobile - AirDefense - Scout"])
        self.assertEqual(loners(races="legion") + loners(), [])

    def test_only_used_templates(self):
        for given in ({}, EVERY_OPTION, NOTHING):
            parts = make(**given)
            self.assertEqual(set(parts[4]), {item["to_build"] for item in parts[3]})


class Options(unittest.TestCase):
    def test_options_add_their_entries(self):
        added = {"blue": "Opening Works Sea 2", "ferry": "Ferry", "gate_first": "Gate First", "com_near": "Power Ahead Beside",
                 "lend_com": "Lend a Hand Commander", "com_adv": "Lend a Hand Heavy Works", "quiet_com": "Deep Mine Commander Quiet", "quiet_cannon": "Cannon Quiet", "anti_wide": "Shield Quiet Wide",
                 "yard": "Orbit Yard", "deep_first": "Deep Mine First", "adv_per": "Heavy Works Grown"}
        for option, name in added.items():
            with self.subTest(option):
                without, given = (named(make(**{option: number})[1]) for number in ("0", "2"))
                self.assertNotIn(name, without)
                self.assertIn(name, given)

    def test_the_commander_looks_beside_itself_first(self):
        names = [item["name"] for item in make(com_near="45")[1]]
        for kind in ("Emergency", "Balance", "Ahead"):
            self.assertLess(names.index("Harrow Power %s Beside" % kind), names.index("Harrow Power " + kind))

    def test_any_fabber_can_raise_an_advanced_factory(self):
        def crew(**given):
            return named(make(races="exiles", **given)[1])["Ex Heavy Works"]["builders"]
        self.assertEqual(crew(**{"exiles.any_fab": "0", "exiles.works2": "tank"}), ["HwExTankFab", "HwExTankFab2"])
        self.assertEqual(crew(**{"exiles.works2": "tank"}), ["HwExTankFab", "HwExTankFab2", "HwExBotFab", "HwExAirFab"])

    def test_one_planet_has_its_own_factory_limit(self):
        shared, own = (named(make(fac_alone=share, quiet="0")[1])["Tank Works"]["build_conditions"] for share in ("0", "0.45"))
        self.assertEqual((len(shared), len(own)), (1, 2))
        self.assertEqual([t["value0"] for t in own[1] if t["test_type"] == "PlanetCount"], [2])

    def test_limits_that_count_only_on_one_planet(self):
        for setting, name in (("adv_one", "Heavy Works"), ("late_one", "Late Tank Works")):
            groups = named(make(**{setting: "17", "quiet": "0"})[1])[name]["build_conditions"]
            limited = [any(t.get("value0") == 17 for t in g) for g in groups]
            alone = [any(t["test_type"] == "PlanetCount" and t["compare0"] == "<" for t in g) for g in groups]
            self.assertEqual((limited, alone), ([True, False], [True, False]), name)

    def test_the_first_advanced_factory_before_more_mines(self):
        plain, soon = (named(make(**more)[1]) for more in ({}, {"adv_up": "65", "adv_all": "30"}))
        mine = plain["Mine Up"]["priority"]
        self.assertTrue(plain["Heavy Works"]["priority"] < mine < soon["Heavy Works"]["priority"])
        extra = [g for g in soon["Heavy Works"]["build_conditions"] if g not in plain["Heavy Works"]["build_conditions"]]
        self.assertEqual(len(extra), 1)
        self.assertEqual([t["value0"] for t in extra[0] if t["test_type"] in ("UnitCount", "UnitCountOnPlanet") and t["value0"] > 1], [15, 30])

    def test_the_first_advanced_extractors_before_advanced_power(self):
        entries = named(make(deep_first="5")[1])
        self.assertGreater(entries["Deep Mine First"]["priority"], entries["Power Emergency 2"]["priority"])
        self.assertGreater(entries["Power Emergency 2"]["priority"], entries["Deep Mine"]["priority"])

    def test_gas_brings_its_crew_and_its_works(self):
        for on in (False, True):
            _, fabbers, factories, *_ = make(gas="8" if on else "0")
            self.assertEqual([name in named(fabbers) for name in ("Jig", "Orbit Trip", "Orbit Gate")], [on] * 3)
            self.assertEqual("Orbital Hands" in named(factories), on)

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

    def test_squads(self):
        self.assertEqual([make(stand=stand)[4]["HarrowBand"]["units"][0]["squad"] for stand in ("0", "1")], ["General", "Close"])

    def test_no_quiet_home_takes_everything_that_needs_one_away(self):
        parts = make(quiet="0")
        names = set(named(parts[1])) | set(named(parts[2])) | set(named(parts[3]))
        self.assertEqual([name for name in names if "Quiet" in name or "Yard" in name or "Rich" in name], [])
        self.assertIn("Cannon Quiet", named(make()[1]))

    def test_without_the_bank_rule_nothing_spends_banked_metal(self):
        """At rest_bank=0 the test for banked metal would pass with an empty store"""
        parts = make(rest_bank="0")
        self.assertEqual([name for name in (*named(parts[1]), *named(parts[2])) if "Rich" in name or "Crews" in name], [])
        stored = [test["value0"] for item in parts[1] + parts[2] for group in item["build_conditions"] for test in group if test["test_type"] == "MetalStorageFrac"]
        self.assertNotIn(0, stored)

    def test_a_full_store_brings_factories_and_fabbers(self):
        def flood(**given):
            parts = make(**given)
            return {name: [test["test_type"] for test in item["build_conditions"][0]] for name, item in {**named(parts[1]), **named(parts[2])}.items() if "Flood" in name}
        self.assertEqual(flood(), {})
        found = flood(flood="0.9", flood_eff="1.1", flood_adv="10", flood_fab="16")
        self.assertEqual(set(found), {"Flood Tank Works", "Flood Bot Works", "Flood Heavy Works", "Tank Hands Flood", "Bot Hands Flood"})
        for tests in found.values():
            self.assertEqual(tests[:3], ["MetalStorageFrac", "EnergyStorageFrac", "PotentialMetalEfficiency"])
        self.assertEqual(set(flood(flood="0.9")), {"Flood Tank Works", "Flood Bot Works"})
        self.assertEqual(set(flood(flood="0.9", flood_n="0", flood_adv="8")), {"Flood Heavy Works"})

    def test_air_factories_can_come_before_land_factories(self):
        for pri, first in (("815", False), ("870", True)):
            fabbers = named(make(air_more_pri=pri)[1])
            self.assertEqual(fabbers["Air Works More"]["priority"] > fabbers["Tank Works"]["priority"], first)
            self.assertNotIn("Air Works Bank", fabbers)
        self.assertIn("Air Works Bank", named(make(air_bank="1")[1]))

    def test_more_air_factories_answer_enemy_aircraft(self):
        self.assertNotIn("Air Works Answer", named(make()[1]))
        tests = [test["test_type"] for test in named(make(air_answer="3")[1])["Air Works Answer"]["build_conditions"][0]]
        self.assertIn("PlanetHighestEnemyArmyThreatRatio", tests)

    def test_a_launcher_never_stands_without_its_missile(self):
        for off in ({"anti": "0"}, {"anti_all": "0"}, {"quiet": "0"}):
            parts = make(**off)
            self.assertTrue([name for name in named(parts[1]) if name.startswith("Shield")])
            self.assertIn("Shield Rocket", named(parts[2]))
        self.assertNotIn("Shield Rocket", named(make(anti="0", anti_all="0")[2]))

    def test_an_orbital_fabber_goes_ahead(self):
        """1: before the first transport. 2: after it. Either way transports don't wait for it for ever."""
        for lead, groups in (("0", 2), ("1", 4), ("2", 6)):
            factories = named(make(orb_lead=lead)[2])
            self.assertEqual("Lead Hands" in factories, lead != "0")
            self.assertEqual(len(factories["Ferry Boat"]["build_conditions"]), groups)
        alone = named(make(orb_lead="1", ferry="0", orb_n="2")[2])
        self.assertNotIn("Ferry Boat", alone)
        self.assertIn(count_all(ORBITAL_FABBERS, "<", 2, True), alone["Lead Hands"]["build_conditions"][0])

    def test_a_guard_waits_at_home_for_an_enemy_from_space(self):
        self.assertNotIn("Arkyd Home", named(make()[2]))
        made = named(make(hold_bombs="25", hold_eyes="2")[2])
        self.assertIn(count(BOMBERS, "<", 25), made["Bumblebee Guard"]["build_conditions"][0])
        self.assertIn("Arkyd Home", made)

    def test_a_crew_builds_an_orbital_titan(self):
        """Only for a faction that has one. A fabber that the crew has no work for goes ahead, and mines before it raises a gate"""
        self.assertNotIn("Sky Titan", named(make()[1]))
        with self.assertRaises(SystemExit):
            make(races=ALL, **{"bugs.sky_titan": "1"})
        units, fabbers, factories, platoons, templates = make(races=ALL, **PLAIN, **{"legion.sky_titan": "2", "legion.titan_crew": "5"})
        orbit = named(fabbers)
        self.assertNotIn("Sky Titan", orbit)
        titan = orbit["Lg Sky Titan"]
        self.assertIn(titan["to_build"], units)
        self.assertIn(count(ORBITAL_FABBERS, ">=", 5, False), titan["build_conditions"][0])
        self.assertIn(count(ORBITAL_FABBERS, "<=", 5), named(factories)["Lg Titan Hands"]["build_conditions"][0])
        self.assertGreater(titan["priority"], orbit["Lg Titan Trip"]["priority"])
        self.assertIn(count(ORBITAL_FABBERS, ">", 5, False), orbit["Lg Titan Trip"]["build_conditions"][0])
        self.assertGreater(orbit["Lg Titan Mine"]["priority"], orbit["Lg Orbit Gate"]["priority"])
        self.assertEqual(orbit["Lg Titan Trip"]["instance_count"], 1)
        self.assertEqual({named(platoons)[name]["to_build"] for name in ("Sky Titan", "Titan Convoy")} - set(templates), set())
        self.assertEqual([squad["squad"] for squad in templates["HarrowSkyTitan"]["units"]], ["General", "Defense"])

    def test_fighters_wait_for_the_titan_only_where_one_can_come(self):
        """The Bugs have no such titan, and the platoons are shared, so their fighters go on forming groups at home"""
        platoons, templates = make(races=ALL, titan_wing="12", **PLAIN, **{"legion.sky_titan": "2"})[3:]
        sky = named(platoons)
        self.assertEqual(templates["HarrowSkyWing"]["units"][0]["max_count"], 12)
        others = [tests for tests in sky["Sky"]["build_conditions"] if count_all("Commander & (Custom1)", "<", 1) in tests]
        self.assertEqual(len(others), 1)
        self.assertIn(count_all("Commander & (Custom1)", ">=", 1), sky["Sky Wing"]["build_conditions"][0])
        self.assertNotIn("Sky Wing", named(make(races=ALL, titan_wing="12")[3]))

    def test_a_titan_roams_where_nothing_of_ours_stands(self):
        """Ahead of the attack, or the attack would take the titan first and hover"""
        self.assertNotIn("Titan Roam", named(make(sky_titan="2")[3]))
        for roam, tests in (("1", 3), ("2", 2)):
            sky = named(make(sky_titan="2", titan_roam=roam)[3])
            self.assertEqual(len(sky["Titan Roam"]["build_conditions"][0]), tests)
            self.assertGreater(sky["Titan Roam"]["priority"], sky["Sky Titan"]["priority"])

    def test_a_wall_remembers_that_the_enemy_lives_elsewhere(self):
        """Without the option the tests ask for a remembered Commander. With it no list of that faction does, and the platoons of a tree with both ask for the wall"""
        self.assertNotIn("Flag", named(make()[1]))
        units, fabbers, factories, platoons, _ = make(races=ALL, quiet="0.15", **PLAIN, **{"legion.flag": "3", "legion.sky_titan": "2"})
        flag = named(fabbers)["Lg Flag"]
        self.assertIn(flag["to_build"], units)
        self.assertIn(yes("AloneOnPlanet"), flag["build_conditions"][0])
        nobody = enemy_commander("<=")
        self.assertEqual(len(flag["build_conditions"]), 1)
        late = named(make(flag="3", flag_mex="20")[1])["Flag"]["build_conditions"][1]
        self.assertTrue(nobody in late and count(EXTRACTORS, ">=", 20) in late)
        self.assertIn("EconomyProduction", [t.get("string0") for t in late])
        units, fabbers_2 = make(flag="3", flag_mex="20", flag_mark="900")[:2]
        mark = named(fabbers_2)["Flag Mark"]
        self.assertIn(mark["to_build"], units)
        self.assertTrue(all(count_all(FLAGS, "<", 1) in tests for tests in mark["build_conditions"]))
        self.assertIn(count_all(MARKS, "<", 1), named(fabbers_2)["Flag"]["build_conditions"][1])
        self.assertNotIn(count_all(MARKS, "<", 1), named(fabbers_2)["Flag"]["build_conditions"][0])
        won = named(make(flag="3", flag_mex="20", flag_mark="900", flag_won="80")[1])["Flag"]["build_conditions"][2]
        self.assertTrue(nobody in won and count_all(EXTRACTORS, ">=", 80) in won)
        self.assertIn("PlanetHighestEnemyArmyThreatRatio", [t["test_type"] for t in won])
        self.assertIn(count_all(MARKS, "<", 1), named(make(flag="3", flag_mex="20", flag_mark="900", flag_won="80")[1])["Flag"]["build_conditions"][0])
        self.assertNotIn(count_all(MARKS, "<", 1), won)
        own = [e for e in fabbers + factories if e["name"].startswith("Harrow Lg ")]
        self.assertFalse([e["name"] for e in own for tests in e["build_conditions"] if nobody in tests or enemy_commander() in tests])
        self.assertTrue([e for e in fabbers for tests in e["build_conditions"] if nobody in tests])
        self.assertIn(count_all(FLAGS, ">=", 1), named(platoons)["Titan Convoy"]["build_conditions"][0])
        with self.assertRaises(SystemExit):
            make(races="legion+exiles", **{"exiles.flag": "3", "legion.sky_titan": "2"})

    def test_the_walls_stand_together(self):
        fabbers = named(make(flag="3", fort_umb="12")[1])
        self.assertIn(count(FLAGS, "<", 1), fabbers["Flag"]["build_conditions"][0])
        self.assertEqual(FLAGS, fabbers["Flag Spare"]["placement_rules"]["unit_count_rules"][0]["unit_type_string"])
        self.assertIn(count(UMBRELLAS, "<", 18), fabbers["Fort Umbrella"]["build_conditions"][1])
        self.assertNotIn("Flag Spare", named(make(flag="1")[1]))

    def test_the_first_advanced_factory_comes_before_most_umbrellas(self):
        late = named(make(flag="3", fort_umb="12", fort_umb_early="2", adv_up="47")[1])
        few, *rest = late["Fort Umbrella"]["build_conditions"]
        grown = count_all(HEAVY_WORKS, ">=", 1, False)
        self.assertIn(in_base(UMBRELLAS, "<", 2), few)
        self.assertNotIn(grown, few)
        self.assertTrue(rest and all(grown in tests for tests in rest))
        self.assertGreater(late["Heavy Works"]["priority"], late["Fort Umbrella"]["priority"])
        self.assertLess(late["Heavy Works"]["priority"], late["Mine Up"]["priority"])

    def test_the_army_leaves_a_home_without_enemies(self):
        self.assertNotIn("Crossing Off", named(make(flag="3")[3]))
        off = named(make(flag="3", cross_off="8")[3])["Crossing Off"]["build_conditions"][0]
        self.assertIn(count_all(FLAGS, ">=", 1), off)
        shared = named(make(races="legion", **{"legion.flag": "3", "legion.cross_off": "8"})[3])
        self.assertIn("Crossing Off", shared)
        with self.assertRaises(SystemExit):
            make(races="legion+bugs", **{"legion.flag": "3", "legion.cross_off": "8", "bugs.flag": "3"})

    def test_launchers_from_banked_metal(self):
        few, more = (named(make(flag="3", silo="8", silo_mex="90", **extra)[1])["Silo"]["build_conditions"] for extra in ({}, {"silo_bank": "1"}))
        self.assertEqual(len(few) + 1, len(more))
        self.assertIn(metal_banked(0.4), more[-1])
        self.assertIn(count(SILOS, "<", 8), more[-1])

    def test_advanced_power_goes_first_when_the_store_is_low(self):
        fabbers = make(flag="3", halley="60", cata="60", silo="4", guard_all="40", pw_first="30", pw_first_n="3")[1]
        first = named(fabbers)["Power First"]
        self.assertEqual(3, first["instance_count"])
        self.assertIn(count_all(EXTRACTORS, ">=", 30), first["build_conditions"][0])
        self.assertIn(energy_below(0.5), first["build_conditions"][0])
        self.assertFalse([e["name"] for e in fabbers if "Advanced" in str(e["builders"]) and e["priority"] > first["priority"]])
        self.assertNotIn("Power First", named(make()[1]))

    def test_more_anti_nukes_with_a_larger_economy(self):
        many = named(make(anti_all="0", guard_all="40", anti_step="25", anti_n="4")[1])["Shield Quiet"]["build_conditions"]
        self.assertEqual([test["value0"] for tests in many for test in tests if test.get("unit_type_string0") == EXTRACTORS], [40, 65, 90, 115])

    def test_the_commander_and_its_defences_stay_in_one_base(self):
        """The base with the walls. The numbers count within that base, where every other limit counts the planet"""
        fort = {"flag": "3", "com_stay": "1", "fort_umb": "12", "fort_gun": "6", "fort_anti": "2", "guard_all": "30", "anti_step": "15"}
        fabbers = named(make(**fort)[1])
        for name in ("Fort Umbrella", "Fort Gun", "Fort Shield"):
            self.assertTrue(all(HOME_BASE in tests for tests in fabbers[name]["build_conditions"]), name)
        self.assertIn(in_base(UMBRELLAS, "<", 12), fabbers["Fort Umbrella"]["build_conditions"][1])
        self.assertFalse([name for name in named(make()[1]) if name.startswith("Fort")])
        for name, item in fabbers.items():
            if item["builders"] == ["HwCommander"] and name not in ("Flag", "Flight"):
                for tests in item["build_conditions"]:
                    self.assertTrue(HOME_BASE in tests or count_all(FLAGS, "<", 1) in tests, name)

    def test_the_commander_leaves_its_base_to_help_nobody(self):
        """A BuilderAssist item has no base of its own, so the test for the base doesn't hold the Commander there"""
        for stay in ("1", "2"):
            fabbers = named(make(flag="3", com_stay=stay, com_power="40")[1])
            helps = [tests for item in fabbers.values() if item.get("task_type") == "BuilderAssist" and "HwCommander" in item["builders"] for tests in item["build_conditions"]]
            self.assertTrue(helps)
            self.assertEqual(any(HOME_BASE in tests for tests in helps), stay == "1")
            self.assertIn(HOME_BASE, fabbers["Flag Power"]["build_conditions"][0])

    def test_the_commanders_base_has_an_anti_nuke_for_each_enemy_launcher(self):
        """They count with the extractors too, whichever asks for more"""
        def known(**more):
            tests = named(make(flag="3", fort_anti="2", guard_all="30", anti_step="15", **more)[1])["Fort Shield"]["build_conditions"]
            return [(t["value0"], in_base(SHIELDS, "<", t["value0"] + 1) in g) for g in tests for t in g if t["test_type"] == "SystemThreat"], len(tests)
        self.assertEqual(known(), ([(0, True)], 3))
        self.assertEqual(known(fort_match="4"), ([(0, True), (1, True), (2, True), (3, True)], 6))

    def test_planet_engines_only_where_nobody_lives(self):
        """One planet at a time, with the enemy on another, and without the thrust that the AI needs to launch it"""
        self.assertFalse([name for name in named(make()[1]) if name.startswith(("Engine", "Catalyst"))])
        units, fabbers, factories, _, _ = make(races=ALL, **PLAIN, **{"legion.flag": "3", "legion.halley": "60", "legion.halley_crew": "8", "legion.halley_guard": "1", "legion.cata": "60", "legion.cata_deep": "20", "legion.silo": "2"})
        fabbers, factories = named(fabbers), named(factories)
        self.assertTrue(units[fabbers["Lg Engine"]["to_build"]]["spec_id"].endswith("l_delta_v_engine.json"))
        self.assertNotIn("Engine", fabbers)
        for name in ("Lg Engine", "Lg Engine Works Tank", "Lg Engine Works Bot"):
            for tests in fabbers[name]["build_conditions"]:
                for needed in (yes("PlanetCanBeUsedAsKineticWeapon"), no("HaveThrustToMovePlanet"), count_all(EXTRACTORS, ">=", 60), count_all(FLAGS.replace("Custom58", "Custom1"), ">=", 1)):
                    self.assertIn(needed, tests, name)
                self.assertTrue(any(t["test_type"] == "UnitCountOnPlanet" and "Commander" in t["unit_type_string0"] for t in tests) or count("Commander & (Custom1)", "<", 1) in tests, name)
        self.assertGreater(fabbers["Lg Engine Shield"]["priority"], fabbers["Lg Engine"]["priority"])
        self.assertIn("SystemThreat", [t["test_type"] for t in fabbers["Lg Engine Shield"]["build_conditions"][0]])
        self.assertIn(count_all(DEEP_EXTRACTORS, ">=", 20), fabbers["Lg Catalyst"]["build_conditions"][0])
        self.assertIn(yes("PlanetHasUseablePlanetWeapon"), fabbers["Lg Catalyst"]["build_conditions"][0])
        self.assertIn("Lg Engine Crew Tank", factories)
        self.assertNotIn("Lg Catalyst Crew Tank", factories)
        crew = named(make(flag="3", cata="60", cata_deep="20", cata_crew="12")[2])["Catalyst Crew Tank"]["build_conditions"][0]
        self.assertTrue(yes("PlanetHasUseablePlanetWeapon") in crew and count(FABBERS_2, "<", 12) in crew)
        for tests in fabbers["Lg Silo"]["build_conditions"]:   # its metal goes to the engines
            self.assertEqual(len([t for t in tests if t in (count_all(ENGINES, "<", 1, True), count_all(CATALYSTS, "<", 1, True))]), 2)

    def test_the_works_for_the_engines_can_come_before_the_engines(self):
        """With half of the crew"""
        def numbers(entries, name, types):
            return sorted({t["value0"] for tests in named(entries)[name]["build_conditions"] for t in tests if t.get("unit_type_string0") == types})
        _, fabbers, factories, _, _ = make(flag="3", halley="40", halley_works="20", halley_crew="8")
        self.assertEqual([numbers(fabbers, name, EXTRACTORS) for name in ("Engine Works Tank", "Engine")], [[20], [40]])
        self.assertEqual([numbers(factories, "Engine Crew Tank", types) for types in (EXTRACTORS, FABBERS_2)], [[20, 40], [4, 8]])
        self.assertEqual([numbers(made, name, EXTRACTORS) for made in (make(flag="3", halley="40")[1:3],) for made, name in zip(made, ("Engine Works Tank", "Engine Crew Tank"))], [[40], [40]])

    def test_basic_fabbers_help_where_the_engines_go_up(self):
        without, with_it = (named(make(flag="3", halley="40", halley_works="20", halley_hands=value)[2]) for value in ("0", "14"))
        self.assertFalse([name for name in without if name.startswith("Engine Hands")])
        for tests in with_it["Engine Hands Tank"]["build_conditions"]:
            for needed in (yes("PlanetCanBeUsedAsKineticWeapon"), no("HaveThrustToMovePlanet"), count_all(EXTRACTORS, ">=", 20), count(FABBERS, "<", 14)):
                self.assertIn(needed, tests)

    def test_an_air_crew_comes_for_the_catalysts_with_a_factory_of_its_own(self):
        _, fabbers, factories, _, _ = make(flag="3", cata="50", cata_deep="10", cata_air="9", cata_works="36", doom_push="8")
        works, crew = named(fabbers)["Catalyst Works"], named(factories)["Catalyst Crew Air"]
        self.assertEqual((works["to_build"], works["builders"]), ("HwAirWorks2", ["HwAirFab"]))
        self.assertEqual(crew["max_num_assisters"], 8)
        for entry in (works, crew):   # sooner than the Catalysts, and whatever the advanced extractors are
            mines = [t for t in entry["build_conditions"][0] if "MetalProduction" in t.get("unit_type_string0", "")]
            self.assertEqual([t["value0"] for t in mines], [36])
        self.assertNotIn("Catalyst Works", named(make(flag="3", cata="50")[1]))

    def test_on_other_planets_a_teleporter_comes_before_the_factories(self):
        held = {"test_type": "UnitCountOnPlanet", "unit_type_string0": "Commander | (Structure & Teleporter)", "compare0": ">=", "value0": 1, "boolean": True}
        plain, ahead = (named(make(gate_ahead=given)[1]) for given in ("0", "1"))
        for name in ("Opening Works", "Tank Works", "Second Works"):
            for tests in ahead[name]["build_conditions"]:
                self.assertIn(held, tests, name)
            self.assertFalse(any(held in tests for tests in plain[name]["build_conditions"]), name)
        free = [tests for tests in ahead["Opening Works Air"]["build_conditions"] if held not in tests]
        self.assertEqual(len(free), len(plain["Opening Works Air"]["build_conditions"]))   # on water, where no teleporter fits, unless the enemy lives there
        power = ("Opening Power", "Power Emergency", "Power Balance", "Power Ahead")
        both = named(make(gate_ahead="2")[1])
        for name in power:
            self.assertEqual(ahead[name], plain[name])
            waits = both[name]["build_conditions"]
            self.assertEqual((len(waits), sum(held in tests for tests in waits)), (2 * len(plain[name]["build_conditions"]), len(plain[name]["build_conditions"])), name)
        self.assertEqual(both["Opening Works"], ahead["Opening Works"])

    def test_the_first_teleporter_can_try_more_clearances(self):
        plain, more = (named(make(gate_fits=given)[1]) for given in ("0", "2"))
        names = [name for name in more if name.startswith("Gate First")]
        self.assertEqual(([name for name in plain if name.startswith("Gate First")], names), (["Gate First"], ["Gate First", "Gate First Fit 2", "Gate First Fit 1"]))
        self.assertEqual([next(t.get("value0") for t in more[name]["build_conditions"][0] if t["test_type"] == "CanFindPlaceToBuild") for name in names], [None, 3, 2])
        self.assertEqual({more[name]["shared_instance_count"] for name in names}, {"hw-gate-first"})
        self.assertEqual([more[name]["placement_rules"]["buffer"] for name in names], [4, 2, 1])

    def test_the_launcher_can_ask_for_helpers(self):
        plain, helped = (named(make(pad_help=given)[1])["Pad"] for given in ("0", "3"))
        self.assertEqual((plain.get("min_num_assisters"), helped["min_num_assisters"]), (None, 3))
        self.assertEqual({k: v for k, v in helped.items() if k != "min_num_assisters"}, plain)
        many = named(make(pad_help="6")[1])["Pad"]
        self.assertEqual((many["min_num_assisters"], many["max_num_assisters"]), (6, 6))

    def test_orbital_fabbers_go_ahead_of_the_transports_to_the_enemy(self):
        _, fabbers, factories, _, _ = make(flag="3", gate_crew="2", gate_crew_mex="40", yard_fab="0")
        fabbers, factories = named(fabbers), named(factories)
        trip, hands = fabbers["Gate Trip"], factories["Gate Hands"]
        self.assertEqual((trip["task_type"], trip["builders"]), ("OrbitalFabberMoveToPlanet", ["HwOrbFabs"]))
        self.assertGreater(fabbers["Orbit Gate"]["priority"], trip["priority"])
        self.assertEqual([t["value0"] for t in hands["build_conditions"][0] if t["test_type"] == "UnitCount" and "Extractor" not in t["unit_type_string0"]][-1], 2)
        waits = [any(t.get("unit_type_string0") == "Fabber & Orbital & Mobile" for t in tests) for tests in fabbers["Ferry"]["build_conditions"]]
        self.assertEqual(waits.count(True) * 2, len(waits))
        self.assertNotIn("Gate Trip", named(make(flag="3")[1]))

    def test_a_home_can_have_a_teleporter_beside_each_group_of_factories(self):
        gate = named(make(flag="3", gate_homes="4")[1])["Gate Beside Works"]
        near, apart = gate["placement_rules"]["unit_count_rules"]
        self.assertEqual([(rule["compare_type"], rule["range"]) for rule in (near, apart)], [(">=", 100), ("<", 200)])
        self.assertIn(count("Structure & Teleporter", "<", 4), gate["build_conditions"][0])
        self.assertNotIn("Gate Beside Works", named(make(flag="3")[1]))

    def test_a_teleporter_can_stand_beside_the_waiting_army(self):
        gate = named(make(flag="3", gate_camp="20")[1])["Gate Camp"]
        army, gates = gate["placement_rules"]["unit_count_rules"]
        self.assertEqual((army["compare_type"], army["range"], army["count"]), (">=", 50, 10))
        self.assertEqual((gates["compare_type"], gates["range"]), ("<", 100))
        self.assertIn(count("Structure & Teleporter", "<", 3), gate["build_conditions"][0])
        self.assertNotIn("Gate Camp", named(make(flag="3")[1]))

    def test_umbrellas_can_cover_the_whole_home_planet(self):
        plain, wide = (named(make(flag="3", fort_umb="14", umb_wide=number)[1]) for number in ("0", "12"))
        self.assertNotIn("Umbrella Wide", plain)
        self.assertEqual(wide["Umbrella Wide"]["placement_rules"]["unit_count_rules"][1]["range"], 200)
        most = [[t["value0"] for t in fabbers["Fort Umbrella"]["build_conditions"][-1] if t["test_type"] == "UnitCountOnPlanet"] for fabbers in (plain, wide)]
        self.assertEqual(most, [[21], [33]])   # those around the Commander come all the same

    def test_umbrellas_can_close_a_moon(self):
        plain, closed = (named(make(umb_moon=number)[1]) for number in ("0", "2"))
        self.assertNotIn("Umbrella Moon", plain)
        self.assertIn(count("Structure & Teleporter", ">=", 1, False), closed["Umbrella Moon"]["build_conditions"][0])
        self.assertLess(closed["Umbrella Moon"]["priority"], closed["Opening Mine"]["priority"])

    def test_bombers_can_guard_a_moon(self):
        (plain, _), (closed, made) = ([named(part) for part in make(moon_bombs=number, moon_bombs_mex="25")[1:3]] for number in ("0", "8"))
        self.assertNotIn("Moon Air Works", plain)
        self.assertIn('"value0": 25', json.dumps(closed["Moon Air Works"]["build_conditions"]))
        for test in closed["Moon Air Works"], made["Bumblebee Moon"]:
            self.assertIn(count("Structure & Teleporter", ">=", 1, False), test["build_conditions"][0])
        self.assertLess(closed["Moon Air Works"]["priority"], closed["Opening Mine"]["priority"])

    def test_the_teleporter_comes_before_the_works_for_engines(self):
        gate = count("Structure & Teleporter", ">=", 1, False)
        for ahead in ("0", "1"):
            made = named(make(flag="3", halley="40", halley_works="20", cata="50", cata_deep="10", cata_air="9", cata_works="36", ferry_air="3", gate_ahead=ahead)[1])
            for name in ("Engine Works Tank", "Engine Works Air", "Catalyst Works"):
                self.assertEqual({gate in tests for tests in made[name]["build_conditions"]}, {ahead == "1"})
        begun = count("Commander | (Structure & Teleporter)", ">=", 1)
        for ahead in ("1", "2"):
            made = named(make(flag="3", halley="28", halley_first="4", halley_hands="8", gate_ahead=ahead)[1])
            self.assertEqual({begun in tests for tests in made["Engine Hands Works Tank"]["build_conditions"]}, {ahead == "2"})

    def test_land_fabbers_can_wait_for_the_mark_of_a_shared_home(self):
        mark = "Structure & Economy - MetalProduction - EnergyProduction"
        _, fabbers, factories, _, _ = make(ferry_air="4", flag="3", flag_mex="20", flag_mark="900", ferry_adv="3")
        for made, name, op in ((named(fabbers), "Ferry", ">="), (named(fabbers), "Ferry Safe Air", "<"), (named(factories), "Air Hands Crew", "<")):
            self.assertTrue(all({"test_type": "UnitCount", "unit_type_string0": mark, "compare0": op, "value0": 1, "boolean": True} in tests for tests in made[name]["build_conditions"]), name)
        self.assertIn("Ferry Advanced", named(fabbers))
        without = named(make(ferry_air="4", flag="3")[1])["Ferry"]["build_conditions"]   # nobody would ever build the mark
        self.assertEqual(without, named(make(ferry_air="3", flag="3")[1])["Ferry"]["build_conditions"])

    def test_a_tower_can_guard_the_first_teleporter(self):
        plain, given = (named(make(gate_flak=number)[1]) for number in ("0", "2"))
        self.assertNotIn("Gate Flak", plain)
        first, later = given["Gate Flak First"], given["Gate Flak"]
        self.assertGreater(first["priority"], given["Gate First"]["priority"])
        self.assertGreater(given["Gate First"]["priority"], later["priority"])
        self.assertIn(count("Structure & Teleporter", ">=", 1), later["build_conditions"][0])
        self.assertIn(count("Structure & AirDefense", "<", 2), later["build_conditions"][0])
        self.assertNotIn("HwCommander", first["builders"] + later["builders"])

    def test_gun_towers_can_guard_the_first_teleporter(self):
        plain, given = (named(make(gate_guns=number)[1]) for number in ("0", "3"))
        self.assertNotIn("Gate Guns", plain)
        guns = given["Gate Guns"]
        self.assertGreater(given["Gate First"]["priority"], guns["priority"])
        self.assertGreater(guns["priority"], given["Opening Mine"]["priority"])
        for test in (count("Commander", "<", 1), count("Structure & Teleporter", ">=", 1), count("Structure & SurfaceDefense", "<", 3)):
            self.assertIn(test, guns["build_conditions"][0])
        self.assertNotIn("HwCommander", guns["builders"])

    def test_a_radar_can_follow_the_first_teleporter(self):
        plain, given = (named(make(gate_eye=number)[1]) for number in ("0", "1"))
        self.assertNotIn("Gate Radar", plain)
        radar = given["Gate Radar"]
        for test in (count("Commander", "<", 1), count("Structure & Teleporter", ">=", 1, False), count("Structure & Radar", "<", 1)):
            self.assertIn(test, radar["build_conditions"][0])
        self.assertGreater(radar["priority"], given["Opening Mine"]["priority"])

    def test_the_first_teleporter_can_go_up_beside_its_builder(self):
        plain, given = (named(make(gate_near=number)[1]) for number in ("0", "1"))
        here = {"test_type": "UnitCountInBase", "unit_type_string0": "Fabber & Mobile", "compare0": ">=", "value0": 1}
        for name in ("Gate First", "Orbit Gate"):
            self.assertEqual((plain[name]["base_sort"], given[name]["base_sort"]), ("FromMainBase", "FromBuilder"), name)
            self.assertEqual(given[name]["placement_rules"]["placement_type"], "FromBaseCenter", name)
        self.assertIn(here, given["Gate First"]["build_conditions"][0])
        self.assertNotIn(here, plain["Gate First"]["build_conditions"][0])

    def test_air_fabbers_can_make_the_extractors_of_a_quiet_home(self):
        _, fabbers, factories, _, _ = make(quiet_air="12", mine_air="8")
        mine = named(fabbers)["Mine Air"]
        self.assertEqual((mine["builders"], mine["instance_count"], mine["task_type"]), (["HwAirFab"], 8, "AreaBuild"))
        self.assertGreater(mine["priority"], named(fabbers)["Ferry"]["priority"])
        self.assertIn(count("Fabber & Basic & Mobile & Air", "<", 12), named(factories)["Air Hands Quiet"]["build_conditions"][0])
        plain = make()
        self.assertNotIn("Mine Air", named(plain[1]))
        self.assertNotIn("Air Hands Quiet", named(plain[2]))

    def test_fighters_can_guard_a_quiet_home(self):
        plain, given = (named(make(quiet_kites=number)[2]) for number in ("0", "8"))
        self.assertNotIn("Hummingbird Guard", plain)
        self.assertIn(count("Fighter & Air & Mobile", "<", 8), given["Hummingbird Guard"]["build_conditions"][0])
        self.assertGreater(given["Hummingbird Guard"]["priority"], given["Bumblebee Guard"]["priority"])

    def test_advanced_fabbers_can_take_the_transports_to_the_enemy(self):
        plain, given = (named(make(flag="3", ferry_air="3", ferry_adv=number)[1]) for number in ("0", "3"))
        self.assertNotIn("Ferry Advanced", plain)
        self.assertEqual(given["Ferry Advanced"]["builders"], ["HwTankFab2", "HwBotFab2", "HwAirFab2"])
        self.assertEqual({given[name]["shared_instance_count"] for name in ("Ferry", "Ferry Air", "Ferry Advanced")}, {"hw-ferry"})
        self.assertNotIn("Ferry Safe Advanced", given)
        sooner = named(make(flag="3", ferry_air="3", ferry_adv="3", ferry_adv_mex="45")[1])["Ferry Advanced"]
        self.assertIn('"value0": 45', json.dumps(sooner["build_conditions"]))
        for name in ("Ferry", "Ferry Air", "Ferry Safe", "Ferry Safe Air"):
            self.assertEqual(len(given[name]["build_conditions"]), 4 * len(plain[name]["build_conditions"]))
        def boats(**more):
            return named(make(flag="3", **more)[2])["Ferry Boat"]["build_conditions"]
        for more in ({}, {"orb_lead": "1"}):
            old, new = boats(ferry_air="3", **more), boats(ferry_air="3", ferry_adv="3", **more)
            self.assertEqual((len(new), [tests for tests in new if tests in old]), (2 * len(old), old))
            self.assertTrue(all(HERE in tests and count(FERRIES, "<", 4) in tests for tests in new if tests not in old))
        self.assertEqual(boats(ferry_adv="3"), boats())
        few, few_here, small = count_all(BOARDERS_2, "<", 3, False), [HERE, count(BOARDERS_2, "<", 3, False)], count_all(EXTRACTORS, "<", build.PARAMS["ferry_safe"])
        groups = given["Ferry Air"]["build_conditions"]   # basic fabbers go on until the advanced ones can: from home until so many stand there, and from a moon until they stand anywhere
        self.assertEqual([sum(few in tests for tests in groups), sum(all(t in tests for t in few_here) for tests in groups), sum(small in tests for tests in groups)], [len(groups) // 4] * 3)
        self.assertIn("- Naval", BOARDERS_2)

    def test_an_engine_is_no_factory(self):
        self.assertIn("- PlanetEngine", HEAVY_WORKS)
        works = named(make(flag="3", halley="40", halley_works="20")[1])["Engine Works Tank"]["build_conditions"]
        self.assertTrue(all(count(HEAVY_WORKS, "<", 1) in tests for tests in works))

    def test_options_that_are_off_without_the_flag(self):
        """Also those that another option turns on"""
        for given in ({"cata": "60", "cata_air": "2"}, {"cross_off": "8"}, {"flag_top": "40"}, {"halley": "40", "halley_hands": "14", "halley_air": "6"}):
            with self.subTest(given):
                self.assertEqual(make(**given), make())
                self.assertNotEqual(make(flag="3", **given), make(flag="3"))

    def test_launchers_from_banked_metal_need_a_bank(self):
        given = {"races": "legion", "legion.silo": "4"}
        self.assertEqual(make(**given, **{"legion.silo_bank": "1", "legion.quiet": "0"}), make(**given, **{"legion.quiet": "0"}))
        self.assertNotEqual(make(**given, **{"legion.silo_bank": "1", "legion.quiet": "0.15"}), make(**given, **{"legion.quiet": "0.15"}))

    def test_anti_nukes_of_the_home_wait_for_extractors(self):
        self.assertEqual(build.PARAMS["guard_all"], 0)
        made = named(make(flag="3", fort_anti="3", anti_field="2")[1])
        rows = [test["value0"] for name in ("Fort Shield", "Shield Field") for tests in made[name]["build_conditions"] for test in tests if test.get("unit_type_string0") == EXTRACTORS]
        first = build.PARAMS["fort_mex"]
        self.assertEqual(rows, [first, 2 * first, 3 * first, 2 * first, 3 * first])

    def test_a_launcher_against_nukes_gets_its_missile(self):
        for given in ({"fort_anti": "3"}, {"halley": "40", "halley_guard": "2"}):
            with self.subTest(given):
                self.assertIn("Shield Rocket", named(make(flag="3", quiet="0", anti="0", **given)[2]))

    def test_mixes_that_work_are_let_through(self):
        for given in ({"flag": "3", "gate_crew": "2", "yard": "0"}, {"flag": "3", "gate_crew": "2", "quiet": "0"}, {"races": "legion", "legion.flag": "3", "legion.gate_crew": "2"},
                      {"quiet": "0", "hold_bombs": "30"}, {"quiet": "0", "hold_bombs": "8", "rain": "6"}, {"moon_bombs": "8"},
                      {"races": "legion", "quiet": "0", "legion.sting": "4", "legion.hold_bombs": "8"},
                      {"races": "bugs", "flag": "3", "flag_mex": "20", "flag_mark": "5", "bugs.near.sting": "4", "bugs.moon_bombs": "4"}):
            with self.subTest(given):
                make(**given)

    def test_mixes_that_would_do_nothing_stop_the_build(self):
        for given, why in (({"flag": "3", "gate_crew": "2"}, "gate_crew"), ({"flag": "3", "sky_titan": "1", "titan_fleet": "3"}, "titan_fleet"),
                           ({"quiet": "0", "moon_bombs": "8"}, "moon_bombs"), ({"quiet": "0", "hold_bombs": "8"}, "moon_bombs"), ({"moon_bombs": "4"}, "moon_bombs"),
                           ({"flag": "3", "quiet": "0", "anti": "0", "anti_field": "2"}, "anti_field"),
                           ({"races": "legion", "sky_titan": "1", "legion.flag": "1"}, "sky_titan needs the flag"),
                           ({"races": "legion", "legion.flag_mark": "5", "legion.near.fab_max": "3"}, "nothing tells the starts apart")):
            with self.subTest(given), self.assertRaisesRegex(SystemExit, why):
                make(**given)

    def test_more_fabbers_can_be_asked_for_engines_and_catalysts(self):
        for asked, least in (({}, 4), ({"doom_help": "12"}, 12)):
            made = named(make(flag="3", halley="40", halley_works="20", cata="50", **asked)[1])
            self.assertEqual({made[name]["min_num_assisters"] for name in ("Engine", "Engine Works Tank", "Catalyst")}, {least})

    def test_hands_come_before_the_advanced_factory_of_the_engines(self):
        _, fabbers, factories, _, _ = make(flag="3", halley="40", halley_works="20", halley_hands="14", halley_first="4", halley_air="6")
        fabbers, factories = named(fabbers), named(factories)
        for tests in fabbers["Engine Works Tank"]["build_conditions"]:
            self.assertIn(count(FABBERS, ">=", 4, False), tests)
        works = [e for name, e in fabbers.items() if name.startswith("Engine Hands Works")]
        self.assertEqual({(e["priority"], e["shared_instance_count"], e["instance_count"]) for e in works}, {(1007, "hw-engine-hands", 1)})
        for tests in (tests for e in works for tests in e["build_conditions"]):
            self.assertEqual([t for t in tests if t.get("unit_type_string0") == WORKS], [count(WORKS, "<", 1, False)])
        for tests in factories["Engine Guard"]["build_conditions"]:
            self.assertIn(yes("PlanetCanBeUsedAsKineticWeapon"), tests)
        without = make(flag="3", halley="40", halley_works="20", halley_first="4")   # nobody would come
        self.assertFalse([e for e in without[1] if "Hands Works" in e["name"]])

    def test_engines_with_other_clearances_look_for_places_of_their_own(self):
        def engines(**more):
            return [e for e in make(flag="3", halley="40", halley_works="20", **more)[1] if re.match(r"Harrow Engine($| Fit| Works)", e["name"])]
        plain, fits = engines(), engines(doom_fits="3")
        self.assertEqual([len(plain), len(fits)], [3, 12])
        for key, budget in (("HwEngine", "hw-engine"), ("HwVehicleWorks2", "hw-engine-works"), ("HwBotWorks2", "hw-engine-works")):
            of_key = [e for e in fits if e["to_build"] == key]
            self.assertEqual({(e["shared_instance_count"], e["instance_count"]) for e in of_key}, {(budget, 1)})
            self.assertEqual({e["placement_rules"]["buffer"] for e in of_key}, {0, 1, 2, 3})
            rooms = [json.dumps(t, sort_keys=True) for e in of_key for t in e["build_conditions"][0] if t["test_type"] == "CanFindPlaceToBuild"]
            self.assertEqual(len(set(rooms)), 4)

    def test_fabbers_help_with_engines_whatever_the_energy_store_holds(self):
        def helps(**more):
            return named(make(flag="3", halley="40", cata="50", **more)[1]).get("Lend a Hand Doom")
        self.assertIsNone(helps())
        only = named(make(flag="3", halley="30", cata="50", cata_air="9", cata_push="8")[1])
        self.assertEqual(8, only["Catalyst"]["min_num_assisters"])
        self.assertEqual(4, only["Engine"]["min_num_assisters"])
        self.assertEqual(1, len(only["Lend a Hand Doom"]["build_conditions"]))
        entry = helps(doom_lend="1")
        self.assertEqual((entry["task_type"], entry["instance_count"]), ("BuilderAssist", -1))
        self.assertNotIn("HwCommander", entry["builders"])
        self.assertFalse([t for tests in entry["build_conditions"] for t in tests if t["test_type"] == "EnergyStorageFrac"])

    def test_more_advanced_fabbers_while_extractors_can_still_be_improved(self):
        self.assertNotIn("Heavy Hands Deep", named(make(flag="3")[2]))
        made = named(make(flag="3", deep_hands="14", deep_hands_mex="25")[2])["Heavy Hands Deep"]
        self.assertEqual(made["builders"], named(make()[2])["Heavy Hands"]["builders"])
        elsewhere, won = made["build_conditions"]
        room = {"test_type": "UnitCountOnPlanet", "unit_type_string0": "Fabber & Advanced & Mobile - Orbital", "compare0": "<", "value0": 14}
        for tests in (elsewhere, won):
            self.assertTrue(any(room.items() <= t.items() for t in tests))
            self.assertTrue(any(t["test_type"] == "UnitRatioOnPlanet" and t["value0"] == 0.45 for t in tests))
        self.assertTrue(any(t.get("unit_type_string0") == "Structure & Wall" for t in elsewhere))
        self.assertTrue(any(t["test_type"] == "PlanetHighestEnemyArmyThreatRatio" for t in won))

    def test_each_way_of_moving_asks_for_a_spot_itself(self):
        units, fabbers, *_ = make(flag="3", com_stay="2", spot_ways="1")
        self.assertNotIn("HwWingFabs", make(flag="3", com_stay="2")[0])
        made, whole = named(fabbers), named(make(flag="3", com_stay="2")[1])
        asking = ("CanFindMetalSpotToBuildBasic", "CanFindMetalSpotToBuildAdvanced", "CanFindEnergySpotToBuild")
        numbers = {}   # of a test: the builders that ask with it
        for e in fabbers:
            for test in (t for g in e["build_conditions"] for t in g if t["test_type"] in asking and t["boolean"]):
                numbers.setdefault(test["value0"], set()).update(e["builders"])
        self.assertEqual([sorted(b.replace("2", "") for b in who if not b.endswith("2")) for _, who in sorted(numbers.items())],
                         [["HwWalkFabs"], ["HwWingFabs"], ["HwSwimFabs"], ["HwCommander"]])
        self.assertTrue(all(b in units for who in numbers.values() for b in who))
        for name in ("Mine", "Mine Flying", "Mine Swimming"):
            self.assertEqual({k: made[name][k] for k in ("instance_count", "shared_instance_count", "priority")}, {k: whole["Mine"][k] for k in ("instance_count", "shared_instance_count", "priority")})
        self.assertEqual({made[n]["shared_instance_count"] for n in ("Deep Mine", "Deep Mine Flying")}, {"hw-ways-deep-mine"})

    def test_only_a_faction_whose_fabbers_hover_has_entries_for_them(self):
        units, fabbers, *_ = make(races=ALL, flag="3", com_stay="2", cross_off="8", spot_ways="1")
        self.assertEqual({key for key in units if "Hover" in key}, {"HwExHoverFabs", "HwExHoverFabs2"})
        self.assertEqual({b for e in fabbers if "Hovering" in e["name"] for b in e["builders"]}, {"HwExHoverFabs", "HwExHoverFabs2"})
        self.assertTrue(all(set(e["builders"]) <= set(units) and e["builders"] for e in fabbers))

    def test_fabbers_may_help_the_works_of_the_engine_crew(self):
        for asked, most in (({}, None), ({"doom_push": "8"}, 8)):
            made = named(make(flag="3", halley="40", cata="50", cata_crew="12", **asked)[2])
            self.assertEqual({made[name].get("max_num_assisters") for name in ("Engine Crew Tank", "Engine Crew Bot", "Catalyst Crew Tank")}, {most})

    def test_no_build_of_the_advanced_fabbers_holds_the_basic_ones_back(self):
        given = {"flag": "3", "halley": "28", "cata": "40", "silo": "4", "pw_first": "20", "quiet": "0.15"}
        fewest = {name: e["min_num_assisters"] for name, e in named(make(**given)[1]).items() if "min_num_assisters" in e}
        self.assertTrue({"Engine", "Catalyst", "Silo", "Power First", "Heavy Works"} <= set(fewest))
        made = named(make(help_min="0", doom_n="2", cata_n="5", **given)[1])
        self.assertTrue(all("min_num_assisters" not in made[name] and made[name]["max_num_assisters"] for name in ("Engine", "Catalyst", "Silo", "Power First")))
        self.assertEqual((made["Heavy Works"]["min_num_assisters"], made["Engine"]["instance_count"], made["Catalyst"]["instance_count"]), (fewest["Heavy Works"], 2, 5))

    def test_more_works_for_the_engine_crew(self):
        def works(**given):
            made = make(flag="3", halley="28", halley_crew="16", **given)
            fabbers = named(made[1])
            counts = {name: [[t["value0"] for t in g if t.get("unit_type_string0") == HEAVY_WORKS] for g in e["build_conditions"]] for name, e in fabbers.items() if name in ("Engine Works Bot", "Engine Works More Bot")}
            return counts, named(made[2])["Engine Crew Bot"]["instance_count"], fabbers
        counts, crew, _ = works()
        self.assertEqual((counts, crew), ({"Engine Works Bot": [[1], [1]]}, 2))
        counts, crew, fabbers = works(doom_works="3")
        self.assertEqual((counts, crew), ({"Engine Works Bot": [[1], [1]], "Engine Works More Bot": [[3]]}, 3))
        counts, _, early = works(doom_works="3", doom_early="1")
        self.assertEqual(counts["Engine Works More Bot"], [[3], [1, 3]])
        ready = [t["boolean"] for t in early["Engine Works More Bot"]["build_conditions"][1] if t.get("unit_type_string0") == HEAVY_WORKS and t["compare0"] == ">="]
        self.assertEqual(ready, [False])   # a finished one
        self.assertEqual((fabbers["Engine Works More Bot"]["instance_count"], fabbers["Engine Works More Bot"]["priority"] > fabbers["Engine"]["priority"]), (2, True))

    def test_the_engine_crew_stays_at_its_work(self):
        given = {"flag": "3", "halley": "28", "halley_guard": "1", "pw_first": "20", "halley_hands": "8", "halley_first": "4", "doom_works": "3"}
        ranks = {name: e["priority"] for name, e in named(make(doom_pri="1013", doom_power="3", **given)[1]).items()}
        self.assertTrue(ranks["Engine Shield"] < ranks["Power First"] < ranks["Engine"] == ranks["Engine Works Tank"] < ranks["Engine Power"] < ranks["Engine Works More Tank"] < ranks["Engine Hands Works Tank"])
        before = named(make(**given)[1])
        self.assertNotIn("Engine Power", before)
        self.assertEqual((before["Engine"]["priority"], before["Engine Hands Works Tank"]["priority"]), (1004, 1007))

    def test_banked_metal_makes_advanced_fabbers(self):
        given = {"flag": "3", "quiet": "0.15", "rest_bank": "0.4"}
        self.assertNotIn("Rich Hands", named(make(**given)[2]))
        made = named(make(rich_hands="14", **given)[2])["Rich Hands"]
        self.assertTrue(all(any(t["test_type"] == "MetalStorageFrac" for t in g) and any(t.get("value0") == 14 for t in g) for g in made["build_conditions"]))

    def test_the_probes_of_a_moon_never_pass(self):
        def probes(entries):
            return [e for name, e in named(entries).items() if name.startswith("Probe ")]
        never = {"test_type": "PlanetCount", "compare0": ">=", "value0": 50000}
        _, fabbers, factories, platoons, _ = make(probe="3", flag="3", halley="40")
        self.assertTrue(probes(fabbers) and probes(factories) and probes(platoons))
        every = probes(fabbers) + probes(factories) + probes(platoons)
        logged = [tests[0] for e in every for tests in e["build_conditions"]]
        self.assertEqual(len({json.dumps(test, sort_keys=True) for test in logged}), len(logged))   # one that is like another logs nothing
        self.assertTrue(all(tests[1] == never and tests[0]["debug"] for e in every for tests in e["build_conditions"]))
        self.assertFalse(probes(make()[1]) + probes(make()[2]))

    def test_launchers_wait_for_the_engine_crew(self):
        waits = {"test_type": "UnitCount", "unit_type_string0": "Fabber & Advanced & Mobile & Air", "compare0": "<", "value0": 3}
        for asked, held in (({}, False), ({"silo_wait": "3"}, True)):
            for tests in named(make(silo="2", silo_mex="60", silo_bank="1", quiet="0", **asked)[1])["Silo"]["build_conditions"]:
                self.assertEqual(any(waits.items() <= t.items() for t in tests), held)

    def test_more_launchers_with_a_larger_economy(self):
        many = named(make(silo="2", silo_mex="60", silo_step="40", quiet="0")[1])["Silo"]["build_conditions"]
        self.assertEqual([t["value0"] for tests in many for t in tests if t.get("unit_type_string0") == EXTRACTORS], [60, 100, 140, 180, 220, 260])
        self.assertEqual([t["value0"] for tests in many for t in tests if t.get("unit_type_string0") == SILOS], [2, 4, 6, 8, 10, 12])

    def test_transports_stop_where_the_trip_needs_the_planet(self):
        made = make(races=ALL, **{"legion.ferry_until": "30"})
        for entries, name in ((made[1], "Ferry"), (made[2], "Ferry Boat")):
            for tests in named(entries)["Lg " + name]["build_conditions"]:
                self.assertTrue(count_all(EXTRACTORS, "<", 30) in tests or enemy_commander() in tests)
            self.assertFalse(any(enemy_commander() in tests for tests in named(entries)["Bg " + name]["build_conditions"]))

    def test_an_orbital_fabber_mines_where_it_settles(self):
        self.assertNotIn("Orbit Mine", named(make()[1]))
        for faction in ("", "Lg "):
            orbit = named(make(races=ALL, orb_mine="6")[1])
            gate, mine, trip = (orbit[faction + name] for name in ("Orbit Gate", "Orbit Mine", "Orbit Trip"))
            self.assertIn(count(EXTRACTORS, "<", 6), mine["build_conditions"][0])
            self.assertGreater(gate["priority"], mine["priority"])
            self.assertGreater(mine["priority"], trip["priority"])

    def test_small_groups_leave_a_guard_at_home(self):
        guarded = make(keep="4", att_min="4", band_max="6")
        self.assertIn(8, [test["value0"] for test in named(guarded[3])["Band"]["build_conditions"][0] if test["test_type"] == "UnitPoolCount"])
        self.assertEqual(max(squad["max_count"] for squad in guarded[4]["HarrowBand"]["units"]), 6)

    def test_air_fabbers_board_the_transports(self):
        air = make(races=ALL, ferry_air="1", ferry_won="3")
        self.assertFalse([name for name in named(air[2]) if name.endswith(("Tank Hands Crew", "Bot Hands Crew"))])
        for faction, tag in (("", ""), ("Lg ", "Lg"), ("Bg ", "Bg"), ("Ex ", "Ex")):
            for name in ("Ferry", "Ferry Safe"):
                self.assertEqual(named(air[1])[faction + name]["builders"], ["Hw%sAirFab" % tag])
            self.assertIn(faction + "Air Hands Crew", named(air[2]))
        self.assertIn(count("Fabber & Basic & Mobile & Air - Orbital", ">=", 1, False), named(air[1])["Ferry"]["build_conditions"][1])
        self.assertNotIn("Air Hands Crew", named(make()[2]))
        self.assertNotIn("Air Hands Crew", named(make(ferry_air="1", ferry="0")[2]))
        both = named(make(ferry_air="2", ferry_won="3")[1])["Ferry"]
        self.assertEqual(both["builders"], ["HwTankFab", "HwAirFab"])
        self.assertIn(count("Fabber & Basic & Mobile & (Tank | Air) - Orbital", ">=", 1, False), both["build_conditions"][1])

    def test_a_land_fabber_flies_only_from_a_planet_with_the_enemy_on_it(self):
        """Its transport hangs over water for good. An air fabber gets down everywhere, and raises works for more of its kind"""
        _, fabbers, factories, _, _ = make(ferry_air="3", flag="3", halley="60")
        fabbers, factories = named(fabbers), named(factories)
        for name in ("Ferry", "Ferry Safe"):
            land, air = fabbers[name], fabbers[name + " Air"]
            self.assertEqual((land["builders"], air["builders"]), (["HwTankFab"], ["HwAirFab"]))
            self.assertEqual(land["shared_instance_count"], air["shared_instance_count"])
            for tests in land["build_conditions"]:
                self.assertTrue(yes("EnemySurfacePresenceOnPlanet") in tests and count_all(FLAGS, "<", 1) in tests)
            for tests in air["build_conditions"]:
                self.assertTrue(no("EnemySurfacePresenceOnPlanet") in tests or count_all(FLAGS, ">=", 1) in tests)
        early = named(make(ferry_air="3", flag="3", ferry_land="12")[1])
        self.assertEqual(early["Ferry Safe"]["build_conditions"], [fabbers["Ferry Safe"]["build_conditions"][0], fabbers["Ferry Safe"]["build_conditions"][0][:-2] + [count_all(EXTRACTORS, "<", 12)]])
        self.assertEqual(fabbers["Engine Works Air"]["builders"], ["HwAirFab"])
        self.assertEqual(factories["Engine Crew Air"]["builders"], ["HwAirWorks2"])
        self.assertEqual(len(factories["Air Hands Crew"]["build_conditions"]), 2)

    def test_a_won_planet_sends_fabbers_to_the_enemy(self):
        """Aircraft don't count for the crew, empty transports elsewhere don't count as boats, and the number of extractors doesn't matter"""
        plain, more = make(), make(ferry_won="3")
        self.assertNotIn("Tank Hands Crew", named(plain[2]))
        crew = named(more[2])["Tank Hands Crew"]["build_conditions"]
        tanks, bots = "Fabber & Basic & Mobile & Tank - Orbital", "Fabber & Basic & Mobile & (Bot | Tank) - Orbital"
        self.assertIn(count(tanks, "<", 3), crew[0])
        self.assertIn(count(bots, "<", 3), named(make(ferry_won="3", ferry_tank="0")[2])["Bot Hands Crew"]["build_conditions"][0])
        self.assertIn(count(bots, "<", 3), named(make(races="bugs")[2])["Bg Tank Hands Crew"]["build_conditions"][0])   # their tank factory's fabber is a bot
        for entries, name in ((1, "Ferry"), (2, "Ferry Boat")):
            old, new = (named(tree[entries])[name]["build_conditions"] for tree in (plain, more))
            self.assertEqual(new[:-1], old)
            self.assertFalse([t for t in new[-1] if t["test_type"] == "UnitCount"])
            self.assertIn("PlanetWithoutPresence", [t["test_type"] for t in new[-1]])

    def test_a_landing_party_flies_and_no_land_fabber_goes_ahead_of_it(self):
        """A transport with a land fabber may hang over the enemy's planet for good, and shut it"""
        _, fabbers, factories, _, _ = make(beach="2", ferry_won="3", races="legion")
        fabbers, factories = named(fabbers), named(factories)
        for tag, faction in (("", ""), ("Lg", "Lg ")):
            self.assertEqual(["Hw%sAirFab2" % tag], fabbers[faction + "Beach"]["builders"])
            self.assertGreater(fabbers[faction + "Beach"]["priority"], fabbers[faction + "Ferry"]["priority"])
            unruled = [enemy_ratio(">=", build.PARAMS["won"]), count(HOME_ARMY.replace("Custom58", "Custom1") if tag else HOME_ARMY, "<", build.PARAMS["won_army"], False)]
            self.assertEqual(unruled, [next(t for t in group if t in unruled) for group in fabbers[faction + "Ferry"]["build_conditions"]])
            self.assertIn(faction + "Beach Works", fabbers)
            self.assertIn(count("Fabber & Advanced & Mobile & Air", "<", 2), factories[faction + "Beach Hands"]["build_conditions"][0])
            self.assertNotIn(faction + "Tank Hands Crew", factories)
        self.assertNotIn("Beach", named(make()[1]))
        grounded = make(beach="2", ferry="0")
        self.assertFalse([name for part in grounded[1:3] for name in named(part) if "Beach" in name])

    def test_launchers_get_missiles_without_anti_nukes(self):
        rockets = [name for name in named(make(silo="8", anti="0", anti_all="0")[2]) if "Rocket" in name]
        self.assertEqual(rockets, ["Rocket"])

    def test_the_land_army_leaves_room_under_the_unit_limit(self):
        """On each planet, for the basic and the advanced ones"""
        factories = named(make(army_top="700", quiet="0")[2])
        full = count(HOME_ARMY, "<", 700, False)
        for name in ("Ant", "Dox", "Inferno", "Leveler"):
            self.assertTrue(all(full in group for group in factories[name]["build_conditions"]), name)
        self.assertFalse([name for name, e in named(make()[2]).items() if any(full in group for group in e["build_conditions"])])
        factories = named(make(races=ALL, **{"exiles.army_top": "700"})[2])
        for name, mark in (("Bg Belcher", "Custom2"), ("Bg Ant", "Custom2"), ("Ex Ant", "Custom6")):
            self.assertIn(count(HOME_ARMY.replace("Custom58", mark), "<", 700, False), factories[name]["build_conditions"][0], name)
        for name in ("Ex Meerkat", "Ex MortarBoat"):
            self.assertNotIn(count(HOME_ARMY.replace("Custom58", "Custom6"), "<", 700, False), factories[name]["build_conditions"][0], name)

    def test_the_army_stops_growing_where_the_land_is_won(self):
        """It goes on with one planet, against an army that can still fight, and up to the number"""
        plain, won = (named(make(quiet="0", **more)[2])["Leveler"]["build_conditions"] for more in ({}, {"won_top": "300"}))
        self.assertEqual(len(won), 3 * len(plain))
        self.assertEqual([group[-1] for group in won[:3]], [ONE_PLANET, enemy_ratio(">=", build.PARAMS["won"]), count(HOME_ARMY, "<", 300, False)])
        own = named(make(races="bugs", won_top="300", army_top="700")[2])["Bg Belcher"]["build_conditions"]   # a unit that only the faction has
        mine = HOME_ARMY.replace("Custom58", "Custom2")
        self.assertTrue(all(count(mine, "<", 700, False) in group for group in own))
        self.assertEqual([sum(test in group for group in own) for test in (ONE_PLANET, enemy_ratio(">=", build.PARAMS["won"]), count(mine, "<", 300, False))], [len(own) // 3] * 3)

    def test_launchers_wait_for_metal_and_for_each_other(self):
        tree = make(silo="3", silo_deep="20", salvo="3")
        self.assertIn(count_all(DEEP_EXTRACTORS, ">=", 20), named(tree[1])["Silo"]["build_conditions"][0])
        self.assertIn(count(SILOS, ">=", 3, False), named(tree[2])["Rocket"]["build_conditions"][0])
        plain, more = (named(make(**given)[2])["Arkyd"]["build_conditions"] for given in ({}, {"silo_eyes": "4"}))
        self.assertEqual(more[:-1], plain)
        self.assertIn(count_all(SILOS, ">=", 1), more[-1])

    def test_anti_air_towers_round_the_commander(self):
        self.assertNotIn("Flak Guard", named(make()[1]))
        guard = named(make(flak_com="8")[1])["Flak Guard"]
        self.assertIn(count(FLAK, "<", 8), guard["build_conditions"][0])
        self.assertIn("Commander", str(guard["placement_rules"]))

    def test_mine_tasks(self):
        entries = named(make()[1])
        self.assertEqual([entries[name]["task_type"] for name in ("Mine", "Deep Mine")], ["AreaBuild", "AreaBuild"])
        for name in ("Mine Commander", "Deep Mine Commander Quiet"):   # a Commander can't carry out AreaBuild
            self.assertNotIn("task_type", entries[name])

    def test_fabbers_far_from_home_have_their_own_mines_first(self):
        """They would take the places that the fabbers at home share with them"""
        for given in ({}, {"mine_pri": "872"}):
            with self.subTest(given):
                entries = named(make(**given)[1])
                self.assertEqual([entries["Mine " + kind]["priority"] - entries["Mine Up"]["priority"] for kind in ("Far", "Quiet")], [1, -1])

    def test_safe_trips_to_metal_after_the_first_extractors(self):
        fabbers = named(make(mine_safe="10")[1])
        self.assertEqual([(fabbers[name].get("task_type"), fabbers[name]["build_conditions"][0][-1]["compare0"]) for name in ("Mine", "Mine One")], [("AreaBuild", "<"), (None, ">=")])
        self.assertEqual(fabbers["Mine"]["shared_instance_count"], fabbers["Mine One"]["shared_instance_count"])
        self.assertNotIn("Mine One", named(make()[1]))

    def test_small_groups(self):
        templates = make(band_max="8")[4]
        self.assertEqual([templates[name]["units"][0]["max_count"] for name in ("HarrowBand", "HarrowHost")], [8, 70])

    def test_armed_scouts(self):
        platoons, templates = make(prowl="4", prowl_n="2")[3:]
        prowl, squad = named(platoons)["Prowl"], templates["HarrowProwl"]["units"][0]
        self.assertEqual((prowl["instance_count"], prowl["task_type"], squad["min_count"], squad["max_count"]), (4, "Scout", 2, 2))
        self.assertGreater(prowl["priority"], named(platoons)["Horde"]["priority"])
        self.assertNotIn("HarrowProwl", make()[4])

    def test_raiders_leave_as_they_come(self):
        platoons, templates = make(raid="6", raid_n="2")[3:]
        raid, squad = named(platoons)["Raid"], templates["HarrowRaid"]["units"][0]
        self.assertEqual((raid["instance_count"], raid["task_type"], squad["min_count"], squad["max_count"]), (6, "LandAttack", 1, 2))
        self.assertGreater(raid["priority"], named(platoons)["Horde"]["priority"])
        self.assertNotIn("HarrowRaid", make()[4])

    def test_scouts_go_with_the_army_against_units_that_only_mine_vision_sees(self):
        given = {"races": ALL, "mine_eyes": "0.1", "exiles.mine_eyes": "0"}
        factories, platoons, templates = make(**given)[2:]
        ours = [name for name in named(factories) if name.endswith("Mine Eyes")]
        self.assertEqual(ours, ["Mine Eyes", "Lg Mine Eyes", "Bg Mine Eyes"])   # the Exiles' Meerkats see mines
        for group in named(factories)["Lg Mine Eyes"]["build_conditions"]:
            self.assertEqual((group[0]["test_type"], group[0]["unit_type_string0"]), ("HaveSeenEnemyUnits", "Mobile & Custom6"))
        groups = named(platoons)
        for name in ("Band", "Host", "Horde", "Away Host", "Away Band"):
            plain, eyes = groups[name], groups[name + " Eyes"]
            self.assertEqual(eyes["priority"], plain["priority"])
            for group, tests in zip(plain["build_conditions"], eyes["build_conditions"]):   # never both at once
                self.assertEqual((group[:-1], group[-1]["boolean"], tests[-1]["boolean"]), (tests[:-1], False, True))
            self.assertEqual(templates[eyes["to_build"]]["units"][:-1], templates[plain["to_build"]]["units"])
            squad = templates[eyes["to_build"]]["units"][-1]
            self.assertEqual((squad["min_count"], squad["unit_types"]), (0, "Scout & Land & Mobile & (Custom58 | Custom1 | Custom2)"))
        self.assertEqual([(groups[name]["to_build"], groups[name]["instance_count"]) for name in ("Eye Land", "Eye Land Eyes")], [("HarrowEyeLand", -1), ("HarrowEyeLand", 2)])
        alone = make(races=ALL, **{"legion.mine_eyes": "0.1"})
        self.assertIn("Scout & Land & Mobile & (Custom1)", [squad["unit_types"] for squad in alone[4]["HarrowBandEyes"]["units"]])
        self.assertNotIn("Mine Eyes", named(alone[2]))
        self.assertNotIn("HarrowBandEyes", make(races=ALL)[4])

    def test_fighters_scout_where_nothing_else_can(self):
        platoons, templates = make(races="bugs", eye_wing="2")[3:]
        self.assertGreater(named(platoons)["Eye Wing"]["priority"], named(platoons)["Watch"]["priority"])
        self.assertEqual(named(platoons)["Eye Wing"]["instance_count"], 2)
        self.assertIn("HarrowEyeWing", templates)

    def test_fighters_before_more_air_fabbers_on_islands(self):
        factories = named(make(sky_sea="6")[2])
        self.assertGreater(factories["Hummingbird Sea"]["priority"], factories["Air Hands"]["priority"])
        self.assertNotIn("Hummingbird Sea", named(make()[2]))
        self.assertGreater(named(make(wing="3")[2])["Hummingbird Early"]["priority"], factories["Air Hands"]["priority"])
        self.assertNotIn("Hummingbird Early", factories)

    def test_extra_ships_keep_to_the_rule_for_warships(self):
        """An extra unit with "like" takes the conditions of that entry too, with the faction's mark"""
        factories = named(make(races=ALL, **{"exiles.more": "MortarBoat:0.3"})[2])
        mortar, croc = factories["Ex MortarBoat"]["build_conditions"], factories["Ex Orca"]["build_conditions"]
        self.assertEqual([group[1:] for group in mortar], croc)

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

    def test_every_faction_can_reach_another_planet(self):
        """A pad entry for a transport or an orbital fabber that can pass, and the entry that boards it"""
        for tag in ("Lg", "Bg", "Ex"):
            with self.subTest(tag):
                boats = named(self.factories)["%s Ferry Boat" % tag]
                self.assertEqual(boats["builders"], ["Hw%sOrbitalLauncher" % tag])
                self.assertIn(boats["to_build"], self.units)
                self.assertEqual(named(self.fabbers)["%s Ferry" % tag]["task_type"], "TransportToPlanet")

    def test_orbital_fabbers_build_the_plants_that_no_other_fabber_can(self):
        def own_plants(**given):
            return [item for item in make(races=ALL, **given)[1] if item.get("to_build") == "GeothermalPlant" and item["name"].startswith("Harrow Ex ")]
        self.assertFalse(own_plants())   # the Exiles' own fabbers can't
        plant, = own_plants(**{"exiles.orb_plant": "1"})
        self.assertEqual(plant["builders"], ["HwOrbFabs"])
        self.assertNotIn("min_num_assisters", plant)   # one orbital fabber alone can't have helpers
        self.assertIn("Commander & Custom6", [test.get("unit_type_string0") for test in plant["build_conditions"][0]])   # the builders' key is the base game's too
        later, = own_plants(**{"exiles.orb_plant": "1", "gate_ahead": "2"})   # on another planet the teleporter comes first
        self.assertEqual(len(later["build_conditions"]), 2 * len(plant["build_conditions"]))
        with self.assertRaises(SystemExit):   # Legion's and the Bugs' orbital fabbers can't
            make(races=ALL, orb_plant="1")
        hands = named(make(races=ALL, **{"exiles.orb_plant": "2"})[2])
        self.assertNotIn("Plant Hands", hands)
        free, few = hands["Ex Plant Hands"]["build_conditions"][0]
        self.assertEqual((free["test_type"], free["boolean"], few["value0"]), ("AllEnergySpotsFull", False, 2))

    def test_a_faction_whose_advanced_plant_is_no_better_builds_basic_ones(self):
        def plants(key, **given):
            return sorted(item["name"] for item in make(races=ALL, grid="2", pw_first="20", **given)[1] if item.get("to_build") == key)
        self.assertTrue(plants("HwExPower2"))
        self.assertFalse(plants("HwExPower2", **{"exiles.pw2": "0"}))
        self.assertEqual(plants("HwLgPower2"), plants("HwLgPower2", **{"exiles.pw2": "0"}))
        grid = named(make(races=ALL, grid="2", **{"exiles.pw2": "0"})[1])["Ex Grid"]
        self.assertEqual((grid["instance_count"], grid["build_conditions"][0][1]["value0"]), (8, build.PARAMS["grid_e"]))

    def test_how_many_first_advanced_extractors_at_once(self):
        def first(**given):
            return named(make(deep_first="5", **given)[1])["Deep Mine First"]["instance_count"]
        self.assertEqual((first(), first(deep_first_n="6")), (2, 6))

    def test_a_given_setting_comes_before_the_table(self):
        def most(name, **given):
            return [test["value0"] for test in named(make(races=ALL, **given)[2])[name]["build_conditions"][0] if test.get("compare0") == "<"][0]
        table = races.RACES["exiles"]["params"]["fab_max"]
        self.assertNotEqual(table, build.PARAMS["fab_max"])
        self.assertEqual([most("%s Hands" % tag) for tag in ("Bot", "Ex Bot")], [build.PARAMS["fab_max"], table])
        self.assertEqual([most("%s Hands" % tag, fab_max="7") for tag in ("Bot", "Ex Bot")], [7, 7])
        self.assertEqual([most("%s Hands" % tag, fab_max="7", **{"exiles.fab_max": "9"}) for tag in ("Bot", "Lg Bot", "Ex Bot")], [7, 7, 9])

    def test_a_faction_without_the_chosen_factory(self):
        for given in ({"works2": "bot"}, {"bugs.works2": "bot"}):
            with self.subTest(given), self.assertRaisesRegex(SystemExit, "the bugs have no factory for works2=bot"):
                make(races=ALL, **given)

    def test_missing_roles_leave_entries_out(self):
        self.assertNotIn("HwGrenadier", races.RACES["legion"]["units"])
        self.assertNotIn("Lg Grenadier", named(self.factories))

    def test_hover_tanks_raid_alone(self):
        _, _, factories, platoons, templates = make(races=ALL, rovers="6")
        self.assertTrue({"Ex Stryker", "Lg Stryker", "Stryker"} <= set(named(factories)))
        self.assertNotIn("Bg Stryker", named(factories))   # the Bugs have none, and theirs swim
        self.assertGreater(named(platoons)["Rovers"]["priority"], named(platoons)["Horde"]["priority"])
        self.assertEqual(templates["HarrowRovers"]["units"][0]["min_count"], 1)
        self.assertNotIn("HarrowRovers", make(races="legion+bugs")[4])

    def test_one_faction_crosses_inwards_only(self):
        """The platoons are shared, so each group stands there twice: as it was for the others, and stricter for the one whose Commander has the mark"""
        none = {race + ".cross_in": "0" for race in ("legion", "bugs", "exiles")}
        plain, own = (named(make(races=ALL, **{**none, **more, "legion.cross_rest": "0"})[3])["Crossing Now"]["build_conditions"] for more in ({}, {"bugs.cross_in": "1"}))
        self.assertNotIn("OtherPlanetNeedsLandUnitAssistance", str(plain))
        marks = [[t for t in group if "Custom2" in t.get("unit_type_string0", "")] for group in own]
        self.assertTrue(all(len(mark) == 1 for mark in marks))
        for group, (mark,) in zip(own, marks):
            self.assertEqual(mark["compare0"] == ">=", "OtherPlanetNeedsLandUnitAssistance" in [t["test_type"] for t in group])
            if mark["compare0"] == "<":
                self.assertIn([t for t in group if t is not mark], plain)

    def test_fabbers_help_on_less_energy_while_metal_lies_unused(self):
        plain, rich = (named(make(lend_rich=value)[1])["Lend a Hand"]["build_conditions"] for value in ("0", "0.05"))
        self.assertEqual(rich[:-1], plain)
        self.assertEqual([t["test_type"] for t in rich[-1]], ["MetalStorageFrac", "EnergyStorageFrac"])

    def test_many_builders_for_the_first_advanced_factory(self):
        plain, pushed = (named(make(adv_push=value)[1]) for value in ("0", "6"))
        self.assertNotIn("Lend a Hand First Works", plain)
        self.assertEqual(pushed["Heavy Works"]["min_num_assisters"], 6)
        self.assertEqual(pushed["Heavy Works More"], plain["Heavy Works More"])
        help_it, = pushed["Lend a Hand First Works"]["build_conditions"]
        self.assertEqual(help_it, [count(HEAVY_WORKS, "<", 1, False), count(HEAVY_WORKS, ">=", 1)])

    def test_bot_fabbers_only_without_a_tank_factory(self):
        plain, one = (named(make(tank_hands=value)[2]) for value in ("0", "1"))
        for name in ("Bot Hands Early", "Bot Hands"):
            for before, after in zip(plain[name]["build_conditions"], one[name]["build_conditions"]):
                self.assertEqual(after, before + [count(TANK_WORKS, "<", 1, False)])
        self.assertEqual(plain["Tank Hands"], one["Tank Hands"])

    def test_a_landing_is_met_before_it_grows(self):
        given = {"races": "exiles", "exiles.flag": "3", "exiles.flag_mex": "20"}
        self.assertNotIn("Rout Exiles", named(make(**given)[3]))
        made = named(make(**{"exiles.rout": "12"}, **given)[3])
        self.assertNotIn("Rout", made)
        tests = made["Rout Exiles"]["build_conditions"][0]
        self.assertEqual([t["value0"] for t in tests if t["test_type"] == "UnitPoolCount"], [12])
        self.assertTrue(enemy_commander("<=") in tests and elsewhere({"flag": 3}) in tests)
        self.assertTrue(made["Host Exiles"]["priority"] < made["Rout Exiles"]["priority"] < made["Horde Exiles"]["priority"])

    def test_a_faction_has_group_sizes_of_its_own(self):
        """Its groups stand beside those of the others, and the Commander's mark tells them apart"""
        same = {"exiles.att_mid": "28", "exiles.att_big": "55", "exiles.band_max": "30"}   # as every other faction has them
        plain = make(races=ALL, **same)
        own = make(races=ALL, **{**same, "exiles.att_mid": "40", "exiles.keep": "4", "exiles.band_max": "6"})
        before, after = named(plain[3]), named(own[3])
        self.assertEqual(set(after) - set(before), {name + " Exiles" for name in ("Horde", "Host", "Band", "Away Host", "Away Band")})
        for name in ("Horde", "Host", "Band", "Away Host", "Away Band"):
            for old, new, mine in zip(before[name]["build_conditions"], after[name]["build_conditions"], after[name + " Exiles"]["build_conditions"]):
                self.assertEqual(new[1:], old)
                self.assertEqual([(t["compare0"], "Custom6" in t["unit_type_string0"]) for t in (new[0], mine[0])], [("<", True), (">=", True)])
        self.assertEqual([t["value0"] for t in after["Host Exiles"]["build_conditions"][0] if t["test_type"] == "UnitPoolCount"], [40])
        self.assertEqual([own[4][name]["units"][0]["max_count"] for name in ("HarrowBand", "HarrowBandExiles")], [30, 6])
        self.assertEqual(make(races=ALL, att_mid="40")[3], make(races=ALL, **{"att_mid": "40", "exiles.att_mid": "40"})[3])

    def test_a_planet_with_an_enemy_base_attacks_before_it_sends_help(self):
        more = {"exiles.cross_in": "0", "bugs.cross_in": "0", "legion.cross_in": "1"}
        before, after = (named(make(races=ALL, **more, **few)[3]) for few in ({"exiles.cross_rest": "0"}, {"cross_rest": "12"}))
        self.assertNotIn("Crossing Rest", before)
        self.assertTrue(after["Crossing Rest"]["priority"] < after["Band"]["priority"] < after["Crossing Now"]["priority"])
        marked = [group for group in after["Crossing Now"]["build_conditions"] if "Custom1" in str(group) and "OtherPlanetNeedsLandUnitAssistance" in str(group)]
        self.assertTrue(marked and all("EnemySurfacePresenceOnPlanet" in str(group) for group in marked))
        self.assertIn("Custom1", str(after["Crossing Rest"]["build_conditions"]))
        self.assertNotIn("Crossing Rest", named(make(races=ALL, cross_rest="12", **{**more, "legion.cross_in": "0"})[3]))
        few = named(make(races=ALL, cross_rest="12", cross_n="2", **more)[3])
        self.assertEqual({few[name]["instance_count"] for name in ("Crossing", "Crossing Now", "Crossing Rest")}, {2})
        both = {"exiles.cross_in": "0", "exiles.cross_rest": "0", "bugs.cross_in": "1", "legion.cross_in": "1"}   # and one of two that cross inwards has the rule for itself
        plain, own = (named(make(races=ALL, **both, **given)[3]) for given in ({"legion.cross_rest": "0"}, {"legion.cross_rest": "12"}))
        for name in ("Crossing", "Crossing Now"):
            unlike = [(old, new) for old, new in zip(plain[name]["build_conditions"], own[name]["build_conditions"]) if old != new]
            self.assertEqual([new[len(old):] for old, new in unlike], [[count_all("Commander & (Custom1)", "<", 1)]])
        self.assertEqual([group[-1] for group in own["Crossing Rest"]["build_conditions"]], [count_all("Commander & (Custom1)", ">=", 1)])
        with self.assertRaises(SystemExit):
            make(races=ALL, **both, **{"legion.cross_rest": "12", "bugs.cross_rest": "20"})
        safe = {"cross_go": "0", **more}   # without the entry for help at once there's none to hold back
        self.assertEqual(make(races=ALL, cross_rest="12", **safe)[3], make(races=ALL, **safe, **{"exiles.cross_rest": "0"})[3])

    def test_early_raiders_leave_by_themselves(self):
        """Bombers in pairs, for one faction alone"""
        _, _, factories, platoons, templates = make(races=ALL, **{"exiles.sting": "4", "legion.sting": "0"})
        self.assertIn("Ex Bumblebee Early", named(factories))
        self.assertFalse({"Lg Bumblebee Early", "Bumblebee Early"} & set(named(factories)))
        squad = templates["HarrowSting"]["units"][0]
        self.assertEqual(squad["min_count"], 2)
        self.assertTrue(squad["unit_types"].endswith("& (Custom6)"), squad["unit_types"])
        self.assertNotIn("PlanetHighestEnemyArmyThreatRatio", [t["test_type"] for t in named(platoons)["Sting"]["build_conditions"][0]])
        self.assertNotIn("HarrowSting", make(races=ALL, **{"legion.sting": "0"})[4])

    def test_far_behind_at_sea(self):
        """Off unless asked for, before the land factories, and below the 2 that the engine gives a side without ships"""
        self.assertNotIn("Sea Surge", named(make()[1]))
        fabbers = named(make(surge="1.5")[1])
        surge = fabbers["Sea Surge"]
        self.assertGreater(surge["priority"], fabbers["Sea Answer"]["priority"])
        behind = [t["value0"] for g in surge["build_conditions"] for t in g if t["test_type"] == "PlanetHighestEnemyArmyThreatRatio"]
        self.assertTrue(behind and all(value < 2 for value in behind), behind)

    def test_basic_factories_wait_for_the_first_advanced_one(self):
        """All but the first few, and not when metal piles up"""
        fabbers = named(make(adv_hold="7")[1])
        for name in ("Tank Works", "Bot Works Bank", "Air Works More", "Sea Answer"):
            for reason in (count(WORKS, "<", 7), count(HEAVY_WORKS, ">=", 1, False), metal_banked(0.5)):
                self.assertTrue(any(reason in group for group in fabbers[name]["build_conditions"]), name)
        self.assertEqual(fabbers["Heavy Works"], named(make()[1])["Heavy Works"])

    def test_the_commander_has_work_of_its_own(self):
        """Beside itself, and with a count that no fabber uses up"""
        plain, busy = named(make()[1]), named(make(com_fac="1", com_pw="1.0")[1])
        own = {"Tank Works Beside", "Bot Works Beside", "Power Commander"}
        self.assertEqual({name for name in busy if name not in plain}, own)
        for name in own:
            self.assertEqual(busy[name]["builders"], ["HwCommander"])
            self.assertEqual(busy[name]["placement_rules"]["unit_count_rules"][0]["unit_type_string"], "Commander")
            self.assertNotIn(busy[name].get("shared_instance_count"), {e.get("shared_instance_count") for e in plain.values()} - {None})
        self.assertEqual({name: busy[name] for name in plain}, plain)

    def test_basic_factories_open_the_way_to_an_advanced_one(self):
        """An even game may never bring the extractors that it asks for otherwise"""
        plain, more = (named(make(**given)[1])["Heavy Works"]["build_conditions"] for given in ({}, {"adv_works": "12"}))
        added = [group for group in more if group not in plain]
        self.assertEqual(len(more) - len(plain), len(added))
        self.assertTrue(added)
        for group in added:
            self.assertTrue(any(test.get("value0") == 12 and "Factory" in test["unit_type_string0"] for test in group))
            self.assertFalse(any("MetalProduction" in test.get("unit_type_string0", "") for test in group))

    def test_support_waits_for_fighters(self):
        """Together, not each kind for itself. Flak against a fleet of aircraft doesn't wait"""
        plain, limited = (named(make(races=ALL, **given)[2]) for given in ({"exiles.core": "0"}, {}))
        changed = {name for name in plain if plain[name] != limited[name]}
        self.assertEqual(changed, {"Ex Stryker", "Ex Grenadier", "Ex Meerkat", "Ex Spinner"})
        for name in changed:
            for group in limited[name]["build_conditions"]:
                self.assertTrue(any(test.get("value0") == 0.25 and "Hover | Artillery" in test["unit_type_string0"] for test in group), name)

    def test_a_land_scout_comes_after_the_first_fabbers(self):
        """The Exiles' is a tank with radar. It goes scouting before an attack group can take it"""
        units, _, factories, platoons, templates = make(races=ALL, **{"exiles.spy": "2"})
        first = named(factories)["Ex Skitter First"]
        self.assertTrue(units[first["to_build"]]["spec_id"].endswith("meerkat.json"))
        self.assertGreater(first["priority"], named(factories)["Ex Tank Hands Early"]["priority"])
        self.assertNotIn("Skitter First", named(factories))
        spy = named(platoons)["Spy"]
        self.assertEqual((spy["task_type"], spy["instance_count"]), ("Scout", 2))
        self.assertGreater(spy["priority"], max(e["priority"] for e in platoons if e["task_type"] == "LandAttack"))
        self.assertTrue(templates["HarrowSpy"]["units"][0]["unit_types"].endswith("& (Custom6)"))
        plain = make(races=ALL)
        self.assertNotIn("HwSpy", plain[0])
        self.assertNotIn("HarrowSpy", plain[4])

    def test_units_that_see_mines_go_with_a_group(self):
        """They have no weapon against ground units, so a group of them alone would only die"""
        for seers, squads in (("0", []), ("1", ["Defense"])):
            _, _, _, platoons, templates = make(races=ALL, seers=seers)
            for name in ("HarrowBand", "HarrowCrossing"):
                rows = [row for row in templates[name]["units"] if "& Recon" in row["unit_types"]]
                self.assertEqual([row["squad"] for row in rows], squads)
                self.assertEqual("- Recon" in templates[name]["units"][0]["unit_types"], seers == "1", name)
            pools = {t["unit_type_string0"] for g in named(platoons)["Band"]["build_conditions"] for t in g if t["test_type"].startswith("UnitPoolCount")}
            self.assertTrue(pools)
            self.assertTrue(all(("- Recon" in types) == (seers == "1") for types in pools), pools)

    def test_shares_of_units_that_only_a_faction_has(self):
        """0 leaves one out, and a name that isn't in the list stops the build"""
        self.assertNotIn("Ex Stalker", named(self.factories))
        factories = named(make(races=ALL, **{"exiles.more": "Stalker:0.3", "bugs.more": "Belcher:0.5/Bombardier:0", "legion.more": "Mortar:0.4"})[2])
        self.assertEqual([factories[name]["build_conditions"][0][0]["value0"] for name in ("Ex Stalker", "Bg Belcher")], [0.3, 0.5])
        self.assertNotIn("Bg Bombardier", factories)
        self.assertIn("Lg Mortar", factories)
        with self.assertRaises(SystemExit):
            make(races="bugs", more="Stalker:0.3")

    def test_a_setting_for_a_borrowed_builder(self):
        """Exiles borrow the base game's orbital fabber, so the Commander tells which of the two entries is whose"""
        both, none = (named(make(races=ALL, **more)[1]) for more in ({}, {"exiles.gas": "0"}))
        self.assertNotIn("Custom6", str(both["Jig"]))
        self.assertNotIn("Ex Jig", {**both, **none})
        self.assertTrue(all(group[-1] == count_all("Commander & Custom6", "<", 1) for group in none["Jig"]["build_conditions"]))
        later = named(make(races=ALL, **{"exiles.gas": "3"})[1])
        self.assertEqual(len(later["Ex Jig"]["build_conditions"]), len(later["Jig"]["build_conditions"]))
        self.assertTrue(all(group[-1] == count_all("Commander & Custom6", ">=", 1) for group in later["Ex Jig"]["build_conditions"]))
        self.assertEqual(later["Ex Jig"]["builders"], later["Jig"]["builders"])
        alone = named(make(races=ALL, gas="0", **{"exiles.gas": "8"})[1])
        self.assertEqual({name for name in alone if name.endswith(("Jig", "Orbit Trip", "Orbit Gate")) and not name.startswith(("Bg", "Lg"))}, {"Ex Jig", "Ex Orbit Trip", "Ex Orbit Gate"})
        self.assertEqual(alone["Ex Orbit Gate"]["to_build"], both["Orbit Gate"]["to_build"])

    def test_the_exiles_name_their_advanced_extractor(self):
        units, fabbers = make(races=ALL)[:2]
        self.assertIn("ExilesAdvancedMetalExtractor", units)   # without it they build no extractors at all
        self.assertIn("ExilesAdvancedMetalExtractor", {item.get("to_build") for item in fabbers})

    def test_advanced_tanks_before_advanced_fabbers(self):
        def tests(name, **changes):
            return str(named(make(races="bugs", **changes)[2])[name]["build_conditions"])
        guns = "Tank & Advanced & Mobile & Offense & Land"
        self.assertNotIn(guns, tests("Bg Heavy Hands"))
        self.assertEqual(tests("Bg Heavy Hands", guns2="4").count(guns), 2)

    def test_advanced_bots_in_place_of_tanks(self):
        fabbers, factories = (named(part) for part in make(races="exiles", **{"exiles.works2": "bot", "exiles.vfab": "2"})[1:3])
        works = fabbers["Ex Heavy Works"]
        self.assertEqual((works["to_build"], set(works["builders"])), ("HwExBotWorks2", {"HwExBotFab", "HwExBotFab2", "HwExTankFab", "HwExAirFab"}))
        self.assertIn("Factory & Advanced & Bot", str(works["build_conditions"]))
        self.assertEqual((factories["Ex Slammer"]["builders"], factories["Ex Heavy Hands"]["to_build"]), (["HwExBotWorks2"], "HwExBotFab2"))
        self.assertNotIn("Ex Leveler", factories)
        self.assertEqual(fabbers["Heavy Works"]["to_build"], "HwVehicleWorks2")   # the base game's own keep the tanks
        self.assertIn("Ex Bot Hands Master", factories)

    def test_more_advanced_works_without_advanced_fabbers(self):
        fabbers = "Fabber & Advanced & Mobile"
        self.assertIn(fabbers, str(named(make()[1])["Heavy Works More"]["build_conditions"]))
        self.assertNotIn(fabbers, str(named(make(hands2="0")[1])["Heavy Works More"]["build_conditions"]))

    def test_only_the_first_air_scout_comes_before_fabbers(self):
        works = named(make(eyes="2", eyes_late="497")[2])
        self.assertGreater(works["Firefly"]["priority"], works["Air Hands"]["priority"])
        self.assertGreater(works["Air Hands"]["priority"], works["Firefly Late"]["priority"])
        self.assertEqual([[test["value0"] for test in works[name]["build_conditions"][0] if "value0" in test] for name in ("Firefly", "Firefly Late")], [[1], [2]])
        self.assertNotIn("Firefly Late", named(make(eyes="2")[2]))

    def test_borrowed_orbital_fabbers_keep_the_base_games_entries(self):
        """Without a quiet home the Exiles' only orbital fabber, the base game's, goes to a free planet at once. In a tree without them the base game's entries stay as they are"""
        fabbers, without = named(make(races=ALL, **PLAIN)[1]), named(make(races="legion+bugs")[1])
        trip = fabbers["Ex Orbit Trip"]["build_conditions"]
        self.assertEqual([len(trip), len(fabbers["Orbit Trip"]["build_conditions"])], [1, 2])
        self.assertNotIn(count(ORBITAL_FABBERS, ">=", 2), trip[0])
        for name in ("Orbit Trip", "Vanguard Trip", "Orbit Assist"):
            self.assertEqual([group[:-1] for group in fabbers[name]["build_conditions"]], without[name]["build_conditions"], name)
        self.assertFalse({"Ex Vanguard Trip", "Ex Orbit Assist"} & set(fabbers))

    def test_every_faction_has_scouts(self):
        """The Bugs' air scout can't be built, so they need land scouts"""
        self.assertEqual(named(self.factories)["Bg Skitter"]["build_conditions"][0][0]["value0"], 2)
        with self.assertRaisesRegex(SystemExit, "no scouts"):
            make(races=ALL, **{"bugs.eyes_land": "0"})

    def test_the_bugs_ground_fabber_is_a_bot(self):
        """An entry that counts tank fabbers would never stop building it"""
        self.assertIn("Tank Hands Master", named(self.factories))
        self.assertNotIn("Bg Tank Hands Master", named(self.factories))

    def test_every_faction_can_reach_other_planets(self):
        """Exiles build the base game's orbital units, so the base game's own entries serve them. The settings of Legion and the Exiles leave the orbital factory out."""
        fabbers, factories = map(named, make(races=ALL, **{**PLAIN, "legion.quiet": "0.15", "exiles.quiet": "0.15", "exiles.yard_max": "4", "exiles.yard_fab": "4"})[1:3])
        self.assertTrue({"Lg Orbital Hands", "Bg Orbital Hands", "Ex Orbital Hands", "Lg Beam"} <= set(factories))
        self.assertTrue({"Lg Orbit Gate", "Bg Orbit Gate", "Lg Orbit Yard"} <= set(fabbers))
        # this one counts the home army, so it needs the Exiles' marker
        self.assertEqual([name for name in fabbers if name.startswith("Ex Orbit")], ["Ex Orbit Yard"])
        yard = fabbers["Ex Orbit Yard"]
        self.assertEqual((yard["builders"], yard["to_build"]), (["HwOrbFabs"], "HwOrbitYard"))
        self.assertNotIn("Custom58", str(yard["build_conditions"]))
        # the Bugs' orbital factory stands on gas giants only
        self.assertEqual([name for name in (*fabbers, *factories) if name.startswith("Bg") and ("Yard" in name or "Beam" in name or "Pad Second" in name)], [])
        # so they have one orbital fabber, and its trip mustn't wait for a second
        self.assertNotIn("UnitCountOnPlanet", str(fabbers["Bg Orbit Trip"]["build_conditions"]))
        self.assertIn("UnitCountOnPlanet", str(fabbers["Lg Orbit Trip"]["build_conditions"]))
        self.assertIn(" - Amphibious", self.units["HwBgFabs2"]["unit_types"])   # the Bugs' orbital fabber on the ground is Advanced, and builds other things

    def test_a_unit_from_another_factory(self):
        moved = races.RACES["bugs"]["units"]["HwSkitter"]
        self.assertEqual(named(self.factories)["Bg Skitter"]["builders"], ["HwBg" + moved["works"]])

    def test_extra_units(self):
        for unit in races.RACES["bugs"]["more"]:
            used = unit["below"] > 0   # a share of 0 leaves the unit out
            self.assertEqual(self.units.get("HwBg" + unit["name"]), {"spec_id": unit["unit"]} if used else None)
            self.assertEqual("Bg " + unit["name"] in named(self.factories), used)

    def test_a_faction_can_have_its_own_setting(self):
        _, factions = build.settle({"races": ALL, "bugs.first": "air"})
        self.assertEqual(factions, {"legion": {}, "bugs": {"first": "air"}, "exiles": {}})

    def test_a_faction_without_a_quiet_home(self):
        """The platoons stay as they are, and another faction keeps its quiet home"""
        both = {"legion.quiet": "0", "bugs.quiet": "0.15"}
        with_it, without = (make(races="legion+bugs", **{**both, "legion.quiet": value}) for value in ("0.15", "0"))
        self.assertEqual(with_it[3:], without[3:])
        self.assertIn("Lg Mine Quiet", named(with_it[1]))
        self.assertNotIn("Lg Mine Quiet", named(without[1]))
        self.assertIn("Bg Mine Quiet", named(without[1]))

    def test_orbital_fighters_go_where_they_are_asked_for(self):
        """A transport that hangs over a planet keeps the base there on alert. As many fighters stay as leave"""
        platoons, templates = make(races=ALL, sky_go="4")[3:]
        entry = named(platoons)["Sky Crossing"]
        self.assertEqual(entry["task_type"], "TransferOrbitalToPlanet")
        self.assertEqual([test.get("value0") for test in entry["build_conditions"][0]], [None, 4, 8])
        self.assertEqual(templates["HarrowSkyBand"]["units"][0]["max_count"], 4)
        self.assertNotIn("Sky Crossing", named(make(races=ALL)[3]))

    def test_only_the_home_of_the_commander_rests(self):
        """The enemy's whole army comes to the planet in between, so land units and their factories have no cap there"""
        away = {"test_type": "UnitCountOnPlanet", "unit_type_string0": "Commander", "compare0": "<", "value0": 1}
        free = lambda entry: [group for group in entry["build_conditions"] if any(away.items() <= test.items() for test in group)]
        without, with_it = (make(races="legion", **{"legion.quiet": "0.15", "legion.rest_out": value}) for value in ("0", "1"))
        for part, name in ((2, "Lg Ant"), (2, "Lg Leveler"), (1, "Lg Tank Works")):
            with self.subTest(name):
                self.assertFalse(free(named(without[part])[name]))
                self.assertTrue(free(named(with_it[part])[name]))

    def where(self, entries, holds, fails, end=" Near"):
        """The groups that can be true where one of the two tests holds, by the entry's name"""
        found = {}
        for item in entries:
            groups = [[test for test in group if test != holds] for group in item["build_conditions"] if fails not in group]
            if groups:
                name = item["name"].removesuffix(end)
                self.assertNotIn(name, found)
                found[name] = {**item, "name": name, "build_conditions": groups}
        return found

    def test_settings_against_one_enemy(self):
        """They count where a unit of that enemy was seen, and only for the faction that has them"""
        plain = {"races": "legion+bugs"}
        both = make(**plain, **{"legion.v_bugs.inferno": "0.33", "mla.v_bugs.inferno": "0.37"})
        first = make(**plain)
        bugs = "Mobile & (Land | Air | Naval) & Custom2"
        met, unmet = seen(bugs), no("HaveSeenEnemyUnits", unit_type_string0=bugs)
        self.assertEqual(both[3:], first[3:])
        self.assertEqual(self.where(both[2], unmet, met), self.where(first[2], unmet, met))
        against, alone = named(self.where(both[2], met, unmet, " v_bugs").values()), named(make(**{"races": "legion+bugs", "inferno": "0.37", "legion.inferno": "0.33"})[2])
        self.assertEqual([against[name] for name in ("Inferno", "Lg Inferno")], [alone[name] for name in ("Inferno", "Lg Inferno")])
        self.assertEqual(sorted(name for name in named(both[2]) if name.endswith("v_bugs")), ["Inferno v_bugs", "Lg Inferno v_bugs"])
        two = named(make(**plain, **{"legion.v_bugs.inferno": "0.33", "legion.v_mla.inferno": "0.31"})[2])
        self.assertEqual([sum(test["test_type"] == "HaveSeenEnemyUnits" for test in two[name]["build_conditions"][0]) for name in ("Lg Inferno", "Lg Inferno v_bugs", "Lg Inferno v_mla")], [2, 1, 1])

    def test_shared_starts_have_settings_of_their_own(self):
        """A storage marks a start that is shared with the enemy. Without the tests for it, each side is the tree that its own settings alone give"""
        flag = {"races": "legion", "legion.flag": "3", "legion.flag_mex": "20", "legion.flag_mark": "900", "legion.silo": "8"}
        both = make(**flag, **{"legion.near.silo": "0", "legion.near.lasers": "40", "legion.near.com_stay": "2"})
        far, close = make(**flag), make(**{**flag, "legion.silo": "0", "legion.lasers": "40", "legion.com_stay": "2"})
        unmarked, marked = count_all(MARKS, "<", 1), count_all(MARKS, ">=", 1)
        self.assertEqual(both[3:], far[3:])
        for part in (1, 2):
            self.assertEqual(self.where(both[part], unmarked, marked), self.where(far[part], unmarked, marked))
            self.assertEqual(self.where(both[part], marked, unmarked), self.where(close[part], marked, unmarked))
        self.assertNotIn("Lg Mine Near", named(both[1]))
        self.assertNotIn("Lg Flag Mark Near", named(both[1]))
        self.assertIn(unmarked, named(both[1])["Lg Silo"]["build_conditions"][0])

    def test_the_table_has_settings_for_shared_starts_too(self):
        """They count only while something marks such a start, and an argument goes before them"""
        ends = lambda **given: {name for name in named(make(races="exiles", **given)[1]) if name.endswith(" Near")}
        self.assertEqual(races.RACES["exiles"]["near"]["works2"], "bot")
        self.assertTrue(ends())
        self.assertFalse(ends(**PLAIN))
        other = ends(**{"exiles.near.works2": "tank"})
        self.assertNotEqual(ends(), other)
        for name in "exiles.works2", "works2":   # without near it's for both kinds of start
            self.assertEqual(ends(**{name: "tank"}), other)

    def test_scouts_and_the_mark_can_wait(self):
        extractors = lambda entry: [test["value0"] for group in entry["build_conditions"] for test in group if test.get("unit_type_string0") == EXTRACTORS]
        given = {"races": "legion", "eyes_land": "2", "flag": "3", "flag_mex": "20", "flag_mark": "900"}
        soon, late = make(**given), make(**given, eyes_land_mex="24", mark_mex="12")
        self.assertEqual((extractors(named(soon[2])["Lg Skitter"]), extractors(named(late[2])["Lg Skitter"])), ([], [24]))
        self.assertFalse(extractors(named(soon[1])["Lg Flag Mark"]))
        self.assertEqual(set(extractors(named(late[1])["Lg Flag Mark"])), {12})


class Command(unittest.TestCase):
    def test_settings_take_the_default_type(self):
        params, _ = build.settle({"late": "3", "won": "0.5", "first": "tank"})
        self.assertEqual((params["late"], params["won"], params["first"]), (3, 0.5, "tank"))
        self.assertIsInstance(params["late"], int)

    def test_a_fraction_for_a_whole_number(self):
        with self.assertRaises(SystemExit):
            build.settle({"late": "0.5"})

    def test_unknown_setting(self):
        with self.assertRaises(SystemExit):
            build.settle({"no_such_setting": "1"})

    def test_faction_settings_that_would_change_nothing(self):
        for given in ({"bugs.first": "tank"}, {"races": "legion", "legoin.first": "tank"}, {"races": "legion+legion"},
                      {"races": "bees"}, {"races": "legion", "legion.neural": "2"}, {"races": "legion", "legion.near.silo": "8"},
                      {"races": "legion", "legion.v_legion.silo": "8"}, {"races": "legion", "mla.silo": "8"}, {"races": "legion", "mla.near.silo": "8"},
                      {"races": "legion", "legion.v_bugs.band_max": "3"}, {"races": "legion", "mla.v_bugs.band_max": "3"},
                      {"races": "legion", "legion.far.silo": "8"}, {"races": "legion", "legion.near.neural": "2"},
                      {"races": "legion", "legion.away_n": "9"}):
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

    def test_settings_on_the_command_line(self):
        def run(out, *settings):
            with mock.patch.object(sys, "argv", ["build.py", out, *settings]):
                runpy.run_path(build.__file__, run_name="__main__")
        with tempfile.TemporaryDirectory() as out:
            run(out, "races=legion", "dbg=^Harrow Ant$", "path=/pa/ai_mine")
            with open(os.path.join(out, "pa", "ai_mine", "factory_builds", "harrow_works.json"), encoding="utf8") as f:
                marked = [item["name"] for item in json.load(f)["build_list"] if item.get("debug")]
            self.assertEqual(marked, ["Harrow Ant"])
            with self.assertRaises(ValueError):
                run(out, "races")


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
