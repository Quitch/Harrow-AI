"""Unit specs, with their base specs merged in. python stats.py writes local/units.json and prints the same table."""
import json
import os
import sys

from paths import LOCAL, MEDIA

FACTIONS = [name for name in ("legion", "bugs", "exiles") if os.path.isdir(os.path.join(LOCAL, "src", name))]
UNIT_LIST = "/pa/units/unit_list.json"
TABLE = os.path.join(LOCAL, "units.json")
MARKS = {"Custom58", "Custom1", "Custom2", "Custom6"}
COLUMNS = ("name", "path", "metal", "health", "damage", "range", "speed", "build_metal", "build_energy", "makes_metal", "makes_energy", "uses_energy",
           "layers", "types", "builds")
cache = {}


def read_json(path):
    """The file's content, or None when there is no such file"""
    try:
        with open(path, encoding="utf-8-sig") as f:
            return json.load(f)
    except FileNotFoundError:
        return None


def load(path):
    """A spec from the game, or from the first faction mod that has it: a faction's changes to the game's own units are left out."""
    if path not in cache:
        place = path.lstrip("/")
        cache[path] = next(filter(None, map(read_json, [
            os.path.join(MEDIA, place.replace("pa/", "pa_ex1/", 1)), os.path.join(MEDIA, place),
            *(os.path.join(LOCAL, "src", faction, place) for faction in FACTIONS)])), {})
    return cache[path]


def unit_list(faction=None):
    """The game's unit list, or the units that a faction mod adds to it"""
    own = load(UNIT_LIST)["units"]
    if not faction:
        return own
    return [unit for unit in read_json(os.path.join(LOCAL, "src", faction, UNIT_LIST.lstrip("/")))["units"] if unit not in own]


def merge(base, over):
    out = dict(base)
    for key, content in over.items():
        out[key] = merge(out[key], content) if isinstance(content, dict) and isinstance(out.get(key), dict) else content
    return out


def res(path):
    """A spec with its chain of base specs resolved"""
    spec = load(path)
    base = spec.get("base_spec")
    return merge(res(base), spec) if base else spec


def ammo_of(tool):
    ammo = tool.get("ammo_id")
    if isinstance(ammo, list):
        ammo = ammo[0] if ammo else None
    if isinstance(ammo, dict):
        ammo = ammo.get("id")
    return res(ammo) if ammo else {}


def weapon(tool):
    """Damage a second, range, and the layers that a weapon hits"""
    ammo = ammo_of(tool)
    shot = (ammo.get("damage") or 0) + (ammo.get("splash_damage") or 0)
    return (tool.get("rate_of_fire") or 0) * shot, tool.get("max_range") or 0, tool.get("target_layers") or ammo.get("target_layers") or []


def tools_of(unit):
    """What a unit's tools add up to: damage a second, longest range, layers, and the metal and energy that it builds with"""
    damage, reach, metal, energy, layers = 0, 0, 0, 0, set()
    for path in (tool["spec_id"] for tool in unit.get("tools") or [] if tool.get("spec_id")):
        tool = res(path)
        if "build_arm" in path or tool.get("tool_type") == "TOOL_BuildArm":
            demand = tool.get("construction_demand") or {}
            metal, energy = max(metal, demand.get("metal") or 0), max(energy, demand.get("energy") or 0)
        elif tool.get("tool_type") == "TOOL_Weapon" or "ammo_id" in tool:
            dps, far, hits = weapon(tool)
            damage, reach = damage + dps, max(reach, far)
            layers |= {layer.replace("WL_", "") for layer in hits}
    return damage, reach, metal, energy, sorted(layers)


def row(path):
    """One unit's line of the table, in the order of COLUMNS"""
    unit = res(path)
    damage, reach, metal, energy, layers = tools_of(unit)
    makes, uses = unit.get("production") or {}, unit.get("consumption") or {}
    return (os.path.splitext(path.split("/")[-1])[0], path, unit.get("build_metal_cost") or 0, unit.get("max_health") or 0, round(damage), round(reach),
            round((unit.get("navigation") or {}).get("move_speed") or 0), metal, energy, makes.get("metal") or 0, makes.get("energy") or 0,
            uses.get("energy") or 0, layers, [t.replace("UNITTYPE_", "") for t in unit.get("unit_types", [])], unit.get("buildable_types", ""))


def rows():
    """Every unit, with one Commander for all of them"""
    every = map(row, unit_list() + [unit for faction in FACTIONS for unit in unit_list(faction)])
    return [r for r in every if "Commander" not in r[13] or "imperial_delta" in r[1]]


def table():
    """{path: row}, from the file that main() wrote"""
    found = read_json(TABLE)
    if not found:
        sys.exit("no unit table in " + TABLE + ": run setup.py, which makes it with stats.py")
    return {r[1]: r for r in found}


def worth(units, known):
    """The metal in {path: number}, without the Commander. known is table()."""
    return sum(known[path][2] * number for path, number in units.items() if path in known and "Commander" not in known[path][13])


def income(units, known):
    """The metal a second that the extractors in {path: number} make"""
    return sum(known[path][9] * number for path, number in units.items() if path in known)


def main():
    found = rows()
    with open(TABLE + ".new", "w", encoding="utf8") as f:   # games read the table, so it is never half written
        json.dump(found, f)
    os.replace(TABLE + ".new", TABLE)
    for r in found:
        unit = dict(zip(COLUMNS, r))
        flag = "" if MARKS & set(unit["types"]) or "Commander" in unit["types"] else "!"   # nobody can build it
        print(flag + unit["name"], *("%s=%s" % (name, unit[name]) for name in COLUMNS[2:12] if unit[name]), "/".join(unit["layers"]), ",".join(unit["types"]))


if __name__ == "__main__":
    main()
