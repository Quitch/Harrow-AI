"""A made-up game install and setup.py output: a few invented units, one map, a faction mod, and a short engine vocabulary"""
import json
import os

UNITS = "/pa/units/"
COMMANDER = "/pa/units/commanders/imperial_delta/imperial_delta.json"


def unit(types, **more):
    return {"unit_types": ["UNITTYPE_" + t for t in types.split()], **more}


GAME = {
    UNITS + "unit_list.json": {"units": [COMMANDER, UNITS + "commanders/other/other.json"] + [UNITS + "land/%s/%s.json" % (n, n) for n in (
        "works", "fabber", "tank", "mine", "silo")]},
    UNITS + "base.json": {"max_health": 10, "navigation": {"move_speed": 5, "turn_speed": 90}, "unit_types": ["UNITTYPE_Mobile"]},
    COMMANDER: unit("Commander Mobile Land", max_health=100, build_metal_cost=900, buildable_types="Structure & Basic - Defense"),
    UNITS + "commanders/other/other.json": unit("Commander Mobile Land", buildable_types="Structure & Basic - Defense"),
    UNITS + "land/works/works.json": unit("Factory Structure Basic Land Custom58", build_metal_cost=600, buildable_types="Mobile & Land - Commander"),
    UNITS + "land/fabber/fabber.json": unit(
        "Fabber Mobile Land Custom58", build_metal_cost=100, buildable_types="Structure", production={"energy": 1}, consumption={"energy": 2},
        tools=[{"spec_id": UNITS + "land/fabber/fabber_build_arm.json"}]),
    UNITS + "land/fabber/fabber_build_arm.json": {"construction_demand": {"metal": 10, "energy": 500}},
    UNITS + "land/tank/tank.json": {
        "base_spec": UNITS + "base.json", "navigation": {"move_speed": 12}, "build_metal_cost": 150, "tools": [
            {"spec_id": UNITS + "land/tank/gun.json"}, {"spec_id": UNITS + "land/tank/rocket.json"}, {"spec_id": UNITS + "land/tank/empty.json"}, {}],
        "unit_types": ["UNITTYPE_Mobile", "UNITTYPE_Land", "UNITTYPE_Tank", "UNITTYPE_Custom58"]},
    UNITS + "land/tank/gun.json": {"tool_type": "TOOL_Weapon", "rate_of_fire": 2, "max_range": 100, "ammo_id": UNITS + "land/tank/shell.json",
                                   "target_layers": ["WL_LandHorizontal"]},
    UNITS + "land/tank/shell.json": {"damage": 20, "splash_damage": 5},
    UNITS + "land/tank/rocket.json": {"rate_of_fire": 1, "max_range": 150, "ammo_id": [{"id": UNITS + "land/tank/shell.json"}]},
    UNITS + "land/tank/empty.json": {"rate_of_fire": 1, "ammo_id": []},
    UNITS + "land/mine/mine.json": unit("Structure Basic MetalProduction Custom58", build_metal_cost=170, production={"metal": 7}),
    UNITS + "land/silo/silo.json": unit("Structure Defense Factory Custom58", build_metal_cost=900, buildable_projectiles=[UNITS + "land/silo/silo_ammo.json"]),
}
FACTION = {
    UNITS + "unit_list.json": {"units": GAME[UNITS + "unit_list.json"]["units"] + [UNITS + "land/l_tank/l_tank.json", UNITS + "land/silo/silo_ammo.json"]},
    UNITS + "land/l_tank/l_tank.json": unit("Mobile Land Tank Custom1", build_metal_cost=200),
    UNITS + "land/tank/tank.json": unit("Mobile Land Tank Custom58", build_metal_cost=1),
    UNITS + "land/silo/silo_ammo.json": unit("Mobile Orbital", build_metal_cost=300),
}
SYSTEMS = [{"name": "Field", "planets": [{"name": "Field"}]}, {"name": "Camp", "planets": [{"name": "Camp", "units": [{"spec": "tank"}]}]}]
OPPONENTS = {"Easy": {"name": "Easy", "ai_path": "/pa/ai"}, "qHard": {"name": "qHard", "ai_path": "/pa/ai_queller/q_hard"}}


def section(heading, names):
    return "\n## %s\n\n| Name | Source |\n| --- | --- |\n%s\n" % (heading, "\n".join("| `%s` | binary |" % name for name in names.split()))


VOCABULARY = "# Engine vocabulary\n" + """
## Build condition types

| Condition | Source | Used by | Reads | Worked out |
| --- | --- | --- | --- | --- |
| `UnitCountOnPlanet` | binary | 1 | `unit_type_string0`, `compare0`, `value0`, `boolean` (own meaning) | reused 2 s |
| `UnitPoolCount` | binary | 1 | `unit_type_string0`, `compare0`, `value0` | every tick |
| `CanDeployLandFromBase` | binary | 1 | `boolean` | every tick |
| `CanFindPlaceToBuild` | binary | 1 | `string0` | every tick; uses the builder |
| `CanAttackWithPoolUnits` | binary | 1 | `string0` | every tick |
| `PlanetThreat` | binary | 1 | `string0`, `compare0`, `value0` | every tick |
""" + "".join(section(*part) for part in (
    ("Build condition keys", "test_type unit_type_string0 unit_type_string1 string0 string1 string2 compare0 value0 boolean"),
    ("Build spec keys", "name to_build builders priority instance_count build_conditions placement_rules task_type base_sort target_layers debug"),
    ("Task types", "Build AreaBuild BuilderAssist LandAttack"), ("Base sort modes", "FromMainBase FromBuilder"),
    ("Placement types", "FromBaseCenter FromMainBaseCenter"), ("Placement rule keys", "placement_type buffer unit_count_rules threat"),
    ("Influence types", "AntiSurface Land"), ("World layers", "WL_AnySurface WL_Air"), ("Squad types", "General Escort"),
    ("Platoon template squad keys", "unit_types min_count max_count squad")))


def write_files(root, files):
    for path, content in files.items():
        place = os.path.join(root, *path.strip("/").split("/"))
        os.makedirs(os.path.dirname(place), exist_ok=True)
        with open(place, "w", encoding="utf8") as f:
            f.write(content if isinstance(content, str) else json.dumps(content))


def write(root):
    write_files(os.path.join(root, "game", "media"), {**GAME, "ui/main/shared/default_systems.json": SYSTEMS})
    write_files(os.path.join(root, "local"), {"engine-vocabulary.md": VOCABULARY, "opponents.json": OPPONENTS})
    for mod, files in (("legion", FACTION), ("queller", {"pa/ai_queller/q_hard/ai_config.json": {}}), ("aibf", {"pa/ai/ai_config.json": {}})):
        write_files(os.path.join(root, "local", "src", mod), files)
