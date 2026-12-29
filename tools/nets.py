"""Harrow's own three networks, which decide when a group attacks, when it turns back, and what it goes for.

They aren't trained. Each is one comparison, written in the form that the engine reads: how strong the group is against the enemies at the place. The engine gives
each input as own / max(own, enemy), so a group that is at least as strong as the enemy has a 1, and one half as strong a 0.5. It counts allied units nearby as own
when a group is on its way. Enemy towers can't be seen apart from other buildings, only in the count of all units, so a small group stays away from a built-up place."""

INPUTS, HIDDEN = 77, 385   # the engine takes no other sizes
HEALTH, DAMAGE, UNITS = 25, 35, 42   # of mobile units, the same, and the count of units and buildings together
STEEP = 12.0   # how sharply the answer changes round the limit
APART = 0.02   # between one target and the next in the order

ON_GROUND = "(Mobile & (Land | Naval)) | (Structure - Orbital) | (Structure & Land)"
MOVES = "Mobile & (Land | Naval)"
TOWERS = "Structure & Defense"
WEAKEST, CLOSEST, AT_FABBERS = "Attack Weakest", "Attack Closest", "Attack Fabber"
# what each output of the engine goes for. The land task takes them by place, three of a kind: plain, one that keeps its range, and one that dodges
LAND = (
    (WEAKEST, ON_GROUND), ("Attack Highest  DPS", ON_GROUND), (CLOSEST, ON_GROUND), ("Attack Highest  Value", ON_GROUND),
    ("Attack Mobile Artillery", "Mobile & Land & Artillery"), ("Attack FastUnits", "Mobile & Bot"), ("Attack Mobile Units", MOVES),
    ("Attack Combat Fab", "Mobile & Land & Construction - Fabber - Commander"), (AT_FABBERS, "Fabber & (Land | Naval)"),
    ("Attack Resource", "Structure & (MetalProduction | EnergyProduction) - Orbital"), ("Attack Factory", "Structure & Factory"), ("Attack Teleporter", "Structure & Teleporter"),
    ("Attack Anti Surface Defense", TOWERS + " & (SurfaceDefense | Artillery)"), ("Attack Other Defense", TOWERS + " - SurfaceDefense - Artillery - Orbital"), ("Attack Commander", "Commander"))
BOMBER = (
    (WEAKEST, ON_GROUND), ("Attack Highest DPS", ON_GROUND), (CLOSEST, ON_GROUND), ("Attack Highest Value", ON_GROUND),
    ("Attack Mobile Anti Air", "Mobile & AirDefense - Air"), (AT_FABBERS, "Fabber & (Land | Naval)"), ("Attack CombatFab", "Mobile & Land & Construction - Fabber - Commander"),
    ("Attack Resource", "Structure & (MetalProduction | EnergyProduction) - Orbital"), ("Attack Factory", "Structure & Factory"), ("Attack Teleporter", "Structure & Teleporter"),
    ("Attack Anti Air Defense", TOWERS + " & AirDefense"), ("Attack Other Defense", TOWERS + " - AirDefense - Orbital"), ("Attack Commander", "Commander"))
FLYING = "Mobile & Air"
FIGHTER = (
    (WEAKEST, FLYING), ("Attack Highest DPS", FLYING), (CLOSEST, FLYING), ("Attack Highest Value", FLYING), ("Attack Mobile Anti Air", "Air & Fighter"),
    ("Attack Mobile Anti Surface", "Air & (Bomber | Gunship)"), ("Attack Mobile Missile Defense", "Air & MissileDefense"), (AT_FABBERS, "Air & Fabber"))

# orders of targets. The first one with a target in reach counts, and a land group goes for a Commander in reach before anything else
AIMS = {
    "near": ("Closest",), "army": ("Mobile Artillery", "Mobile Units", "Closest"), "towers": ("Anti Surface Defense", "Closest"),
    "works": ("Factory", "Closest"), "mines": ("Fabber", "Resource", "Closest")}
RAIN = {"works": ("Fabber", "Factory", "Resource", "Closest"), "com": ("Commander", "Fabber", "Factory", "Resource", "Closest")}
KITES = ("Mobile Anti Surface", "Mobile Anti Air", "Closest")


def network(kinds, away, wanted, go, turn, few, health=0.0, mode="", com=0.0):
    """kinds: (name, unit types) for each output but the last, which is the one that turns back. go and turn: the strength from which a group attacks, and
    below which it turns back. few: below that share of the units and buildings at a place a group counts as weaker than it is. health: how much of
    the strength is health, and the rest is damage. For aircraft it is none, as the enemies' health is that of all units there, tanks too.
    mode: Range or Micro, to ask for that kind of attack first and for the plain one after it. com: how much stronger a group must be to go for a Commander
    in reach, which a land group does before anything else"""
    outputs = [*kinds, (away, "")]
    count = len(outputs)
    order = [part + kind for part in wanted for kind in ([" " + mode, ""] if mode else [""])]
    first, bias, last, limits = [0] * (INPUTS * HIDDEN), [0] * HIDDEN, [0] * (HIDDEN * count), [0] * count
    first[HEALTH * HIDDEN], first[DAMAGE * HIDDEN + 1], first[UNITS * HIDDEN + 2], bias[2] = 1, 1, -1, -few   # the third is few - units, and 0 above it
    for place, (name, _) in enumerate(kinds):
        last[place], last[count + place], last[2 * count + place] = STEEP * health, STEEP * (1 - health), -2 * STEEP
        rank = next((i for i, part in enumerate(order) if name.replace("  ", " ") == "Attack " + part), len(order) + place % 3)
        limits[place] = round(STEEP * (go + (com if "Commander" in name else 0)) + APART * rank, 3)
    limits[-1] = round(STEEP * (go - turn), 3)
    return {
        "inputNodes": INPUTS, "hiddenNodes": HIDDEN, "outputNodes": count, "hiddenActivationType": "RecLinear", "outputActivationType": "Sigmoid",
        "inputWeights": first, "inputBiasWeights": bias, "hiddenLayers": [{"weights": last, "biasWeights": limits}],
        "outputNames": [name for name, _ in outputs], "outputToTypes": [types for _, types in outputs]}


def networks(p):
    land = [(name + mode, types) for name, types in LAND for mode in ("", " Range", " Micro")]
    return {
        "land_attack": network(land, "RunAway", AIMS[p["net_aim"]], p["net_go"], p["net_run"], p["net_few"], health=0.5, mode=p["net_mode"], com=p["net_com"]),
        "bomber_attack": network(BOMBER, "RunAway", RAIN[p["rain_aim"]], p["rain_go"], p["rain_run"], p["rain_few"]),
        "fighter_attack": network(FIGHTER, "Run Away", KITES, p["kite_go"], p["kite_run"], 0)}
