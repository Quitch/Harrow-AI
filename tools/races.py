"""Legion, Bugs, and Exiles. build.py makes its entries once more for each faction, with that faction's parameters, and add() puts the faction's own keys
into them. A builder carries its faction's type marker, so an army only ever matches its own entries and one tree serves every faction.

races.json holds the factions. In "units", a path is the faction's unit in that role, and "=" keeps the base game's unit (some faction factories build
those). A key that is missing has no counterpart, so its entries are left out. {"unit", "works"} is a unit that another factory makes than in the base game.
"without" takes units out of a set of builders. "hover" says that some of the faction's fabbers hover.
"more" holds units with no counterpart: they are built while "types" are below that share of "others", and 0 leaves one out. "like" names an entry of the base game
whose conditions such a unit takes too. Which unit takes which role follows from the units' own costs, health, damage, and types."""
import json
import os
import sys

from conditions import count_all, ratio

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "races.json"), encoding="utf8") as table:
    RACES = json.load(table)


HOVERING = ("HwHoverFabs", "HwHoverFabs2")   # no fabber of the base game hovers
HIDERS = "Mobile & " + RACES["exiles"]["mark"]   # their Gremlin is on the mine layer, and so are the mines that the Hail lays


def without_hover(units, entries):
    """The base game's own units and entries, without those for fabbers that hover"""
    return {key: unit for key, unit in units.items() if key not in HOVERING}, [e for e in entries if not set(e["builders"]) <= set(HOVERING)]


class Faction:
    """Copies the base game's entries for one faction, with the faction's own keys"""

    OWN = "Custom58"   # the base game's marker

    def __init__(self, race, own_units, units):
        self.race, self.table, self.base = race, RACES[race], own_units
        self.mark, self.tag, self.roles = self.table["mark"], self.table["tag"], self.table["units"]
        self.names = {}   # the base game's key: this faction's
        for key, unit in own_units.items():
            self.name_unit(key, unit, units)

    def name_unit(self, key, unit, units):
        role = self.roles.get(key)
        if key in HOVERING and not self.table.get("hover"):
            return
        if role == "=":
            self.names[key] = key
        elif "unit_types" in unit:
            self.names[key] = self.own_key(key)
            units[self.names[key]] = {"unit_types": unit["unit_types"].replace(self.OWN, self.mark) + self.table.get("without", {}).get(key, "")}
        elif role:
            self.names[key] = self.own_key(key)
            units[self.names[key]] = {"spec_id": role["unit"] if isinstance(role, dict) else role}

    def own_key(self, key):
        return self.table["extractors"].get(key) or "Hw" + self.tag + key.replace("Hw", "", 1)

    def builders(self, item):
        """This faction's builders for an entry, or none when it has no counterpart, and whether the base game's own entry covers it"""
        key = item.get("to_build")
        if self.borrows(item):
            return item["builders"], self.OWN not in json.dumps(item["build_conditions"])
        if key and key not in self.names:
            return [], False
        role = self.roles.get(key)
        who = [self.names[b] for b in ([role["works"]] if isinstance(role, dict) else item["builders"]) if b in self.names]
        borrowed = key and self.names[key] == key
        if key and not borrowed:   # a borrowed builder can't make the faction's own
            who = [b for b in who if self.names.get(b) != b]
        counts_own_units = self.OWN in json.dumps(item["build_conditions"])
        covered = bool(who) and all(b in self.base for b in who) and (not key or borrowed) and not counts_own_units
        return who, covered

    def borrows(self, item):
        """Whether all of an entry's builders are the base game's units for this faction too. They make the base game's units, as in its own entry."""
        return all(self.names.get(b) == b for b in item["builders"])

    def covered(self, entries):
        return {item["name"]: item for item in entries if self.builders(item)[1]}

    def entry(self, item):
        who, covered = self.builders(item)
        if not who or covered:
            return None
        own = json.loads(json.dumps(item).replace(self.OWN, self.mark))
        own.update(name=self.tagged(own["name"]), builders=who)
        names = {} if self.borrows(item) else self.names
        if "to_build" in own:
            own["to_build"] = names.get(own["to_build"], own["to_build"])
        for test in (test for group in own["build_conditions"] for test in group):
            if test["test_type"] == "CanFindPlaceToBuild":
                test["string0"] = names.get(test["string0"], test["string0"])
        return own

    def part(self, own, base):
        """A builder that the faction borrows matches the base game's entries too. Where the faction's settings differ there, the Commander tells whose
        entry it is: the base game's leaves this faction out, and the faction's own comes back to be added."""
        mine, theirs = self.covered(own), self.covered(base)
        ours = "Commander & " + self.mark
        for name, item in theirs.items():
            if mine.get(name) != item:
                item["build_conditions"] = [group + [count_all(ours, "<", 1)] for group in item["build_conditions"]]
        return [{**item, "name": self.tagged(name), "build_conditions": [group + [count_all(ours, ">=", 1)] for group in item["build_conditions"]]}
                for name, item in mine.items() if item != theirs.get(name)]

    def tagged(self, name):
        return name.replace("Harrow", "Harrow " + self.tag, 1)

    def more(self, units, factories, shares, support, full):
        """The units that have no counterpart in the base game. shares: {name: "below"} where it isn't the table's. support: tests for the ones marked so. full: condition groups for the other land units"""
        full = json.loads(json.dumps(full).replace(self.OWN, self.mark))
        unknown = set(shares) - {unit["name"] for unit in self.table["more"]}
        if unknown:
            sys.exit("no unit %s in the more list of %s" % (", ".join(sorted(unknown)), self.race))
        for unit in self.table["more"]:
            below = shares.get(unit["name"], unit["below"])
            if not below:
                continue
            key = "Hw" + self.tag + unit["name"]
            units[key] = {"spec_id": unit["unit"]}
            limits = full if "/units/land/" in unit["unit"] else [[]]
            if unit.get("support"):
                limits = [support]
            tests = [[ratio(unit["types"], unit["others"], "<", below)] + limit for limit in limits]
            like = [item for item in factories if item["name"] == "Harrow " + unit["like"]] if "like" in unit else []
            if "like" in unit and not like:
                sys.exit("%s of %s takes its conditions from %s, and there is no such entry" % (unit["name"], self.race, unit["like"]))
            yield {"name": "Harrow %s %s" % (self.tag, unit["name"]), "instance_count": -1, "priority": unit["priority"], "to_build": key,
                   "builders": [self.names[unit["works"]]], "build_conditions": [test + group for test in tests for item in like for group in self.entry(item)["build_conditions"]] or tests}


def add(race, parts, units, fabbers, factories, shares, support, full):
    """Adds a faction to the lists. parts: what lists() gives for the faction's parameters. shares, support, and full: for its units with no counterpart"""
    own_units, own_fabbers, own_factories = parts[:3]
    faction = Faction(race, own_units, units)
    for own, base in (own_fabbers, fabbers), (own_factories, factories):
        base.extend(faction.part(own, base) + [item for item in map(faction.entry, own) if item])
    factories.extend(faction.more(units, own_factories, shares, support, full))
