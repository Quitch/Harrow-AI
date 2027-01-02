"""What the Commander and the fabbers build"""
from conditions import (
    ADVANCED_SPOT, AIR_FABBERS_2, AIR_WORKS, AIR_WORKS_2, AWAY, BEAMS, BOARDERS_2, BOMBERS, BOT_WORKS, BOT_WORKS_2, CANNONS, CATALYSTS, ENEMY_HERE, DEEP_EXTRACTORS, ENGINES, EXTRACTORS, FABBERS, FABBERS_2, FERRIES, FLAGS, FLAK, FREE_BODY,
    FREE_PLANET, FULL_PLANET, GAS_GIANT, GATES, HEAVY_WORKS, HELD, HERE, HOME_ARMY, HOME_BASE, JIGS, LAND, LAND_WORKS, MANY_PLANETS, MARKS, METAL_SPOT, NO_ENEMY_HERE, NO_FREE_PLANET,
    NO_LAND, NO_METAL_SPOT, NO_ORBITAL_FABBER_THERE, NO_SEA, ONE_PLANET, ORBITAL_FABBERS, ORBITAL_FLEET, PADS, POWER, RADARS, RAIDERS_AIR, RICH, SAFE_PLANET, SEA, SEA_WORKS, SEA_WORKS_2, SHIELDS,
    SHIPS, SILOS, SKY_TITANS, SOLID, TANK_WORKS, TANK_WORKS_2, UMBRELLAS, UNREACHED_SPOT, WORKS, YARDS, awake, calm_start, check, count, count_all, elsewhere, enemy_commander, enemy_ratio, energy_banked, energy_below, entry, ferry_crew, flooded, here, in_base, in_transit, launch_site, metal_banked, no, place, pool, quiet, raiders_near, ratio, ruled, rules, sailing, sailing_time, seen, spare, unmet, value, weapon_site, weapon_wings, yes)

COMMANDER, BASIC, ADVANCED = ["HwCommander"], ["HwFabs"], ["HwFabs2"]
ANY = COMMANDER + BASIC + ADVANCED
SPOT_TESTS = ("CanFindMetalSpotToBuildBasic", "CanFindMetalSpotToBuildAdvanced", "CanFindEnergySpotToBuild")
WAYS = {way: [("HwFabs", "Hw%sFabs" % key), ("HwFabs2", "Hw%sFabs2" % key)] + [(unit, unit) for unit in units]
        for way, key, units in (("Walking", "Walk", ()), ("Hovering", "Hover", ()), ("Flying", "Wing", ("HwAirFab", "HwAirFab2")), ("Swimming", "Swim", ("HwShipFab", "HwShipFab2")))}
WAYS["Commanding"] = [("HwCommander", "HwCommander")]
ON_FOOT = ["HwLandFabs"]   # aircraft and ships can't use a teleporter
FACTORY = {"bot": "BasicBotFactory", "tank": "BasicVehicleFactory", "air": "BasicAirFactory", "sea": "BasicNavalFactory"}
GUNS = "Structure & SurfaceDefense"
ECONOMY = "Structure & Economy"
WORKS_OF = {"bot": BOT_WORKS, "tank": TANK_WORKS, "air": AIR_WORKS}
# only a basic fabber of the right kind can raise an advanced factory, or an advanced one of its own kind
MASTERED = ["HwTankFab2", "HwBotFab2", "HwAirFab2", "HwShipFab2"]
MASTERS = {"HwVehicleWorks2": ["HwTankFab", "HwTankFab2"], "HwBotWorks2": ["HwBotFab", "HwBotFab2"], "HwAirWorks2": ["HwAirFab", "HwAirFab2"], "HwNavalWorks2": ["HwShipFab"]}


HEAVY_LAND = {"tank": ("HwVehicleWorks2", TANK_WORKS, TANK_WORKS_2), "bot": ("HwBotWorks2", BOT_WORKS, BOT_WORKS_2)}


class Fabbers:
    def __init__(self, params):
        self.p = p = params
        self.cap = count(WORKS, "<", p["fac_max"])
        self.room = ratio(WORKS, EXTRACTORS, "<", p["fac_per_mex"])
        self.room_alone = [ONE_PLANET, ratio(WORKS, EXTRACTORS, "<", p["fac_alone"])] if p["fac_alone"] else []
        self.hot = ratio(WORKS, EXTRACTORS, "<", p["fac_hot"])
        self.bank = [metal_banked(p["bank"]), energy_banked(0.2)]
        # the land here is ours, and the enemy lives on another planet
        self.calm_home = quiet(p) if p["quiet"] else None
        self.ruling = ruled(p)

    def entries(self):
        """Order matters only between entries of the same priority"""
        parts = (self.opening, self.blue_opening, self.power, self.metal, self.works, self.late_works, self.flood_works, self.sea_answer, self.wet_works,
                 self.diver_works, self.heavy_works, self.shore_works, self.won_works, self.engines, self.catalysts, self.swim_works, self.space, self.grid,
                 self.flags, self.forts, self.fields, self.shields, self.eyes_and_towers, self.lend_a_hand, self.probes)
        entries = [e for part in parts for e in part()]
        if not self.p["help_min"]:
            entries = [{k: v for k, v in e.items() if k != "min_num_assisters"} if set(e.get("builders", ())) <= {*ADVANCED, *MASTERED} else e for e in entries]
        entries = self.tethered(entries) if self.p["com_stay"] else entries
        return self.asked_apart(entries) if self.p["spot_ways"] else entries

    # --- shapes that many entries share

    def tethered(self, entries):
        """The AI keeps a Commander to its main base only while an enemy may be on the planet. Alone there it takes work at every base, and leaves its towers behind.
        So once the walls stand it works only in the base that has them. The fabbers' part of an entry stays as it is."""
        out = []
        for e in entries:
            if "HwCommander" not in e.get("builders", []) or e["name"] in ("Harrow Flag", "Harrow Flag Power", "Harrow Flight"):
                out.append(e)
                continue
            fabbers = [b for b in e["builders"] if b != "HwCommander"]
            if e["instance_count"] > 0:
                e = {"shared_instance_count": "hw-both" + e["name"].replace("Harrow", "").replace(" ", "-").lower(), **e}
            if fabbers:
                out.append({**e, "builders": fabbers})
            places = [count_all(FLAGS, "<", 1), HOME_BASE]
            if self.p["com_stay"] > 1 and e.get("task_type") == "BuilderAssist":   # it walks to whatever is under construction anywhere on the planet
                places.pop()
            groups = [g + [where] for g in e["build_conditions"] for where in places]
            out.append({**e, "name": e["name"] + (" Self" if fabbers else ""), "builders": COMMANDER, "build_conditions": groups})
        return out

    @staticmethod
    def asked_apart(entries):
        """The engine keeps one answer for each base and moment, whoever asked. A bot that can't get to a spot under water then answers for the aircraft beside it.
        The spot stays open, and an open spot can hold back every new base. So each way of moving gets an entry of its own, whose test has a number of its own."""
        out = []
        for e in entries:
            if not any(t["test_type"] in SPOT_TESTS for g in e["build_conditions"] for t in g):
                out.append(e)
                continue
            known = [old for members in WAYS.values() for old, _ in members]
            crews = {way: [new for old, new in members if old in e["builders"]] for way, members in WAYS.items()}
            crews["Other"] = [b for b in e["builders"] if b not in known]
            ways = [(number, way, who) for number, (way, who) in enumerate(crews.items(), 1) if who]
            if len(ways) > 1 and e["instance_count"] > 0:
                e = {"shared_instance_count": "hw-ways" + e["name"].replace("Harrow", "").replace(" ", "-").lower(), **e}
            for n, (number, way, who) in enumerate(ways):
                groups = [[dict(t, value0=number) if t["test_type"] in SPOT_TESTS else t for t in g] for g in e["build_conditions"]]
                out.append({**e, "name": e["name"] + (" " + way if n else ""), "builders": who, "build_conditions": groups})
        return out

    def with_room(self, groups):
        """Nothing but the army needs metal where there is no other planet, so more factories may stand there"""
        if not self.room_alone:
            return groups
        return groups + [[t for t in g if t is not self.room] + self.room_alone for g in groups if any(t is self.room for t in g)]

    def saved(self, groups):
        """From so many basic factories on, the next waits until an advanced one stands. Metal that piles up all the same may be spent."""
        if not self.p["adv_hold"]:
            return groups
        reasons = (count(WORKS, "<", self.p["adv_hold"]), count(HEAVY_WORKS, ">=", 1, False), metal_banked(0.5))
        return [g + [reason] for g in groups for reason in reasons]

    def factory(self, kind, name, priority, groups, n=1, shared=None, buffer=None, near=None):
        groups = self.saved(self.with_room(groups))
        if buffer is None:
            buffer = self.p["sea_buf"] if kind == "sea" else 5
        key = FACTORY[kind]
        if kind == "air" and self.p["blue"] and not name.startswith("Opening"):
            groups = [g + [count(WORKS, ">=", 1)] for g in groups]
        if self.p["gate_ahead"] and kind != "sea":   # a new base knows where a factory fits before it knows where the teleporter does
            groups = [g + [HELD] for g in groups] + ([g + [NO_LAND, enemy_commander("<=")] for g in groups] if kind == "air" else [])
        if kind == "sea":
            groups = [g + may for g in groups for may in sailing(self.p["lake"], self.p["lake_r"])]
        return entry(name, key, priority, ANY, [g + [place(key)] for g in groups], n=n, helpers=(0, 3), shared=shared, sort="FromMainBase",
                     placement=rules(buffer=buffer, near=near))

    def after_gate(self, groups):
        """gate_ahead=2: on another planet power waits for the teleporter too, or the fabber that has just landed begins with a plant"""
        return [g + may for g in groups for may in ([HELD], [NO_LAND, enemy_commander("<=")])] if self.p["gate_ahead"] > 1 else groups

    def few(self, groups):
        """A quiet home needs no more land works than hold it"""
        p = self.p
        if not p["rest_fac"]:
            return groups
        reasons = [[test] for test in (*awake(p), count(WORKS, "<", p["rest_fac"]))] + ([spare(p)] if p["rest_bank"] else []) + ([[AWAY]] if p["rest_out"] else [])
        return [g + reason for g in groups for reason in reasons]

    def land_pair(self, name, priority, groups, **more):
        """A tank and a bot entry. groups(mix) gives the condition groups, and mix picks the kind that is short of its share."""
        return [self.factory(kind, name.format(kind.capitalize()), priority, self.few(groups(ratio(BOT_WORKS, TANK_WORKS, op, self.p["heavy"]))), **more)
                for kind, op in (("tank", ">"), ("bot", "<="))]

    def advanced(self, key, name, priority, groups, n=1, shared="hw-works2", push=0):
        p = self.p
        ready = [[count(EXTRACTORS, ">=", p["adv_mex"])]] if p["adv_mex"] else [[]]
        if p["adv_one"]:
            ready = [[ONE_PLANET, count(EXTRACTORS, ">=", p["adv_one"])], [MANY_PLANETS] + ready[0]]
        if p["adv_all"]:   # the extractors of every planet together: a small planet may never have enough of its own
            ready.append([MANY_PLANETS, count(EXTRACTORS, ">=", p["adv_all"] // 2), count_all(EXTRACTORS, ">=", p["adv_all"])])
        if p["adv_works"]:   # an even game may never bring that many extractors, but the basic factories add up
            ready.append([count(WORKS, ">=", p["adv_works"])])
        if p["quiet_adv"]:
            ready.append(self.calm_home + [count(EXTRACTORS, ">=", p["quiet_adv"])])
        who = MASTERS[key] + ([b for b in ("HwTankFab", "HwBotFab", "HwAirFab") if b not in MASTERS[key]] if p["any_fab"] else [])
        return entry(name, key, priority, who, [g + r + [place(key)] for g in groups for r in ready], n=n, helpers=(push or p["adv_lo"], max(8, 2 * push)), shared=shared,
                     placement=rules(buffer=5))

    # --- the opening

    def opening(self):
        p = self.p
        return [
            self.factory(p["first"], "Opening Works", 1000, [[count(WORKS, "<", 1), LAND]]),
            self.factory("air", "Opening Works Air", 999, [[count(WORKS, "<", 1)] + dry for dry in self.sea_first()]),
            entry("Opening Mine", "BasicMetalExtractor", 990, ANY, [[count(EXTRACTORS, "<", p["open_mex"]), METAL_SPOT]], n=4, shared="hw-mine",
                  sort="FromBuilder", placement=rules("FromBaseCenter", 0)),
            entry("Opening Power", "HwPower", 980, ANY, self.after_gate([[count(POWER, "<", p["open_pw"]), place("HwPower")]]), helpers=(0, 2), shared="hw-power",
                  placement=rules()),
        ]

    def sea_first(self):
        """In the first seconds of a game the AI may know where air works fit and not yet where sea works do. So with ships first, the Commander makes an
        extractor and then looks again. No other air works may pass before the first works either: see factory()."""
        return [[LAND], [NO_SEA, NO_METAL_SPOT], [count(EXTRACTORS, ">=", 1)]] if self.p["blue"] else [[]]

    def blue_opening(self):
        """An all-water planet: ships first, and one air works for every few sea works"""
        p = self.p
        if not p["blue"]:
            return []
        return [
            # SEA can be false for a while at the start, and each start point has room for another clearance
            *[self.factory("sea", "Opening Works Sea %d" % gap, 1001, [[count(SEA_WORKS, "<", 1), NO_LAND]], shared="hw-works-sea-1", buffer=gap)
              for gap in (0, 2, 5)],
            self.factory("sea", "Blue Sea Works", 870, [
                [NO_LAND, SEA, count(SEA_WORKS, ">=", 1), self.room, self.cap, ratio(AIR_WORKS, SEA_WORKS, ">=", 1.0 / p["blue"])],
                [NO_LAND, SEA, count(SEA_WORKS, "<", 2), count(AIR_WORKS, ">=", 1), count(EXTRACTORS, ">=", 4)]], shared="hw-works"),
        ]

    # --- income

    def beside_commander(self, entries, **more):
        """The Commander looks for a site beside itself first: the strongest builder loses the most by walking"""
        if not self.p["com_near"]:
            return entries
        close = rules(near=("Commander", self.p["com_near"]), **more)
        return [dict(e, name=e["name"] + " Beside", builders=COMMANDER, base_sort="FromBuilder", placement_rules=close) for e in entries
                if e["builders"] == ANY] + entries

    def own_works(self, entries):
        """With com_fac, the Commander also has land works of its own to build where it stands, and doesn't wait for the fabbers' turn"""
        if not self.p["com_fac"]:
            return entries
        return [dict(e, shared_instance_count="hw-works-com") if e["name"].endswith(" Beside") else e for e in self.beside_commander(entries, buffer=5)]

    def heavy_power(self, short):
        """The advanced power plants"""
        p = self.p
        if not p["pw2"]:
            return []
        out = [entry("Power Emergency 2", "HwPower2", 945, ADVANCED, [[energy_below(0.7), short, place("HwPower2")]], n=2, helpers=(2, 6),
                     shared="hw-power2", placement=rules())]
        if p["pw_first"]:
            out.append(entry("Power First", "HwPower2", 1012, ADVANCED, [
                [count_all(EXTRACTORS, ">=", p["pw_first"]), energy_below(p["pw_first_e"]), place("HwPower2")]], n=p["pw_first_n"], helpers=(2, 6),
                             sort="FromMainBase", placement=rules()))
        return out

    def power(self):
        p = self.p
        short = ratio(POWER, EXTRACTORS, "<", p["pw_cap"])
        low = value("CurrentEnergyEfficiency", "<", p["pw_em_eff"])
        heavy = self.heavy_power(short)
        return self.beside_commander([
            entry("Power Emergency", "HwPower", 940, ANY, self.after_gate([
                [low, energy_below(p["pw_em_st"]), short, place("HwPower")],
                [value("CurrentEnergyEfficiency", "<", 0.6), energy_below(0.05), place("HwPower")]]), n=p["pw_em_n"], helpers=(0, 3), shared="hw-power",
                  sort="FromMainBase", placement=rules()),
            *heavy,
            entry("Power Balance", "HwPower", 941, ANY, self.after_gate([
                [metal_banked(p["bal_m"]), energy_below(p["bal_e"]), ratio(POWER, EXTRACTORS, "<", p["bal_cap"]), place("HwPower")]]), n=p["bal_n"],
                  helpers=(0, 3), shared="hw-power-bal", sort="FromMainBase", placement=rules()),
            entry("Power Ahead", "HwPower", p["pw_pri"], ANY, self.after_gate([
                [ratio(POWER, EXTRACTORS, "<", p["pw_mex"]), energy_below(0.8), count(EXTRACTORS, ">=", 4), place("HwPower")]]), helpers=(0, 2),
                  shared="hw-power", sort="FromMainBase", placement=rules()),
        ]) + ([entry("Power Commander", "HwPower", 851, COMMANDER, [
            [ratio(POWER, EXTRACTORS, "<", p["com_pw"]), energy_below(0.95), count(EXTRACTORS, ">=", 4), place("HwPower")]], sort="FromBuilder",
                     placement=rules(near=("Commander", p["com_near"] or 45)))] if p["com_pw"] else []) + [   # before it walks to an extractor
            entry("Geothermal", "GeothermalPlant", 870, ANY, [[yes("CanFindEnergySpotToBuild"), count(EXTRACTORS, ">=", 6)]] + (
                [[yes("CanFindEnergySpotToBuild"), no("BaseHasEmptyMetalSpotForBasic"), count(EXTRACTORS, ">=", p["geo_stuck"]), metal_banked(0.6)]]
                if p["geo_stuck"] else []), n=2, helpers=(0, 2),
                  sort="FromBuilder", placement=rules("FromBaseCenter", 0)),
        ] + ([entry("Geothermal Open", "GeothermalPlant", p["geo_open"], ANY, [
            [yes("CanFindEnergySpotToBuild"), no("BaseHasEmptyMetalSpotForBasic"), count(EXTRACTORS, ">=", p["geo_open_mex"])]], n=2, helpers=(0, p["geo_open_hi"]),
                    sort="FromBuilder", placement=rules("FromBaseCenter", 0))] if p["geo_open"] else []) + ([entry("Orbit Plant", "GeothermalPlant", 1012, ["HwOrbFabs"], self.after_gate([[yes("CanFindEnergySpotToBuild")]]), n=4,
                    helpers=(p["orb_plant_lo"], 6), sort="FromBuilder",
                    placement=rules("FromBaseCenter", 0))] if p["orb_plant"] else [])

    def metal(self):
        p = self.p
        free = rules("FromBaseCenter", 0)
        task = "AreaBuild" if p["mine_area"] else None
        calm = [raiders_near("<", p["calm_n"], p["calm"])] if p["calm"] else []   # fabbers die on the way to a base that raiders walk past
        rich = []
        stay = [count(EXTRACTORS, "<", p["quiet_com_hi"])] if p["quiet_com_hi"] else []   # then it goes home, where its towers are
        if p["quiet_com"]:   # it stands still at a quiet home, with the strongest build arm that needs no factory. It can't carry out AreaBuild.
            rich.append(entry("Deep Mine Commander Quiet", "AdvancedMetalExtractor", 873, COMMANDER, [
                self.calm_home + [ADVANCED_SPOT, count(EXTRACTORS, ">=", p["quiet_com"]), metal_banked(0.3)] + stay], sort="FromBuilder", placement=free))
        more = []   # an entry's number holds for every planet together
        if p["quiet_mine"]:
            more.append(entry("Mine Quiet", "BasicMetalExtractor", p["mine_pri"] - 1 + p["mine_up"], BASIC, [self.calm_home + [METAL_SPOT]], n=p["quiet_mine"], sort=p["mine_sort"],
                              placement=free, task=task))
        if p["mine_air"]:   # an air fabber is there three times as fast, and on an island nobody else is
            more.append(entry("Mine Air", "BasicMetalExtractor", 1013, ["HwAirFab"], [self.calm_home + [METAL_SPOT]], n=p["mine_air"], sort=p["mine_sort"],
                              placement=free, task=task))
        if p["far_mine"]:
            more.append(entry("Mine Far", "BasicMetalExtractor", p["mine_pri"] + 1 + p["mine_up"], BASIC, [[AWAY, METAL_SPOT] + calm], n=p["far_mine"], sort=p["mine_sort"],
                              placement=free, task=task))
        ranks = (("", 0, []),) + ((("Up", p["mine_up"], [MANY_PLANETS]),) if p["mine_up"] else ())   # one planet has fewer spots, and an army on it from the start
        rounds = [("", [], task)]
        if p["mine_safe"]:   # on a round of AreaBuild a fabber walks straight to each spot. The default task takes a safe way to one spot.
            rounds = [("", [count(EXTRACTORS, "<", p["mine_safe"])], "AreaBuild"), ("One", [count(EXTRACTORS, ">=", p["mine_safe"])], None)]
        return rich + more + [
            *[entry(" ".join(filter(None, ("Mine", up, way))), "BasicMetalExtractor", p["mine_pri"] + rise, BASIC, [[METAL_SPOT] + calm + where + when], n=p["mine_n"],
                    shared="hw-mine", sort=p["mine_sort"], placement=free, task=how) for up, rise, where in ranks for way, when, how in rounds],
            entry("Mine Commander", "BasicMetalExtractor", p["com_pri"], COMMANDER, [[METAL_SPOT, count(EXTRACTORS, "<", p["com_mine"])]], sort="FromBuilder",
                  placement=free),
            entry("Mine Veteran", "BasicMetalExtractor", 700, ADVANCED, [[METAL_SPOT]], shared="hw-mine", sort="FromBuilder", placement=free),
        ] + ([entry("Deep Mine", "AdvancedMetalExtractor", 900, ADVANCED, [[ADVANCED_SPOT, count(HEAVY_WORKS, ">=", 1)]], n=p["deep_n"],
                    helpers=(0, p["deep_hi"]), sort="FromBuilder", placement=free, task="AreaBuild")] if p["deep_n"] else []) + ([
                        entry("Deep Mine First", "AdvancedMetalExtractor", 946, ADVANCED, [[ADVANCED_SPOT, count(HEAVY_WORKS, ">=", 1), count(DEEP_EXTRACTORS, "<", p["deep_first"])]],
                              n=p["deep_first_n"], helpers=(0, p["deep_hi"]), sort="FromBuilder", placement=free, task="AreaBuild")] if p["deep_first"] else [])

    def grid(self):
        """Power that follows storage: an advanced extractor pays as much as two basic ones, so the extractor count says too little"""
        p = self.p
        if not p["grid"]:
            return []
        grown = count(HEAVY_WORKS, ">=", 1, False)
        if not p["pw2"]:   # one advanced plant is seven basic ones
            return [entry("Grid", "HwPower", 942, ANY, [[grown, energy_below(p["grid_e"]), metal_banked(0.05), place("HwPower")]], n=4 * p["grid"],
                          helpers=(0, 3), shared="hw-grid", placement=rules())]
        return [
            entry("Grid Heavy", "HwPower2", 902, ADVANCED, [[grown, energy_below(p["grid_e"]), metal_banked(0.05), place("HwPower2")]], n=p["grid"],
                  helpers=(1, 8), shared="hw-grid2", placement=rules()),
            entry("Grid", "HwPower", 942, ANY, [[grown, energy_below(0.6 * p["grid_e"]), metal_banked(0.25), place("HwPower")]], n=1 + p["grid"],
                  helpers=(0, 2), shared="hw-grid", placement=rules()),
        ]

    # --- factories: one for every so many extractors, sooner when metal is banked

    def works(self):
        p = self.p
        second = {"bot": "tank", "tank": "bot", "air": "tank"}[p["first"]]
        few_air = [ratio(AIR_WORKS, SEA_WORKS, "<", 1.0 / p["blue"])] if p["blue"] else []
        return [
            self.factory("air", "Air Works", p["air_pri"], [[count(AIR_WORKS, "<", 1), count(WORKS, ">=", 1), count(EXTRACTORS, ">=", p["air_mex"])]], shared="hw-works"),
            self.factory(second, "Second Works", 825, [[count(WORKS_OF[second], "<", 1), LAND, count(EXTRACTORS, ">=", 6)]], shared="hw-works"),
            *self.own_works(self.land_pair("{} Works", 868, lambda mix: [[self.room, self.cap, LAND, mix]], shared="hw-works")),
            *self.land_pair("{} Works Bank", 869, lambda mix: [self.bank + [self.cap, LAND, mix, self.hot]], n=p["bank_n"], shared="hw-works-bank"),
            self.factory("air", "Air Works More", p["air_more_pri"], (self.few if p["rest_air"] else list)([
                [self.room, self.cap, LAND, ratio(AIR_WORKS, WORKS, "<", p["air_more"])], [self.room, self.cap, NO_LAND] + few_air]), shared="hw-works"),
            *([self.factory("air", "Air Works Bank", p["air_more_pri"], [self.bank + [self.cap, LAND, self.hot, ratio(AIR_WORKS, WORKS, "<", p["air_more"])]], n=p["bank_n"],
                            shared="hw-works-bank")] if p["air_bank"] else []),
            *([self.factory("air", "Air Works Answer", 871, [[seen(RAIDERS_AIR), enemy_ratio(">", p["air_answer_r"], "Air", "AntiAir"), count(WORKS, ">=", 4),
                                                              count(AIR_WORKS, "<", p["air_answer"])]], shared="hw-works-answer")] if p["air_answer"] else []),
            self.factory("sea", "Sea Works", 818, [
                [SEA, NO_LAND, count(SEA_WORKS, "<", 4), self.room, count(AIR_WORKS, ">=", 1)], [SEA, seen(SHIPS), count(SEA_WORKS, "<", 2)]],
                         shared="hw-works"),
        ]

    def flood_works(self):
        p = self.p
        if not p["flood"]:
            return []
        out = self.land_pair("Flood {} Works", 869, lambda mix: [flooded(p) + [LAND, count(WORKS, ">=", 3), count(WORKS, "<", p["flood_top"]), mix]],
                             n=p["flood_n"], shared="hw-works-flood") if p["flood_n"] else []
        if p["flood_adv"]:
            key, basic, heavy = HEAVY_LAND[p["works2"]]
            out.append(entry("Flood Heavy Works", key, 870, MASTERS[key], [
                flooded(p) + [RICH, LAND, count(heavy, "<", 1), count(basic, ">=", 1), count(WORKS, ">=", p["flood_adv"]), place(key)]],
                             helpers=(p["adv_lo"], 8), shared="hw-works2", placement=rules(buffer=5)))
        return out

    def late_works(self):
        p = self.p
        if not p["late"]:
            return []
        flood = [metal_banked(p["late_m"]), energy_banked(0.4), count(EXTRACTORS, ">=", p["late_mex"]), LAND]
        cap = count(WORKS, "<", p["late_cap"]) if p["late_cap"] else self.cap
        caps = [[ONE_PLANET, count(WORKS, "<", p["late_one"])], [MANY_PLANETS, cap]] if p["late_one"] else [[cap]]
        return self.land_pair("Late {} Works", 869, lambda mix: [flood + c + [mix] for c in caps], n=p["late"], shared="hw-works-late")

    def sea_answer(self):
        p = self.p
        out = [self.factory("sea", "Sea Answer", 870, [
            [SEA, seen(SHIPS), self.sea_need(), count(EXTRACTORS, ">=", 7), count(SEA_WORKS, "<", p["sea_max"]), ratio(SEA_WORKS, WORKS, "<", p["sea_share"])]],
                             n=p["sea_n"], shared="hw-works-sea")]
        if p["surge"]:   # ships near every base stop the fabbers there, and hold the whole land army at home, so this goes before extractors
            out.append(self.factory("sea", "Sea Surge", 873, [
                [SEA, seen(SHIPS), enemy_ratio(">", p["surge"], "Naval", "Naval"), count(WORKS, ">=", 2), count(SEA_WORKS, "<", p["surge_max"])]], n=2, shared="hw-works-surge"))
        return out

    def sea_need(self):
        return enemy_ratio(">", self.p["sea_r"], "Naval", "Naval")

    def wet_works(self):
        """No land works can be placed (little dry ground): air and sea works take the turn that the land works pass up"""
        p = self.p
        if not p["fall"]:
            return []
        few = count(LAND_WORKS, "<", p["fall"])
        spill = [metal_banked(p["late_m"]), energy_banked(0.4), count(EXTRACTORS, ">=", 7), self.cap, few]
        hot = self.bank + [self.cap, self.hot, few]
        return [
            self.factory("sea", "Late Sea Works", 867, [[SEA] + spill + [ratio(SEA_WORKS, AIR_WORKS, "<=", 0.7)]], shared="hw-works-late"),
            self.factory("air", "Late Air Works", 866, [spill], shared="hw-works-late"),
            self.factory("sea", "Fall Sea Works", 867, [[SEA] + hot + [ratio(SEA_WORKS, AIR_WORKS, "<=", 1.0)]], shared="hw-works-bank"),
            self.factory("air", "Fall Air Works", 866, [hot], shared="hw-works-bank"),
        ]

    def diver_works(self):
        """Metal that only fliers, ships, and the Commander can reach: a builder that finds no spot asks for an air works"""
        none = [count(WORKS, ">=", 1), count(AIR_WORKS, "<", 1)]
        return [self.factory("air", "Diver Works", 985, [
            none + [count(EXTRACTORS, "<", 3), NO_METAL_SPOT], none + [UNREACHED_SPOT, NO_METAL_SPOT]])]

    def heavy_works(self):
        p = self.p
        key, basic, heavy = HEAVY_LAND[p["works2"]]
        started = count(heavy, ">=", 1, False)
        crew = [count(FABBERS_2, ">=", 2)] if p["hands2"] else []
        up = p["adv_up"]   # without it, every free metal spot and every basic factory goes first
        works = [
            self.advanced(key, "Heavy Works", 865 + up, [[RICH, LAND, count(heavy, "<", 1), count(basic, ">=", 1)]], push=p["adv_push"]),
            self.advanced(key, "Heavy Works More", 835, [[RICH, LAND, count(heavy, "<", p["adv_fac"]), started, *crew, metal_banked(p["adv_metal"])]]),
            self.advanced("HwAirWorks2", "High Works", 864 + up, [
                [RICH, NO_LAND, count(AIR_WORKS_2, "<", 2), count(AIR_WORKS, ">=", 2)],
                [RICH, count(LAND_WORKS, "<", p["fall"]), count(HEAVY_WORKS, "<", 1), count(AIR_WORKS, ">=", 2)]]),
            self.advanced("HwNavalWorks2", "Deep Works", 866, [
                [RICH, NO_LAND, SEA, count(SEA_WORKS_2, "<", 1), count(SEA_WORKS, ">=", 1)],
                [RICH, SEA, seen(SHIPS), self.sea_need(), count(SEA_WORKS_2, "<", 2), count(SEA_WORKS, ">=", 1)]]),
        ]
        if p["ferry"] and p["beach"]:
            works.append(entry("Beach Works", "HwAirWorks2", 905, MASTERS["HwAirWorks2"], [
                self.ruling + [RICH, FREE_PLANET, count(PADS, ">=", 1), count(AIR_WORKS, ">=", 1), count(AIR_WORKS_2, "<", 1), place("HwAirWorks2")]], helpers=(2, 8),
                               shared="hw-works2-beach", placement=rules(buffer=5)))
        if p["adv_per"]:   # an advanced factory for so many advanced extractors, without waiting for banked metal
            works.append(self.advanced(key, "Heavy Works Grown", 903, [[RICH, LAND, started, count(heavy, "<", p["adv_top"]), ratio(heavy, DEEP_EXTRACTORS, "<", p["adv_per"])]]))
        if p["sink"]:   # a flood of metal buys heavier works
            works.append(self.advanced(key, "Sink Heavy Works", 903, [
                [RICH, LAND, metal_banked(p["sink_m"]), energy_banked(0.3), started, count(heavy, "<", p["sink_adv"])]], n=p["sink"],
                                       shared="hw-sink"))
        return works

    def shore_works(self):
        p = self.p
        if not p["shore"]:
            return []
        return [self.factory("sea", "Shore Works", 871, [
            [SEA, LAND, count(SEA_WORKS, "<", 1), count(WORKS, ">=", p["shore_fac"]), count(EXTRACTORS, ">=", p["shore"])]], shared="hw-works-shore")]

    # --- ending a game that the land army has won here

    def won_works(self):
        p = self.p
        out = [entry("Cannon Won", "HwCannon", 901, ADVANCED, [
            self.ruling + [RICH, count(CANNONS, "<", p["won_cannon"]), place("HwCannon")]], helpers=(1, 6), placement=rules(buffer=4))] if p["won_cannon"] else []
        if p["silo"]:
            out.append(self.silo())
        if p["quiet_cannon"]:
            banked = self.calm_home + [RICH, *spare(p), count(CANNONS, "<", p["cannon_rich"]), place("HwCannon")]
            out.append(entry("Cannon Quiet", "HwCannon", p["cannon_pri"], ADVANCED, [
                self.calm_home + [RICH, count_all(EXTRACTORS, ">=", p["cannon_all"]), count(CANNONS, "<", p["quiet_cannon"]), place("HwCannon")]] + (
                    [banked] if p["cannon_rich"] else []), helpers=(2, 6), placement=rules(buffer=4)))
            if p["cannon_crews"]:   # more at once from banked metal
                out.append(entry("Cannon Crews", "HwCannon", p["cannon_pri"], ADVANCED, [banked], n=p["cannon_crews"], helpers=(1, 6), placement=rules(buffer=4)))
        return out

    def silo(self):
        p = self.p
        deep = [count_all(DEEP_EXTRACTORS, ">=", p["silo_deep"])] if p["silo_deep"] else []
        fort = [HOME_BASE] if p["silo_fort"] else []
        fort += [count_all(doom, "<", 1, True) for option, doom in (("halley", ENGINES), ("cata", CATALYSTS)) if p[option]]
        fort += [count_all(AIR_FABBERS_2, "<", p["silo_wait"])] if p["silo_wait"] else []
        return entry("Silo", "HwSilo", 901, ADVANCED, [
            self.ruling + fort + [RICH, count_all(EXTRACTORS, ">=", p["silo_mex"] + n * p["silo_step"]), *deep, count(SILOS, "<", p["silo"] + 2 * n), place("HwSilo")]
            for n in range(6 if p["silo_step"] else 1)] + ([self.ruling + fort + [RICH, *spare(p), count(SILOS, "<", p["silo"]), place("HwSilo")]] if p["silo_bank"] else []),
                     n=p["silo_n"], helpers=(2, 6), placement=rules(buffer=4))

    def engines(self):
        """Planet engines. The AI fires these and Catalysts by itself, at the planet where the enemy's Commander and economy are worth most, and waits only while its own
        Commander is there"""
        p = self.p
        if not p["halley"]:
            return []
        helpers, rank = (p["doom_help"], 30), p["doom_pri"]
        sites = [site + [elsewhere(p), count_all(EXTRACTORS, ">=", p["halley"])] for site in launch_site()]
        out = self.engine_hands_works()
        for buffer in (3, 0, 1, 2, 5)[:1 + p["doom_fits"]]:   # the same test for another clearance would share its result, so each has a value of its own
            name, room = (" Fit %d" % buffer, {"value0": buffer + 1}) if buffer != 3 else ("", {})
            out += self.engine_works(name, room, buffer, helpers)
            out.append(entry("Engine" + name, "HwEngine", rank, ADVANCED, [site + [dict(place("HwEngine"), **room)] for site in sites],
                             n=p["doom_n"], shared="hw-engine" if p["doom_fits"] else None, helpers=helpers, placement=rules(buffer=buffer)))
        if p["doom_power"]:   # each of the crew draws what four plants give, and the basic fabbers can't help with an engine
            out.append(entry("Engine Power", "HwPower", rank + 1, BASIC, [sites[1] + [energy_below(0.6), place("HwPower")]], n=p["doom_power"], helpers=(0, 3), sort="FromBuilder",
                             placement=rules()))
        if p["halley_guard"]:   # one missile destroys the engines that stand
            out.append(entry("Engine Shield", "HwShield", 1005, ADVANCED, [
                sites[1] + [check("SystemThreat", string0="Nuke", compare0=">", value0=0), count(SHIELDS, "<", p["halley_guard"]), place("HwShield")]],
                             helpers=helpers, placement=rules(near=(ENGINES, 100), buffer=3)))
        return out

    def engine_hands_works(self):
        """The basic factory that comes first where the engines go"""
        p = self.p
        if not p["halley_first"]:
            return []
        held = [HELD] if p["gate_ahead"] > 1 else []
        return [entry("Engine Hands Works " + kind.capitalize(), FACTORY[kind], p["doom_pri"] + 3, BASIC, [
            site + [elsewhere(p), count(WORKS, "<", 1, False), place(FACTORY[kind]), dict(place("HwEngine"), value0=20)] + held for site in launch_site()],
                      shared="hw-engine-hands", helpers=(0, 3), placement=rules(buffer=1)) for kind in (("air", "tank") if p["ferry_air"] else ("tank", "bot"))]

    def engine_works(self, name, room, buffer, helpers):
        """The advanced factory of the engines' crew, with one clearance. room: what sets its test for a place apart from those with another clearance"""
        p = self.p
        kinds = [("Tank", "HwVehicleWorks2", "HwTankFab"), ("Bot", "HwBotWorks2", "HwBotFab")] + ([("Air", "HwAirWorks2", "HwAirFab")] if p["ferry_air"] else [])
        works = [count(HEAVY_WORKS, "<", 1)] + ([count(AIR_WORKS_2, "<", 1)] if p["ferry_air"] else [])
        first = [count(FABBERS, ">=", min(p["halley_first"], p["halley_hands"]), False)] if p["halley_first"] else []
        held = [count(GATES, ">=", 1, False)] if p["gate_ahead"] else []   # a single basic fabber that has just landed would spend nine minutes on it
        early = [site + [elsewhere(p), count_all(EXTRACTORS, ">=", p["halley_works"] or p["halley"])] + first + held for site in launch_site()]
        engine_too = [dict(place("HwEngine"), value0=10 + buffer)] if p["halley_first"] else []
        out = [entry("Engine Works " + kind + name, key, p["doom_pri"], [builder], [site + works + [dict(place(key), **room)] + engine_too for site in early], shared="hw-engine-works",
                     helpers=helpers, placement=rules(buffer=buffer)) for kind, key, builder in kinds]
        if p["doom_works"] > 1:   # above the engine, as nothing of the same priority is begun while that lacks helpers
            more = [launch_site()[1] + [elsewhere(p), count(HEAVY_WORKS, "<", p["doom_works"])]]
            if p["doom_early"]:
                more.append(early[0] + [count(HEAVY_WORKS, ">=", 1, False), count(HEAVY_WORKS, "<", p["doom_works"])])
            out += [entry("Engine Works More " + kind + name, key, p["doom_pri"] + 2, [builder], [g + [dict(place(key), **room)] for g in more], n=p["doom_works"] - 1,
                          shared="hw-engine-works-more", helpers=(0, 8), placement=rules(buffer=buffer)) for kind, key, builder in kinds]
        return out

    def catalysts(self):
        """Five of them cost more than the engines of most planets"""
        p = self.p
        if not p["cata"]:
            return []
        helpers = (p["cata_push"] or p["doom_help"], 30)
        out = []
        if p["cata_air"]:
            held = [count(GATES, ">=", 1, False)] if p["gate_ahead"] else []
            out.append(entry("Catalyst Works", "HwAirWorks2", 1004, ["HwAirFab"], [weapon_wings(p) + held + [count(AIR_WORKS_2, "<", 1), place("HwAirWorks2")]], shared="hw-engine-works",
                             helpers=helpers, placement=rules(buffer=3)))
        out.append(entry("Catalyst", "ControlModule", 1003, ADVANCED, [
            [yes("CanFindControlPointToBuild"), *weapon_site(p)]], n=p["cata_n"], helpers=helpers))
        return out

    def swim_works(self):
        """The land is won and the enemy still stands: it has gone to the water"""
        p = self.p
        if not p["swim"]:
            return []
        afloat = [SEA, ENEMY_HERE, enemy_ratio("<", p["swim_r"]), count(HOME_ARMY, ">=", p["swim_army"], False)] + ([seen("Naval")] if p["lake"] else [])
        return [
            self.factory("sea", "Swim Works", 871, [afloat + [count(SEA_WORKS, "<", 2 + p["swim"])]], n=p["swim"], shared="hw-works-swim"),
            self.factory("air", "Swim Air Works", 870, [afloat + [count(AIR_WORKS, "<", 2 + p["swim"])]], shared="hw-works-swim-air"),
            self.advanced("HwNavalWorks2", "Swim Deep Works", 872, [[RICH] + afloat + [count(SEA_WORKS_2, "<", 1), count(SEA_WORKS, ">=", 1)]]),
        ]

    # --- other planets: a pad, transports that take fabbers over, a gate at each end, then fabbers and armies through the gates

    def space(self):
        p = self.p
        fed = [[AWAY], [count(EXTRACTORS, ">=", p["gate_mex"])]] if p["gate_mex"] else [[]]   # at home, income comes first
        if p["gas"]:   # nothing can go through a gate to a gas giant, and an orbital fabber's trip there counts as presence on another planet
            fed = [f + [count_all(ORBITAL_FABBERS, "<", 1, True)] for f in fed]
        return [
            self.pad(),
            entry("Gate", "HwGate", 872, ANY, [f + [yes("PresenceOnOtherPlanet"), count(GATES, "<", 1), place("HwGate")] for f in fed], helpers=(0, 3),
                  placement=rules(buffer=4)),
            entry("Step Through", None, 995, ON_FOOT, [
                [yes("PlanetWithoutFabberWithTeleporter"), count(GATES, ">=", 1, False), count(FABBERS, ">=", 4)]], n=2, task="TeleportFabberToPlanet"),
            *self.gates(), *self.ferries(), *self.flight(), *self.gas(), *self.yard(), *self.titans(),
        ]

    def flight(self):
        """The Commander leaves a home that is being lost, through a gate, for a planet with less of the enemy's army. It can go back when that turns."""
        p = self.p
        if not p["com_away"]:
            return []
        return [entry("Flight", None, 1020, COMMANDER, [
            [yes("WantCommanderOffPlanetByTeleporter"), count(GATES, ">=", 1, False), enemy_ratio(">", p["com_away"]), count_all(WORKS, ">=", 6)]],
                      task="TeleportFabberToPlanet")]

    def ferries(self):
        """A transport leaves as soon as the pad stands"""
        p = self.p
        if not p["ferry"]:
            return []
        ready = [count(FABBERS, ">=", p["ferry_fab"]), pool(FERRIES, ">=", 1)]
        trips = [[FREE_PLANET] + ready + ([count_all(EXTRACTORS, ">=", p["ferry_safe"])] if p["ferry_safe"] else [])]
        if p["beach"]:   # while the land isn't won. One that hangs over an enemy's planet shuts it to the others
            trips = [trips[0] + [test] for test in (enemy_ratio(">=", p["won"]), count(HOME_ARMY, "<", p["won_army"], False))]
        elif p["ferry_won"]:   # the enemy has nowhere else to live, so it doesn't matter how many of them die there
            trips.append(self.ruling + [FREE_PLANET, count(ferry_crew(p), ">=", 1, False), pool(FERRIES, ">=", 1)])
        if p["gate_crew"]:   # a transport under way to the enemy's planet holds it, and an orbital fabber raises a teleporter there three times as fast
            trips = [trip + may for trip in trips for may in ([here(p)], [count(ORBITAL_FABBERS, "<", 1)])]
        out = self.boats("Ferry", trips, "TransportToPlanet")
        if p["beach"]:
            out.append(entry("Beach", None, 1001, ["HwAirFab2"], sailing_time(p, [self.ruling + [FREE_PLANET, pool(FERRIES, ">=", 1)]]), n=p["beach"], task="TransportToPlanet"))
        if p["ferry_safe"]:   # a planet that the enemy holds takes 40 to 50 of them in a game, and each lives for seconds
            out += self.boats("Ferry Safe", [[SAFE_PLANET] + ready], "TransportToSafePlanet")
        return out

    def boarders(self):
        """The fabbers that the transports take. With ferry_air=3 and 4 the air fabbers have entries of their own"""
        p = self.p
        crew = ["HwTankFab"] if p["ferry_tank"] else ON_FOOT   # one fabber goes to each planet, and a tank fabber raises a teleporter in 91 s, a bot in 143
        if p["ferry_air"] in (1, 2):
            crew = ["HwAirFab"] if p["ferry_air"] == 1 else [*crew, "HwAirFab"]
        return crew

    def boats(self, name, trips, task):
        """ferry_air=3: air fabbers where no enemy has been seen on this planet, or one lives elsewhere for sure, and land fabbers in time where the home is shared.
        4: land fabbers only where the mark of a shared home stands"""
        p = self.p
        crew = self.boarders()
        if p["ferry_air"] not in (3, 4):
            return [entry(name, None, 1000, crew, sailing_time(p, trips), n=p["ferry"], task=task)]
        shared = "hw-" + name.lower().replace(" ", "-")
        extra = []
        if p["ferry_adv"]:   # an advanced one raises a teleporter in 14 to 20 s, and a basic one in 77 to 111. The enemy's home counts as safe while nothing of it is in sight
            mex = p["ferry_adv_mex"] or p["ferry_safe"]
            adv = [HERE, elsewhere(p), FREE_PLANET, count_all(EXTRACTORS, ">=", mex), count(BOARDERS_2, ">=", p["ferry_adv"], False), pool(FERRIES, ">=", 1)]
            if "Safe" not in task:
                extra.append(entry(name + " Advanced", None, 1008, ["HwTankFab2", "HwBotFab2", "HwAirFab2"], sailing_time(p, [adv]), n=p["ferry"], shared=shared, task=task))
            trips = [trip + may for trip in trips for may in ([here(p)], [count_all(BOARDERS_2, "<", p["ferry_adv"], False)], [HERE, count(BOARDERS_2, "<", p["ferry_adv"], False)],
                                                              [count_all(EXTRACTORS, "<", mex)])]   # a moon waits for those at home
        marked = p["ferry_air"] == 4 and p["flag_mark"]
        land = [[count_all(MARKS, ">=", 1, True)] if marked else [ENEMY_HERE, here(p)]] + ([[count_all(EXTRACTORS, "<", p["ferry_land"])]] if p["ferry_land"] else [])   # the first trips go to planets with metal
        return [*extra, entry(name, None, 1000, crew, sailing_time(p, [trip + when for trip in trips for when in land]), n=p["ferry"], shared=shared, task=task),
                entry(name + " Air", None, 1000, ["HwAirFab"], sailing_time(p, [trip + [alone] for trip in trips for alone in ([count_all(MARKS, "<", 1, True)] if marked else calm_start(p))]), n=p["ferry"], shared=shared, task=task)]

    def gas(self):
        """A gas giant has no ground and no metal spots. A Jig there pays 30 metal and 3750 energy a second for 4000 metal, and only an orbital fabber
        can build one. The trip's task picks any body that nothing of ours holds, so on another kind of planet the fabber raises the gate."""
        p = self.p
        if not p["gas"]:
            return []
        crew = ["HwOrbFabs"]
        return [
            entry("Jig", "HwJig", 940, crew, [[GAS_GIANT, count(JIGS, "<", p["gas"]), place("HwJig")]], placement=rules(buffer=2)),
            entry("Orbit Gate", "HwGate", 1007, crew, [[SOLID, AWAY, count(GATES, "<", 1), place("HwGate")]], **self.gate_site()),
            *([entry("Orbit Mine", "BasicMetalExtractor", 1005, crew, [[METAL_SPOT, AWAY, count(EXTRACTORS, "<", p["orb_mine"])]], sort="FromBuilder",
                     placement=rules("FromBaseCenter", 0))] if p["orb_mine"] else []),
            entry("Orbit Trip", None, 900, crew, [[SOLID, FREE_BODY] + may for may in (
                [[count(ORBITAL_FABBERS, ">=", 2)], [enemy_ratio(">=", p["quiet"])]] + ([[SAFE_PLANET, count("Commander", ">=", 1)], [SAFE_PLANET, count(GATES, ">=", 1, False)]] if p["orb_lead"] else [])
                if p["yard"] and p["yard_fab"] >= 2 else [[]])], task="OrbitalFabberMoveToSafePlanet"),
        ]

    def yard(self):
        """An orbital factory at a quiet home, and an orbital fabber that goes ahead of its lasers: units fly only to a planet that asks for them, and only
        a planet with a base of ours asks. The trip founds one before the fabber is there."""
        p = self.p
        if not p["yard"]:
            return []
        crew = ["HwOrbFabs"]
        yards = [self.calm_home + [count(YARDS, "<", p["yard"]), count(EXTRACTORS, ">=", p["yard_mex"]), place("HwOrbitYard")]]
        if p["yard_max"]:   # each takes 60 metal and 2000 energy a second
            yards.append(self.calm_home + [count(YARDS, ">=", 1, False), count(YARDS, "<", p["yard_max"]), metal_banked(p["yard_bank"]), energy_banked(0.3),
                                           place("HwOrbitYard")])
        more = [entry("Pad Second", "OrbitalLauncher", 903, ANY, [
            self.calm_home + [count(PADS, ">=", 1, False), count(PADS, "<", p["pads"]), metal_banked(p["yard_bank"]), place("OrbitalLauncher")]],
                      helpers=(0, 4), placement=rules(buffer=4))] if p["pads"] else []
        return more + [
            entry("Orbit Yard", "HwOrbitYard", 1000, crew, yards, helpers=(1, 4), placement=rules(buffer=4, threat=False)),
            entry("Vanguard Trip", None, 1003, crew, [[SOLID, FREE_PLANET, count(BEAMS, ">=", p["laser_go"], False)]], task="OrbitalFabberMoveToPlanet"),
            entry("Orbit Assist", None, 5, crew, [[count(YARDS, ">=", 1)]], n=-1, task="BuilderAssist"),
        ]

    def titans(self):
        """An orbital titan, built at home by a crew of orbital fabbers. Where the enemy lives elsewhere, one more of them goes ahead: units fly only to a planet with a
        base of ours, and an attack from orbit needs an extractor or the like there. Fabbers that set off within seconds of each other hang at home for good, so only the
        one that the crew has no work for may go: the next titan comes first, and the crew takes it as one"""
        p = self.p
        if not p["sky_titan"]:
            return []
        crew, rich, few = ["HwOrbFabs"], [HERE, count_all(EXTRACTORS, ">=", p["titan_mex"])], count_all(SKY_TITANS, "<", p["sky_titan"], True)
        size = p["titan_crew"]
        crews = [("Sky Titan", p["titan_mex"], size)] + ([("Sky Titan Too", p["titan_big"], 2 * size)] if p["titan_big"] else [])
        spares = [[count(ORBITAL_FABBERS, ">", size, False)]]
        if p["titan_big"]:   # the second crew's fabbers would all leave at once
            spares = [spares[0] + [count_all(EXTRACTORS, "<", p["titan_big"])], [count(ORBITAL_FABBERS, ">", 2 * size, False)]]
        return [
            *([entry("Pad Titan", "OrbitalLauncher", 903, ANY, [rich + [few, count(PADS, ">=", 1, False), count(PADS, "<", p["titan_pads"]), place("OrbitalLauncher")]],
                     helpers=(0, 4), placement=rules(buffer=4))] if p["titan_pads"] > 1 else []),
            *(entry(name, "HwSkyTitan", 1009, crew, [[HERE, count_all(EXTRACTORS, ">=", mex), few, count(ORBITAL_FABBERS, ">=", hands, False), place("HwSkyTitan")]],
                    helpers=(size - 1, size - 1), placement=rules(buffer=2, threat=False)) for name, mex, hands in crews),
            entry("Titan Mine", "BasicMetalExtractor", 1008, crew, [[METAL_SPOT, AWAY, ENEMY_HERE, count(EXTRACTORS, "<", p["titan_mines"])]], sort="FromBuilder",
                  placement=rules("FromBaseCenter", 0, threat=False)),
            entry("Titan Trip", None, 1007, crew, [
                [HERE, elsewhere(p), FREE_PLANET, NO_ORBITAL_FABBER_THERE, count_all(SKY_TITANS, ">=", 1, True), in_transit(ORBITAL_FABBERS, "<", 1), *spare_hand] for spare_hand in spares],
                  task="OrbitalFabberMoveToPlanet"),
            entry("Titan Assist", None, 5, crew, [[HERE]], n=-1, task="BuilderAssist"),   # without one that they pass, the crew leaves the titan to its builder
        ]

    def pad(self):
        p = self.p
        first = [FREE_PLANET, count(PADS, "<", 1)]
        groups = [
            first + [NO_ENEMY_HERE, count(EXTRACTORS, ">=", 12), count(WORKS, ">=", 4), place("OrbitalLauncher")],
            first + [count(EXTRACTORS, ">=", p["pad_mex"]), count(WORKS, ">=", p["pad_fac"]), place("OrbitalLauncher")]]
        if p["pad_soon"]:
            groups.append(first + [count(EXTRACTORS, ">=", p["pad_soon"]), count(WORKS, ">=", p["pad_sf"]), place("OrbitalLauncher")])
        if p["pad_stuck"]:
            groups.append([count(PADS, "<", 1), no("AllEnergySpotsFull"), no("BaseHasEmptyMetalSpotForBasic"), count(EXTRACTORS, ">=", p["pad_stuck"]),
                           count(WORKS, ">=", 1), metal_banked(0.6), place("OrbitalLauncher")])
        if p["crowd"]:   # no metal spot is left at home: 1 this builder finds none, 2 the engine says so
            full = FULL_PLANET if p["crowd"] > 1 else NO_METAL_SPOT
            groups.append(first + [count(EXTRACTORS, ">=", 6), count(WORKS, ">=", p["crowd_fac"]), full, place("OrbitalLauncher")])
        if p["gas"]:   # with no planet left to take, a free body is a gas giant
            groups.append([FREE_BODY, NO_FREE_PLANET, count(PADS, "<", 1), count(EXTRACTORS, ">=", p["gas_mex"]), count(WORKS, ">=", p["gas_fac"]),
                           place("OrbitalLauncher")])
        if p["pad_back"]:   # once every planet is held, only the enemy in orbit brings a lost pad back: no other works makes orbital fighters
            groups.append([MANY_PLANETS, yes("EnemyOrbitalPresenceOnPlanet"), HERE, count(PADS, "<", 1), count(WORKS, ">=", p["pad_sf"]),
                           place("OrbitalLauncher")])
        return entry("Pad", "OrbitalLauncher", p["pad_pri"], ANY, groups, helpers=(p["pad_help"], max(4, p["pad_help"])), placement=rules(buffer=4))

    def gate_site(self, buffer=4):
        return {"sort": "FromBuilder", "placement": rules("FromBaseCenter", buffer=buffer)} if self.p["gate_near"] else {"placement": rules(buffer=buffer)}

    def first_gates(self):
        """The first teleporter on another planet"""
        p = self.p
        out = []
        beside = [in_base("Fabber & Mobile", ">=", 1)] if p["gate_near"] else []   # a new base has no known room for seconds, and the fabber left for an old one
        if p["gate_first"]:   # the army can't follow before there is one, and the enemy finds a new base within minutes
            for buffer in (4, 2, 1, 0)[:1 + p["gate_fits"]]:   # as with the engines, each clearance tries places of its own, and its test has a value of its own
                name, room = (" Fit %d" % buffer, {"value0": buffer + 1}) if buffer != 4 else ("", {})
                out.append(entry("Gate First" + name, "HwGate", 1006, ANY, [[AWAY, count(GATES, "<", 1), dict(place("HwGate"), **room)] + beside],
                                 helpers=(0, p["gate_help"] - 1), shared="hw-gate-first" if p["gate_fits"] else None, **self.gate_site(buffer)))
        return out

    def gate_guard(self):
        """What protects that one, and sees for it"""
        p = self.p
        out = []
        if p["gate_flak"]:   # three bombers keep a lone fabber from ever finishing a teleporter, and a tower for a quarter of its metal shoots them down
            new = [AWAY, enemy_commander("<=")]
            out += [entry("Gate Flak First", "HwFlakTower", 1007, BASIC + ADVANCED, [new + [check("PlanetThreat", string0="Air", compare0=">", value0=0), count(FLAK, "<", 1), place("HwFlakTower")]],
                          helpers=(0, 2), shared="hw-gate-flak", sort="FromBuilder", placement=rules("FromBaseCenter")),
                    entry("Gate Flak", "HwFlakTower", 1005, BASIC + ADVANCED, [new + [count(GATES, ">=", 1), count(FLAK, "<", p["gate_flak"]), place("HwFlakTower")]],
                          helpers=(0, 2), shared="hw-gate-flak", placement=rules("FromBaseCenter", near=(GATES, 50), apart=(FLAK, 20)))]
        if p["gate_eye"]:   # a planet asks for the army only for an enemy that is known there, and a lone fabber sees 100 around it
            out.append(entry("Gate Radar", "HwRadar", 1007, BASIC + ADVANCED, [[AWAY, enemy_commander("<="), count(GATES, ">=", 1, False), count(RADARS, "<", 1), place("HwRadar")]],
                             helpers=(0, 1), placement=rules("FromBaseCenter")))
        if p["gate_guns"]:   # the enemy comes to the first teleporter by groups of 5 to 12 within minutes, and the army can't cross before they're there
            out.append(entry("Gate Guns", "HwSmallTower", 1005, BASIC + ADVANCED, [[AWAY, enemy_commander("<="), count(GATES, ">=", 1), count(GUNS, "<", p["gate_guns"]), place("HwSmallTower")]],
                             n=2, helpers=(0, 2), placement=rules("FromBaseCenter", near=(GATES, 40), apart=(GUNS, 15))))
        return out

    def gates(self):
        p = self.p
        out = self.first_gates() + self.gate_guard()
        if p["gate_crew"]:
            out.append(entry("Gate Trip", None, 1002, ["HwOrbFabs"], [[SOLID, HELD, elsewhere(p), FREE_PLANET, NO_ORBITAL_FABBER_THERE, in_transit(ORBITAL_FABBERS, "<", 1)]],
                             task="OrbitalFabberMoveToPlanet"))
        if p["gate_any"]:   # the home gate, as soon as any gate stands. 2: as soon as the pad stands
            groups = [[count_all(GATES, ">=", 1), count(GATES, "<", 1), place("HwGate")]]
            if p["gate_any"] > 1:
                groups.append([FREE_PLANET, count(PADS, ">=", 1, False), count(GATES, "<", 1), place("HwGate")])
            out.append(entry("Gate Home", "HwGate", p["gate_pri"], ANY, groups, helpers=(0, p["gate_help"]), placement=rules(buffer=4)))
        if p["gate_homes"]:   # the army takes the nearest one, and waits beside the factories, which are 250 to 500 from the first
            out.append(entry("Gate Beside Works", "HwGate", 905, ANY, [
                [HERE, elsewhere(p), count_all(EXTRACTORS, ">=", p["gate_homes_mex"]), count(GATES, ">=", 1, False), count(GATES, "<", p["gate_homes"]), in_base(LAND_WORKS, ">=", 1),
                 in_base(GATES, "<", 1), place("HwGate")]], helpers=(0, p["gate_help"]), placement=rules("FromBaseCenter", buffer=4, near=(LAND_WORKS, 100), apart=(GATES, 200))))
        if p["gate_camp"]:   # one on the enemy's planet stands for 10 s at the median once it's finished, and the army waits 200 to 500 from the only one at home
            out.append(entry("Gate Camp", "HwGate", 906, ANY, [
                [HERE, elsewhere(p), count(HOME_ARMY, ">=", p["gate_camp"], False), count(GATES, ">=", 1, False), count(GATES, "<", p["gate_camps"] + 1), place("HwGate")]],
                             helpers=(0, p["gate_help"]), placement=rules(buffer=4, near=(HOME_ARMY, 50, p["gate_camp"] // 2), apart=(GATES, 100))))
        return out

    # --- defence and sight

    def from_orbit(self, types):
        """The test for a unit once seen leaves out units that come from space, so where the enemy lives on another planet it never passes. The other test
        reads what is remembered now."""
        p = self.p
        signs = [[seen(types)]]
        if p["umb_sky"]:
            signs.append([yes("EnemyOrbitalPresenceOnPlanet")] + ([count(EXTRACTORS, ">=", p["umb_mex"])] if p["umb_mex"] else []))
        return signs

    def flags(self):
        """The walls that say that the enemy lives on another planet, and the storage that marks a shared home"""
        p = self.p
        if not p["flag"]:
            return []
        out = []
        unmarked = [count_all(MARKS, "<", 1)] if p["flag_mark"] else []
        alone = [[yes("AloneOnPlanet")] + (unmarked if p["flag_won"] else [])]   # it passes too while the enemy lands again and again
        if p["flag_mex"]:   # one enemy fabber in a transport that hangs over water is an army there for good
            alone.append([count(EXTRACTORS, ">=", p["flag_mex"]), enemy_commander("<="), check("PlanetThreat", string0="EconomyProduction", compare0="<=", value0=0)]
                         + unmarked)
        if p["flag_won"]:   # both started here, and the enemy has been driven off
            alone.append([count_all(EXTRACTORS, ">=", p["flag_won"]), *self.ruling[1:], enemy_commander("<="),
                          check("PlanetThreat", string0="EconomyProduction", compare0="<=", value0=0)])
        if p["flag_mark"]:
            known = [enemy_commander(), check("PlanetThreat", string0="EconomyProduction", compare0=">=", value0=p["flag_mark"])]
            out.append(entry("Flag Mark", "HwMark", 1006, ANY, [
                [HERE, MANY_PLANETS, count_all(FLAGS, "<", 1), count_all(MARKS, "<", 1), *([count(EXTRACTORS, ">=", p["mark_mex"])] if p["mark_mex"] else []), sign, place("HwMark")]
                for sign in known], placement=rules(buffer=4)))
        out.append(entry("Flag", "HwFlag", 1005, ANY, [[HERE, MANY_PLANETS, *signs, count(FLAGS, "<", 1), place("HwFlag")] for signs in alone],
                         placement=rules(near=("Commander", 60))))
        if p["flag"] > 1:   # every base with a wall in it is a fort, so the others stand beside the first
            out.append(entry("Flag Spare", "HwFlag", 1005, ANY, [[HERE, count(FLAGS, ">=", 1), count(FLAGS, "<", p["flag"]), place("HwFlag")]],
                             placement=rules(near=(FLAGS, 25))))
        if p["com_power"]:   # below everything else. A Commander without work walks to the base with the most extractors
            out.append(entry("Flag Power", "HwPower", 4, COMMANDER, [[HOME_BASE, in_base(POWER, "<", p["com_power"]), place("HwPower")]]))
        return out

    def forts(self):
        """What stands round the Commander, and in the base that has the walls"""
        p = self.p
        out = []
        if p["umb_com"]:   # an orbital laser takes 50 s to kill a Commander, and two Umbrellas take 8 s to kill the laser
            out.append(entry("Umbrella Guard", "HwUmbrella", 902, ANY, [
                [HERE, *sign, count(UMBRELLAS, "<", p["umb_com"]), place("HwUmbrella")] for sign in self.from_orbit(BEAMS)], n=2, helpers=(1, 3), shared="hw-umb",
                             placement=rules(near=("Commander", 60), apart=(UMBRELLAS, 15))))
        if p["fort_umb"]:   # the numbers above are for the whole planet, and the towers of a home that the Commander has left count too
            early, grown = p["fort_umb_early"], [count_all(HEAVY_WORKS, ">=", 1, False)] if p["fort_umb_early"] else []
            steps = [(p["fort_mex"], early, [])] * bool(early) + [(p["fort_mex"], -(-p["fort_umb"] // 3), grown), (2 * p["fort_mex"], p["fort_umb"], grown)]
            out.append(entry("Fort Umbrella", "HwUmbrella", 905, ANY, [
                [HOME_BASE, *more, count_all(EXTRACTORS, ">=", mex), in_base(UMBRELLAS, "<", most), count(UMBRELLAS, "<", most + p["fort_umb"] // 2 + p["umb_wide"]), place("HwUmbrella")]
                for mex, most, more in steps], n=3, helpers=(1, 3), shared="hw-umb-fort",
                             placement=rules("FromBaseCenter", apart=(UMBRELLAS, 12))))
        if p["fort_gun"]:
            out.append(entry("Fort Gun", "HwSmallTower", 903, ANY, [
                [HOME_BASE, count_all(EXTRACTORS, ">=", p["fort_mex"]), in_base(GUNS, "<", p["fort_gun"]), place("HwSmallTower")]], n=2, helpers=(0, 2),
                             placement=rules("FromBaseCenter", apart=(GUNS, 25))))
        if p["fort_anti"]:   # one launcher stops one missile at a time
            hands = [HOME_BASE, RICH, count(FABBERS_2, ">=", 2, False)]
            out.append(entry("Fort Shield", "HwShield", p["anti_pri"], ADVANCED, [
                hands + [check("SystemThreat", string0="Nuke", compare0=">", value0=known), in_base(SHIELDS, "<", known + 1), place("HwShield")]
                for known in range(max(1, p["fort_match"]))] + [
                    hands + [count_all(EXTRACTORS, ">=", self.shield_mex(n)), in_base(SHIELDS, "<", n + 1), place("HwShield")]
                    for n in range(p["fort_anti"])], helpers=(2, 6), placement=rules("FromBaseCenter", buffer=1)))
        return out

    def shield_mex(self, n):
        """From how many extractors on another anti-nuke follows the first n"""
        first = self.p["guard_all"] or self.p["fort_mex"]
        return first + n * (self.p["anti_step"] or first)

    def fields(self):
        """What stands further out: over the other bases and the factories, and on a moon"""
        p = self.p
        out = []
        if p["anti_field"]:   # an anti-nuke reaches 300, and the enemy's missiles go to the extractors and power plants that none reaches
            out.append(entry("Shield Field", "HwShield", p["anti_pri"] - 2, ADVANCED, [
                [HERE, MANY_PLANETS, elsewhere(p), RICH, count(FABBERS_2, ">=", 2, False), count(SHIELDS, ">=", 1), count(SHIELDS, "<", n + 1), count_all(EXTRACTORS, ">=", self.shield_mex(n)),
                 place("HwShield")] for n in range(1, p["anti_field"] + 1)], helpers=(2, 6), placement=rules("FromBaseCenter", near=(ECONOMY, 60), apart=(SHIELDS, 200))))
        if p["umb_wide"]:   # nothing lands where an Umbrella is near, and those around the Commander cover a quarter of the planet. Three begun at once stand side by side
            out.append(entry("Umbrella Wide", "HwUmbrella", 903, BASIC + ADVANCED, [
                [HERE, MANY_PLANETS, elsewhere(p), count_all(EXTRACTORS, ">=", p["umb_wide_mex"]), in_base(UMBRELLAS, "<", 1), count(UMBRELLAS, "<", p["umb_wide"]), place("HwUmbrella")]],
                             helpers=(2, 4), placement=rules("FromBaseCenter", near=(ECONOMY, 60), apart=(UMBRELLAS, 200))))
        if p["umb_moon"]:   # two of them reach over all of a small moon
            out.append(entry("Umbrella Moon", "HwUmbrella", 986, BASIC + ADVANCED, [
                [AWAY, enemy_commander("<="), count(GATES, ">=", 1, False), count(UMBRELLAS, "<", p["umb_moon"]), place("HwUmbrella")]],
                             helpers=(1, 3), placement=rules("FromBaseCenter", apart=(UMBRELLAS, 200))))
        if p["moon_bombs"]:   # an enemy teleporter lives long where the holder of a moon has no bombers
            out.append(entry("Moon Air Works", "BasicAirFactory", 984, ANY, [
                [AWAY, enemy_commander("<="), count(GATES, ">=", 1, False), count(AIR_WORKS, "<", 1), count_all(EXTRACTORS, ">=", p["moon_bombs_mex"]), place("BasicAirFactory")]],
                             helpers=(1, 3), shared="hw-works", placement=rules(buffer=5)))
        if p["umb_rich"] and not p["umb_wide"]:   # a long game brings 20 lasers and a dozen Omegas, and the metal to stop them lies unused
            out.append(entry("Umbrella Rich", "HwUmbrella", 904, ANY, [
                [HERE, MANY_PLANETS, *spare(p), count(UMBRELLAS, "<", p["umb_rich"]), place("HwUmbrella")]], n=3, helpers=(1, 3),
                             shared="hw-umb-rich", placement=rules(near=("Commander", 90), apart=(UMBRELLAS, 14))))
        if p["umb"]:
            out.append(entry("Umbrella Field", "HwUmbrella", 846, ANY, [
                [*sign, ratio(UMBRELLAS, WORKS, "<", p["umb"]), count(UMBRELLAS, "<", p["umb_max"]), place("HwUmbrella")]
                for sign in self.from_orbit(ORBITAL_FLEET)], n=2,
                             helpers=(0, 2), shared="hw-umb", placement=rules(near=(WORKS + " | Commander", 70), apart=(UMBRELLAS, 45))))
        return out

    def shields(self):
        p = self.p
        out = []
        if p["anti"]:
            few = [count(SHIELDS, "<", p["anti"]), place("HwShield")]
            out.append(entry("Shield", "HwShield", 899, ADVANCED, [
                [RICH, seen(SILOS)] + few, [RICH, count(EXTRACTORS, ">=", p["anti_mex"]), NO_ENEMY_HERE] + few], helpers=(2, 6),
                             placement=rules(buffer=3)))
        many = p["anti_all"] or p["guard_all"]
        if many:   # an enemy launcher on another planet is never seen from here, but the threat of the whole system has it
            home = (self.calm_home if p["anti_all"] else [MANY_PLANETS]) + ([here(p)] if p["fort_anti"] else [])
            few = home + [HERE, RICH, count(FABBERS_2, ">=", 2, False), count(SHIELDS, "<", 1), place("HwShield")]
            reasons = [[check("SystemThreat", string0="Nuke", compare0=">", value0=0)] + few, [count_all(EXTRACTORS, ">=", many)] + few]
            for n in range(2, p["anti_n"] + 1):   # one launcher stops one missile at a time
                reasons.append(home + [HERE, RICH, count(SHIELDS, ">=", n - 1, False), count(SHIELDS, "<", n), count_all(EXTRACTORS, ">=", many + (n - 1) * (p["anti_step"] or many)), place("HwShield")])
            out.append(entry("Shield Quiet", "HwShield", p["anti_pri"], ADVANCED, reasons, helpers=(2, 6), shared="hw-shield-quiet",
                             placement=rules(near=("Commander", 90), buffer=3)))
            if p["anti_wide"]:   # a crowded home has no room beside the Commander, and one reaches 300
                out.append(entry("Shield Quiet Wide", "HwShield", p["anti_pri"] - 1, ADVANCED, reasons, helpers=(2, 6), shared="hw-shield-quiet",
                                 placement=rules(near=("Commander", 200), buffer=1)))
        return out

    def eyes_and_towers(self):
        p = self.p
        guard = [entry("Flak Guard", "HwFlakTower", 844, ANY, [[HERE, seen(BOMBERS), count(FLAK, "<", p["flak_com"]), place("HwFlakTower")]], n=2, helpers=(0, 2),
                       placement=rules(near=("Commander", 60), apart=(FLAK, 12)))] if p["flak_com"] else []
        return guard + [
            entry("Radar", "HwRadar", 800, BASIC + ADVANCED, [[count(RADARS, "<", 1), count(EXTRACTORS, ">=", 6), place("HwRadar")]], helpers=(0, 1),
                  placement=rules(buffer=2)),
            entry("Radar Field", "HwRadar", 500, BASIC + ADVANCED, [
                [count(EXTRACTORS, ">=", p["radar_mex"]), value("CurrentEnergyEfficiency", ">", 1), place("HwRadar")]], sort="FromBuilder",
                  placement=rules("FromBaseCenter", 2, apart=(RADARS, 190))),
            entry("Flak First", "HwFlakTower", 845, ANY, [[seen(RAIDERS_AIR), count(FLAK, "<", p["flak_n"]), place("HwFlakTower")]], helpers=(0, 1),
                  shared="hw-flak", placement=rules(near=(WORKS, 60), apart=(FLAK, 45))),
            entry("Flak Field", "HwFlakTower", 780, ANY, [[seen(RAIDERS_AIR), ratio(FLAK, EXTRACTORS, "<", p["flak"]), place("HwFlakTower")]], n=2,
                  shared="hw-flak", sort="FromBuilder", placement=rules("FromBaseCenter", near=(ECONOMY, 40), apart=(FLAK, 80))),
            entry("Gun Field", "HwSmallTower", p["tow_pri"], BASIC, [
                [count(EXTRACTORS, ">=", 6), ratio(GUNS, EXTRACTORS, "<", p["tower"]), place("HwSmallTower")]], sort="FromBuilder",
                  placement=rules("FromBasePerimeter", near=(EXTRACTORS, 40), apart=(GUNS, p["tower_gap"]))),
            entry("Umbrella", "HwUmbrella", 790, ANY, [
                [*sign, count(UMBRELLAS, "<", 4), place("HwUmbrella")] for sign in self.from_orbit(ORBITAL_FLEET)], helpers=(0, 2),
                  placement=rules(apart=(UMBRELLAS, 60))),
        ]

    def probes(self):
        """probe=3: debug entries that never pass. Each logs whether a fabber's base came up for it: without a footprint, with a small one, and with those of the engine's way"""
        if self.p["probe"] == 4:   # what keeps the bases from spreading
            return [entry("Probe Spots %s" % test, None, 3000, ["HwFabs"], [unmet(yes(test, value0=9200 + n))], task="BuilderAssist")
                    for n, test in enumerate(("UnableToExpand", "BaseHasEmptyMetalSpotForBasic", "AllMetalSpotsFull", "NoWhereToRun", "BaseHasEmptyEnergySpot", "AllEnergySpotsFull"))]
        if self.p["probe"] != 3:
            return []
        out = [entry("Probe Asked", None, 3000, ["HwFabs", "HwFabs2"], [unmet(yes("BaseThreatened", value0=9002))], task="BuilderAssist"),
               entry("Probe Wall", "HwFlag", 3000, ["HwFabs", "HwFabs2"], [unmet(yes("BaseThreatened", value0=9003))], placement=rules(buffer=1))][:2 if self.p["flag"] else 1]
        for n, buffer in enumerate((0, 1, 3)):
            for m, (kind, key, builders) in enumerate((("Tank", "HwVehicleWorks2", ["HwTankFab"]), ("Bot", "HwBotWorks2", ["HwBotFab"]), ("Air", "HwAirWorks2", ["HwAirFab"]), ("Engine", "HwEngine", ADVANCED))[:4 if self.p["halley"] else 3]):
                out += [entry("Probe Room %s%d" % (kind, buffer), key, 3000, builders, [unmet(yes("BaseThreatened", value0=9010 + 10 * n + m))], placement=rules(buffer=buffer)),
                        entry("Probe Place %s%d" % (kind, buffer), key, 3000, builders, [unmet(dict(place(key), value0=9110 + 10 * n + m))], placement=rules(buffer=buffer))]
        return out

    def lend_a_hand(self):
        p = self.p
        rich = [[metal_banked(0.75), energy_banked(p["lend_rich"])]] if p["lend_rich"] else []
        out = [entry("Lend a Hand", None, 5, ANY, [[energy_banked(p["lend"])]] + rich, n=-1, task="BuilderAssist")]   # it holds a fabber until the building stands
        if p["doom_lend"] and (p["halley"] or p["cata"]) or p["cata_push"]:
            engines = [[yes("PlanetCanBeUsedAsKineticWeapon"), no("HaveThrustToMovePlanet"), AWAY, elsewhere(p)]] if p["doom_lend"] else []
            out.append(entry("Lend a Hand Doom", None, 6, BASIC + ADVANCED, engines + [[yes("PlanetHasUseablePlanetWeapon"), count(CATALYSTS, ">=", 1)]], n=-1, task="BuilderAssist"))
        if p["lend_com"]:   # the Commander draws less energy for its metal than a fabber
            out.append(entry("Lend a Hand Commander", None, 6, COMMANDER, [[energy_banked(p["lend_com"])]], n=-1, task="BuilderAssist"))
        if p["adv_push"]:
            out.append(entry("Lend a Hand First Works", None, 7, BASIC, [[count(HEAVY_WORKS, "<", 1, False), count(HEAVY_WORKS, ">=", 1)]], n=-1, task="BuilderAssist"))
        if p["com_adv"]:   # its build arm is worth two to five fabbers, and it can't raise an advanced factory itself
            out.append(entry("Lend a Hand Heavy Works", None, p["com_adv"], COMMANDER, [
                [count(HEAVY_WORKS, "<", 1, False), count(HEAVY_WORKS, ">=", 1), count(WORKS, ">=", 3)]], n=-1, task="BuilderAssist"))
        return out
