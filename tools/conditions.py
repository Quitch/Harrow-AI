"""Short names for the unit types, tests, and placement rules in Harrow's entries. Each function returns a piece of build JSON."""

EXTRACTORS = "Structure & MetalProduction"
DEEP_EXTRACTORS = "Structure & MetalProduction & Advanced"
POWER = "Structure & EnergyProduction"
WORKS = "Factory & Construction & Basic & Structure - Orbital"
HEAVY_WORKS = "Factory & Construction & Advanced & Structure - Orbital - PlanetEngine"   # an engine is a factory by its types
LAND_WORKS = "Factory & Basic & (Bot | Tank) & Structure"
BOT_WORKS = "Factory & Basic & Bot & Structure"
TANK_WORKS = "Factory & Basic & Tank & Structure"
AIR_WORKS = "Factory & Basic & Air & Structure"
SEA_WORKS = "Factory & Basic & Naval & Structure"
TANK_WORKS_2 = "Factory & Advanced & Tank & Structure"
BOT_WORKS_2 = "Factory & Advanced & Bot & Structure"
AIR_WORKS_2 = "Factory & Advanced & Air & Structure"
SEA_WORKS_2 = "Factory & Advanced & Naval & Structure"
CANNONS = "Structure & Factory & Artillery & Advanced"
GATES = "Structure & Teleporter"
SILOS = "Structure & Nuke"
SHIELDS = "Structure & NukeDefense"
UMBRELLAS = "Structure & OrbitalDefense"
FLAK = "Structure & AirDefense"
RADARS = "Structure & Radar"
PADS = "Orbital & Factory & Basic & Structure"
FLAGS = "Structure & Wall"
MARKS = "Structure & Economy - MetalProduction - EnergyProduction"   # storages, which Harrow has no other use for
ENGINES = "Structure & PlanetEngine"
CATALYSTS = "Structure & ControlModule"
YARDS = "Orbital & Factory & Advanced & Structure"
JIGS = "Orbital & Structure & MetalProduction"

FABBERS = "Fabber & Basic & Mobile - Orbital"
FABBERS_2 = "Fabber & Advanced & Mobile - Orbital"
BOARDERS_2 = "Fabber & Advanced & Mobile - Orbital - Naval"
AIR_FABBERS = "Fabber & Basic & Mobile & Air"
AIR_FABBERS_2 = "Fabber & Advanced & Mobile & Air"
SEA_FABBERS = "Fabber & Naval & Mobile"
ORBITAL_FABBERS = "Fabber & Orbital & Mobile"
FERRIES = "Orbital & Transport & Mobile"

HOME_ARMY = "(Tank | Bot) & Land & Offense & Mobile & Custom58 - AirDefense - Scout"
RAIDERS_AIR = "Air & Mobile & Offense - Scout"
BOMBERS = "Bomber & Air & Mobile"
ORBITAL_FLEET = "Orbital & Mobile & Offense"
ORBITAL_FIGHTERS = "Orbital & Fighter & Mobile"
BEAMS = "Orbital & LaserPlatform & Mobile"
SKY_TITANS = "Orbital & Titan & Mobile"
SHIPS = "Naval & Mobile"
WARSHIPS = "Naval & Mobile & Offense"


def check(name, **keys):
    return {"test_type": name, **keys}


def yes(name, **keys):
    return check(name, boolean=True, **keys)


def no(name, **keys):
    return check(name, boolean=False, **keys)


def value(name, op, number):
    return check(name, compare0=op, value0=number)


def count(types, op, number, unfinished=True):
    """Units on this planet. The boolean says whether unfinished ones count."""
    return check("UnitCountOnPlanet", unit_type_string0=types, compare0=op, value0=number, boolean=unfinished)


def count_all(types, op, number, unfinished=False):
    """Units on every planet"""
    return check("UnitCount", unit_type_string0=types, compare0=op, value0=number, boolean=unfinished)


def in_transit(types, op, number):
    """Units in groups under way to another planet"""
    return check("UnitCountInCelestialTransit", unit_type_string0=types, compare0=op, value0=number)


def pool(types, op, number):
    """Units that no platoon has"""
    return check("UnitPoolCount", unit_type_string0=types, compare0=op, value0=number, boolean=False)


def ratio(types, others, op, number):
    return check("UnitRatioOnPlanet", unit_type_string0=types, unit_type_string1=others, compare0=op, value0=number)


def in_base(types, op, number):
    """Units of ours within the base's outer radius, which is 140 to 280"""
    return check("UnitCountInBase", unit_type_string0=types, compare0=op, value0=number)


def raiders_near(op, number, reach):
    """Enemy land and air fighters that we can see within reach of the base's centre"""
    return check("UnitCountAroundBase", string0="Enemy", unit_type_string0="Mobile & Offense", compare0=op, value0=reach, value1=number)


def seen(types):
    return yes("HaveSeenEnemyUnits", unit_type_string0=types)


def place(key):
    return check("CanFindPlaceToBuild", string0=key)


def enemy_ratio(op, number, enemy="AntiSurface", own="AntiSurface"):
    """The strongest enemy army's threat on this planet, over ours"""
    return check("PlanetHighestEnemyArmyThreatRatio", string0=enemy, string1=own, compare0=op, value0=number)


def enemy_commander(op=">"):
    """Whether an enemy Commander is remembered on this planet. With "<=", none is."""
    return check("PlanetThreat", string0="Commander", compare0=op, value0=0)


def sailing(share, ratio_from):
    """Condition groups, any of which allows another ship: there are few, they are a small share of the land army, the enemy has a navy, or there is no
    room for land works. On a lake that reaches no enemy, ships leave for a target near its shore, never get in range, and pile up."""
    if not share:
        return [[]]
    return [[count(WARSHIPS, "<", 6)], [count(LAND_WORKS, "<", 2)], [ratio(WARSHIPS, HOME_ARMY, "<", share)], [enemy_ratio(">", ratio_from, "Naval", "Naval")]]


def unmet(test):
    """A group that logs its first test and never passes. A test identical to a real one shares its result and logs nothing, so give it a value that no real one has."""
    return [dict(test, debug=True), value("PlanetCount", ">=", 50000)]


def always():
    return count("Commander", ">=", 0)


def metal_banked(share):
    return value("MetalStorageFrac", ">", share)


def energy_banked(share):
    return value("EnergyStorageFrac", ">", share)


def flooded(p):
    """More metal comes in than everything that builds uses, whatever the economy rate is"""
    return [metal_banked(p["flood"]), energy_banked(0.3)] + ([value("PotentialMetalEfficiency", ">", p["flood_eff"])] if p["flood_eff"] else [])


def energy_below(share):
    return value("EnergyStorageFrac", "<", share)


LAND, NO_LAND = yes("CanDeployLandFromBase"), no("CanDeployLandFromBase")
SEA, NO_SEA = yes("CanDeployNavalFromBase"), no("CanDeployNavalFromBase")
RICH = yes("HaveEcoForAdvanced")
METAL_SPOT, NO_METAL_SPOT = yes("CanFindMetalSpotToBuildBasic"), no("CanFindMetalSpotToBuildBasic")
ADVANCED_SPOT = yes("CanFindMetalSpotToBuildAdvanced")
UNREACHED_SPOT = yes("BaseHasEmptyMetalSpotForBasic")
FULL_PLANET, ROOM_LEFT = yes("UnableToExpand"), no("UnableToExpand")
HERE = count("Commander", ">=", 1)
AWAY = count("Commander", "<", 1)
HELD = count("Commander | (Structure & Teleporter)", ">=", 1)   # the Commander's planet, or one with a teleporter
ENEMY_HERE, NO_ENEMY_HERE = yes("EnemySurfacePresenceOnPlanet"), no("EnemySurfacePresenceOnPlanet")
FREE_PLANET, NO_FREE_PLANET = yes("PlanetWithoutPresence"), no("PlanetWithoutPresence")
SAFE_PLANET = yes("SafePlanetWithoutPresence")   # not one where an army was seen and that we have not looked at for minutes
NO_ORBITAL_FABBER_THERE = yes("PlanetOrGasGiantWithoutPresence")   # for this one an orbital fabber holds a planet
FREE_BODY = yes("SafePlanetOrGasGiantWithoutPresence")   # an orbital fabber holds a planet for this one
GAS_GIANT, SOLID = yes("PlanetIsGasGiant"), no("PlanetIsGasGiant")
MANY_PLANETS = value("PlanetCount", ">=", 2)
ONE_PLANET = value("PlanetCount", "<", 2)
HOME_BASE = in_base(FLAGS, ">=", 1)   # the walls stand where the Commander was when the AI had seen the whole planet


def elsewhere(p, shared=False):
    """The enemy lives on another planet. The AI forgets a Commander that it doesn't see for some minutes, so with `flag` a wall stands for the memory: it's built when
    the whole planet has been seen and nothing of the enemy was on it, which was never so where both start on one planet. shared: for the platoons"""
    return count_all(FLAGS, ">=", 1) if p["flag"] or shared and p.get("flag_of") else enemy_commander("<=")


def here(p, shared=False):
    """The opposite of elsewhere"""
    return count_all(FLAGS, "<", 1) if p["flag"] or shared and p.get("flag_of") else enemy_commander()


def calm_start(p):
    """Any one is enough: no enemy has been seen on this planet, or it's known to live on another"""
    return [NO_ENEMY_HERE, elsewhere(p)]


def quiet(p):
    """Several planets, no enemy Commander known on this one, and next to no enemy army: the enemy lives elsewhere"""
    return [MANY_PLANETS, elsewhere(p), enemy_ratio("<", p["quiet"]), count(HOME_ARMY, ">=", p["quiet_army"], False), count(EXTRACTORS, ">=", p["quiet_mex"])]


def awake(p):
    """The opposite of quiet, as tests of which any one is enough"""
    return [ONE_PLANET, here(p), enemy_ratio(">=", p["quiet"])]


def ruled(p):
    """Several planets, and the enemy's army on this one is no match for ours"""
    return [MANY_PLANETS, enemy_ratio("<", p["won"]), count(HOME_ARMY, ">=", p["won_army"], False)]


def launch_site():
    """A planet that engines can move, with neither Commander on it, and still without the thrust"""
    here = [yes("PlanetCanBeUsedAsKineticWeapon"), no("HaveThrustToMovePlanet"), enemy_commander("<="), AWAY]
    return [here + [count_all(ENGINES, "<", 1, True)], here + [count(ENGINES, ">=", 1)]]   # one planet at a time


def engine_crews(p):
    """From so many extractors in all on, so many advanced fabbers where the engines go"""
    return ([(p["halley_works"], (p["halley_crew"] + 1) // 2)] if p["halley_works"] else []) + [(p["halley"], p["halley_crew"])]


def weapon_site(p):
    """A metal planet for Catalysts, with no engine under way anywhere"""
    deep = [count_all(DEEP_EXTRACTORS, ">=", p["cata_deep"])] if p["cata_deep"] else []
    return [yes("PlanetHasUseablePlanetWeapon"), enemy_commander("<="), elsewhere(p), count_all(ENGINES, "<", 1, True), count_all(EXTRACTORS, ">=", p["cata"]), *deep]


def weapon_wings(p):
    """The same planet, as soon as the air crew for the Catalysts may come"""
    return weapon_site({**p, "cata": p["cata_works"] or p["cata"], "cata_deep": 0})


def ferry_crew(p):
    """The fabbers that may board a transport. ferry_types: what the unit is that a faction's tank factory makes as its fabber"""
    kinds = [p["ferry_types"]] if p["ferry_tank"] else ["Bot", "Tank"]
    if p["ferry_air"]:
        kinds = ["Air"] if p["ferry_air"] == 1 else [*kinds, "Air"]
    return "Fabber & Basic & Mobile & %s - Orbital" % (kinds[0] if len(kinds) == 1 else "(%s)" % " | ".join(kinds))


def sailing_time(p, trips):
    """The groups of tests under which transports leave, and with ferry_until only for so long, or where the enemy lives on this planet"""
    ends = [[count_all(EXTRACTORS, "<", p["ferry_until"])], [here(p)]] if p["ferry_until"] else [[]]
    return [trip + end for trip in trips for end in ends]


def spare(p):
    """Metal that the caps of a quiet home leave unused. With few extractors a full store only means that the fabbers are busy, and the metal is theirs."""
    return [metal_banked(p["rest_bank"])] + ([count_all(EXTRACTORS, ">=", p["rich_mex"])] if p["rich_mex"] else [])


def rules(placement="FromMainBaseCenter", buffer=1, near=None, apart=None, threat=True):
    """Placement rules. near: (types, range) that must be there, or (types, range, how many). apart: (types, range) that must not."""
    out = {"placement_type": placement, "buffer": buffer}
    wanted = []
    if near:
        wanted.append({"unit_type_string": near[0], "alliance": "Ally", "compare_type": ">=", "range": near[1], "count": (*near, 1)[2]})
    if apart:
        wanted.append({"unit_type_string": apart[0], "alliance": "Ally", "compare_type": "<", "range": apart[1], "count": 1})
    if wanted:
        out["unit_count_rules"] = wanted
    if threat:
        out["threat"] = {"influence_type": "AntiSurface", "compare_type": "<", "radius": 20, "value": 40}
    return out


def entry(name, key, priority, builders, groups, n=1, shared=None, helpers=(0, 0), sort="FromMainBase", placement=None, task=None):
    """A fabber or factory build. helpers: the fewest and most fabbers that assist (0 leaves the engine's own number)."""
    out = {"name": "Harrow " + name, "instance_count": n, "priority": priority, "build_conditions": groups}
    optional = {"to_build": key, "builders": builders, "shared_instance_count": shared, "min_num_assisters": helpers[0],
                "max_num_assisters": helpers[1], "base_sort": sort if builders and placement else None,
                "placement_rules": placement, "task_type": task}
    out.update({k: v for k, v in optional.items() if v})
    return out
