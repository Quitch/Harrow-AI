"""Legion, Bugs, and Exiles. build.py makes its entries once more for each faction, with that faction's parameters, and add() puts the faction's own keys
into them. A builder carries its faction's type marker, so an army only ever matches its own entries and one tree serves every faction.

races.json holds the factions. In "units", a path is the faction's unit in that role, and "=" keeps the base game's unit (some faction factories build
those). A key that is missing has no counterpart, so its entries are left out. {"unit", "works"} is a unit that another factory makes than in the base game.
"more" holds units with no counterpart: they are built while "types" are below that share of "others". Which unit takes which role follows from the units'
own costs, health, damage, and types."""
import json
import os

from conditions import ratio

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "races.json"), encoding="utf8") as table:
    RACES = json.load(table)


class Faction:
    """Copies the base game's entries for one faction, with the faction's own keys"""

    def __init__(self, race, own_units, units):
        self.race, self.table, self.base = race, RACES[race], own_units
        self.mark, self.tag, self.roles = self.table["mark"], self.table["tag"], self.table["units"]
        self.names = {}   # the base game's key: this faction's
        for key, unit in own_units.items():
            self.name_unit(key, unit, units)

    def name_unit(self, key, unit, units):
        role = self.roles.get(key)
        if role == "=":
            self.names[key] = key
        elif "unit_types" in unit:
            self.names[key] = self.own_key(key)
            # a landed orbital fabber builds little
            more = " - Amphibious" if self.race == "bugs" and key == "HwFabs2" else ""
            units[self.names[key]] = {"unit_types": unit["unit_types"].replace("Custom58", self.mark) + more}
        elif role:
            self.names[key] = self.own_key(key)
            units[self.names[key]] = {"spec_id": role["unit"] if isinstance(role, dict) else role}

    def own_key(self, key):
        return self.table["extractors"].get(key) or "Hw" + self.tag + key.replace("Hw", "", 1)

    def builders(self, item):
        """This faction's builders for an entry, or none when the entry has no counterpart or the base game's own covers it"""
        key = item.get("to_build")
        if key and key not in self.names:
            return []
        role = self.roles.get(key)
        who = [self.names[b] for b in ([role["works"]] if isinstance(role, dict) else item["builders"]) if b in self.names]
        borrowed = key and self.names[key] == key
        if key and not borrowed:   # a borrowed builder can't make the faction's own
            who = [b for b in who if self.names.get(b) != b]
        if self.race == "bugs" and key in self.table["extractors"]:
            who = [b for b in who if "OrbitalFab" not in b]
        covered = all(b in self.base for b in who) and (not key or borrowed)
        return [] if covered else who

    def entry(self, item):
        who = self.builders(item)
        if not who:
            return None
        own = json.loads(json.dumps(item).replace("Custom58", self.mark))
        own.update(name=own["name"].replace("Harrow", "Harrow " + self.tag, 1), builders=who)
        if "to_build" in own:
            own["to_build"] = self.names[own["to_build"]]
        for test in (test for group in own["build_conditions"] for test in group):
            if test["test_type"] == "CanFindPlaceToBuild":
                test["string0"] = self.names.get(test["string0"], test["string0"])
        return own

    def more(self, units):
        """The units that have no counterpart in the base game"""
        for unit in self.table["more"]:
            key = "Hw" + self.tag + unit["name"]
            units[key] = {"spec_id": unit["unit"]}
            yield {"name": "Harrow %s %s" % (self.tag, unit["name"]), "instance_count": -1, "priority": unit["priority"], "to_build": key,
                   "builders": [self.names[unit["works"]]], "build_conditions": [[ratio(unit["types"], unit["others"], "<", unit["below"])]]}


def add(race, parts, units, fabbers, factories):
    """Adds a faction to the lists. parts: what lists() gives for the faction's parameters"""
    own_units, own_fabbers, own_factories = parts[:3]
    faction = Faction(race, own_units, units)
    fabbers.extend(filter(None, map(faction.entry, own_fabbers)))
    factories.extend(filter(None, map(faction.entry, own_factories)))
    factories.extend(faction.more(units))
