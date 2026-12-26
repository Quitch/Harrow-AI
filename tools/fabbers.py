"""What the Commander and the fabbers build"""
from conditions import (
    ADVANCED_SPOT, AIR_WORKS, AIR_WORKS_2, ANCHORS, BEAMS, BOT_WORKS, CANNONS, DEEP_EXTRACTORS, ENEMY_HERE, EXTRACTORS, FABBERS, FABBERS_2, FERRIES, FLAK, FREE_BODY,
    FREE_PLANET, FULL_PLANET, GAS_GIANT, GATES, GUN_TOWERS, HEAVY_WORKS, HERE, HOME_ARMY, JIGS, LAND, LAND_WORKS, MANY_PLANETS, METAL_SPOT, NO_ENEMY_HERE, NO_FREE_PLANET,
    NO_LAND, NO_METAL_SPOT, NO_SEA, ONE_PLANET, ORBITAL_FABBERS, ORBITAL_FLEET, PADS, POWER, RADARS, RAIDERS_AIR, RICH, SAFE_PLANET, SEA, SEA_WORKS, SEA_WORKS_2, SHIELDS,
    SHIPS, SILOS, SOLID, TANK_WORKS, TANK_WORKS_2, UMBRELLAS, UNREACHED_SPOT, WALLS, WORKS, YARDS, awake, check, count, count_all, enemy_ratio, energy_banked, energy_below, enemy_commander, entry, grown_up,
    launch_site, metal_banked, no, place, pool, quiet, raiders_near, ratio, rules, sailing, saving, seen, spare, value, yes)

COMMANDER, BASIC, ADVANCED = ["HwCommander"], ["HwFabs"], ["HwFabs2"]
ANY = COMMANDER + BASIC + ADVANCED
ON_FOOT = ["HwLandFabs"]   # aircraft and ships can't use a teleporter
FACTORY = {"bot": "BasicBotFactory", "tank": "BasicVehicleFactory", "air": "BasicAirFactory", "sea": "BasicNavalFactory"}
WORKS_OF = {"bot": BOT_WORKS, "tank": TANK_WORKS, "air": AIR_WORKS}
# only a basic fabber of the right kind can raise an advanced factory, or an advanced one of its own kind
MASTERS = {"HwVehicleWorks2": ["HwTankFab", "HwTankFab2"], "HwAirWorks2": ["HwAirFab", "HwAirFab2"], "HwNavalWorks2": ["HwShipFab"]}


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
        self.ruling = [MANY_PLANETS, enemy_ratio("<", p["won"]), count(HOME_ARMY, ">=", p["won_army"], False)]

    def entries(self):
        """Order matters only between entries of the same priority"""
        parts = (self.opening, self.blue_opening, self.power, self.metal, self.works, self.late_works, self.sea_answer, self.wet_works,
                 self.diver_works, self.heavy_works, self.shore_works, self.won_works, self.swim_works, self.space, self.grid, self.shields, self.silos,
                 self.eyes_and_towers, self.lend_a_hand)
        return [e for part in parts for e in part()]

    # --- shapes that many entries share

    def with_room(self, groups):
        """Nothing but the army needs metal where there is no other planet, so more factories may stand there"""
        if not self.room_alone:
            return groups
        return groups + [[t for t in g if t is not self.room] + self.room_alone for g in groups if any(t is self.room for t in g)]

    def factory(self, kind, name, priority, groups, n=1, shared=None, buffer=None, near=None):
        groups = self.with_room(groups)
        if buffer is None:
            buffer = self.p["sea_buf"] if kind == "sea" else 5
        key = FACTORY[kind]
        if kind == "air" and self.p["blue"] and not name.startswith("Opening"):
            groups = [g + [count(WORKS, ">=", 1)] for g in groups]
        if kind == "sea":
            groups = [g + may for g in groups for may in sailing(self.p["lake"], self.p["lake_r"])]
        return entry(name, key, priority, ANY, [g + [place(key)] for g in groups], n=n, helpers=(0, 3), shared=shared,
                     placement=rules(buffer=buffer, near=near))

    def few(self, groups):
        """A quiet home needs no more land works than hold it"""
        p = self.p
        if not p["rest_fac"]:
            return groups
        reasons = [[test] for test in (*awake(p), count(WORKS, "<", p["rest_fac"]))] + ([spare(p)] if p["rest_bank"] else [])
        return [g + reason for g in groups for reason in reasons]

    def land_pair(self, name, priority, groups, **more):
        """A tank and a bot entry. groups(mix) gives the condition groups, and mix picks the kind that is short of its share."""
        return [self.factory(kind, name.format(kind.capitalize()), priority, self.few(groups(ratio(BOT_WORKS, TANK_WORKS, op, self.p["heavy"]))), **more)
                for kind, op in (("tank", ">"), ("bot", "<="))]

    def advanced(self, key, name, priority, groups, n=1, shared="hw-works2"):
        p = self.p   # no test knows the time, so the number of works stands in for it: a long game needs advanced units on any number of extractors
        ready = [[count(EXTRACTORS, ">=", p["adv_mex"])]] if p["adv_mex"] else [[]]
        if p["adv_one"]:
            ready = [[ONE_PLANET, count(EXTRACTORS, ">=", p["adv_one"])], [MANY_PLANETS] + ready[0]]
        if p["adv_all"]:   # one planet of several seldom has that many
            ready.append([MANY_PLANETS, count_all(EXTRACTORS, ">=", p["adv_all"]), count(EXTRACTORS, ">=", 12)])
        ready += [[count(WORKS, ">=", p["age"])]] if p["age"] else []
        if p["quiet_adv"]:
            ready.append(self.calm_home + [count(EXTRACTORS, ">=", p["quiet_adv"])])
        if p["poor"]:   # a planet with few metal spots never has that many extractors: this builder finds no free spot
            ready += [[NO_METAL_SPOT, count(EXTRACTORS, ">=", p["poor"]), count(WORKS, ">=", p["poor_fac"])], self.ruling]
        return entry(name, key, priority, MASTERS[key], [g + r + [place(key)] for g in groups for r in ready], n=n, helpers=(p["adv_lo"], 8), shared=shared,
                     placement=rules(buffer=5))

    # --- the opening

    def opening(self):
        p = self.p
        # on tight ground the first site with room round it can be a walk of 40 s away, so a site near the Commander comes first
        close = [self.factory(p["first"], "Opening Works Near %d" % gap, 1001 + gap, [[count(WORKS, "<", 1), LAND]], shared="hw-works-1", buffer=gap,
                              near=("Commander", p["open_near"])) for gap in (5, 2, 0)] if p["open_near"] else []
        # where one kind of land works has no room, the other can have some
        other = [self.factory({"tank": "bot", "bot": "tank"}[p["first"]], "Opening Works Other", 999, [[count(WORKS, "<", 1), LAND]], shared="hw-works-1")
                 ] if p["open_alt"] else []
        return close + [
            self.factory(p["first"], "Opening Works", 1000, [[count(WORKS, "<", 1), LAND]], shared="hw-works-1" if close or other else None)] + other + [
            self.factory("air", "Opening Works Air", 998 if other else 999, [[count(WORKS, "<", 1)] + dry for dry in self.sea_first()]),
            entry("Opening Mine", "BasicMetalExtractor", 990, ANY, [[count(EXTRACTORS, "<", p["open_mex"]), METAL_SPOT]], n=4, shared="hw-mine",
                  sort="FromBuilder", placement=rules("FromBaseCenter", self.p["mine_buf"])),
            entry("Opening Power", "HwPower", 980, ANY, [[count(POWER, "<", p["open_pw"]), place("HwPower")]], helpers=(0, 2), shared="hw-power",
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

    def beside_commander(self, entries):
        """The Commander looks for a site beside itself first: the strongest builder loses the most by walking"""
        if not self.p["com_near"]:
            return entries
        close = rules(near=("Commander", self.p["com_near"]))
        return [dict(e, name=e["name"] + " Beside", builders=COMMANDER, base_sort="FromBuilder", placement_rules=close) for e in entries
                if e["builders"] == ANY] + entries

    def power(self):
        p = self.p
        short = ratio(POWER, EXTRACTORS, "<", p["pw_cap"])
        low = value("CurrentEnergyEfficiency", "<", p["pw_em_eff"])
        return self.beside_commander([
            entry("Power Emergency", "HwPower", 940, ANY, [
                [low, energy_below(p["pw_em_st"]), short, place("HwPower")],
                [value("CurrentEnergyEfficiency", "<", 0.6), energy_below(0.05), place("HwPower")]], n=p["pw_em_n"], helpers=(0, 3), shared="hw-power",
                  placement=rules()),
            entry("Power Emergency 2", "HwPower2", 945, ADVANCED, [[energy_below(0.7), short, place("HwPower2")]], n=2, helpers=(2, 6),
                  shared="hw-power2", placement=rules()),
            entry("Power Balance", "HwPower", 941, ANY, [
                [metal_banked(p["bal_m"]), energy_below(p["bal_e"]), ratio(POWER, EXTRACTORS, "<", p["bal_cap"]), place("HwPower")]], n=p["bal_n"],
                  helpers=(0, 3), shared="hw-power-bal", placement=rules()),
            entry("Power Ahead", "HwPower", p["pw_pri"], ANY, [
                [ratio(POWER, EXTRACTORS, "<", p["pw_mex"]), energy_below(0.8), count(EXTRACTORS, ">=", 4), place("HwPower")]], helpers=(0, 2),
                  shared="hw-power", placement=rules()),
        ]) + [
            entry("Geothermal", "GeothermalPlant", 870, ANY, [[yes("CanFindEnergySpotToBuild"), count(EXTRACTORS, ">=", 6)]], n=2, helpers=(0, 2),
                  sort="FromBuilder", placement=rules("FromBaseCenter", self.p["mine_buf"])),
        ]

    def metal(self):
        p = self.p
        free = rules("FromBaseCenter", p["mine_buf"])
        calm = [raiders_near("<", p["calm_n"], p["calm"])] if p["calm"] else []   # fabbers die on the way to a base that raiders walk past
        # once the works stand, the Commander has little else to do. It can't carry out AreaBuild.
        rich = [entry("Deep Mine Commander", "AdvancedMetalExtractor", 872, COMMANDER, [
            [ADVANCED_SPOT, count(EXTRACTORS, ">=", p["deep_com"]), count(WORKS, ">=", p["dc_fac"]), metal_banked(p["dc_m"])]],
                      helpers=(0, p["dc_hi"]), sort="FromBuilder", placement=free)] if p["deep_com"] else []
        # AreaBuild holds a fabber for a round of many spots, and only a tank fabber can start the heavy works
        crews = (("Mine", ["HwBotFab", "HwAirFab", "HwShipFab"], True), ("Mine Tank", ["HwTankFab"], False)) if p["mine_tank"] else (("Mine", BASIC, True),)
        stay = [count(EXTRACTORS, "<", p["quiet_com_hi"])] if p["quiet_com_hi"] else []   # then it goes home, where its towers are
        if p["quiet_com"]:   # it stands still at a quiet home, with the strongest build arm that needs no factory
            rich.append(entry("Deep Mine Commander Quiet", "AdvancedMetalExtractor", 873, COMMANDER, [
                self.calm_home + [ADVANCED_SPOT, count(EXTRACTORS, ">=", p["quiet_com"]), metal_banked(0.3)] + stay], sort="FromBuilder", placement=free))
        more = []   # an entry's number holds for every planet together
        if p["quiet_mine"]:
            more.append(entry("Mine Quiet", "BasicMetalExtractor", 859 + p["mine_up"], BASIC, [self.calm_home + [METAL_SPOT]], n=p["quiet_mine"], sort=p["mine_sort"],
                              placement=free, task="AreaBuild" if p["mine_area"] else None))
        if p["far_mine"]:
            more.append(entry("Mine Far", "BasicMetalExtractor", 861 + p["mine_up"], BASIC, [[count("Commander", "<", 1), METAL_SPOT] + calm], n=p["far_mine"], sort=p["mine_sort"],
                              placement=free, task="AreaBuild" if p["mine_area"] else None))
        if p["deep_first"]:   # each pays for itself in two minutes, sooner than anything else that an advanced fabber can build
            more.append(entry("Deep Mine First", "AdvancedMetalExtractor", 944, ADVANCED, [[MANY_PLANETS, ADVANCED_SPOT, count_all(DEEP_EXTRACTORS, "<", p["deep_first"])]],
                              n=p["deep_first_n"], helpers=(0, p["deep_first_hi"]), sort="FromBuilder", placement=free, task="AreaBuild"))
        ranks = (("", 0, []),) + ((("Up", p["mine_up"], [MANY_PLANETS]),) if p["mine_up"] else ())   # one planet has fewer spots, and an army on it from the start
        return rich + more + [
            *[entry(" ".join(filter(None, (name, up))), "BasicMetalExtractor", 860 + rise, crew, [[METAL_SPOT] + calm + where], n=p["mine_n"], shared="hw-mine",
                    sort=p["mine_sort"], placement=free, task="AreaBuild" if p["mine_area"] and many else None)
              for name, crew, many in crews for up, rise, where in ranks],
            entry("Mine Commander", "BasicMetalExtractor", 850, COMMANDER, [[METAL_SPOT, count(EXTRACTORS, "<", p["com_mine"])]], sort="FromBuilder",
                  placement=free),
            entry("Mine Veteran", "BasicMetalExtractor", 700, ADVANCED, [[METAL_SPOT]], shared="hw-mine", sort="FromBuilder", placement=free),
            entry("Deep Mine", "AdvancedMetalExtractor", 900, ADVANCED, [[ADVANCED_SPOT, count(HEAVY_WORKS, ">=", 1)]], n=p["deep_n"],
                  helpers=(0, p["deep_hi"]), sort="FromBuilder", placement=free, task="AreaBuild"),
        ]

    def grid(self):
        """Power that follows storage: an advanced extractor pays as much as two basic ones, so the extractor count says too little"""
        p = self.p
        if not p["grid"]:
            return []
        grown = count(HEAVY_WORKS, ">=", 1, False)
        # gates shut down when energy runs short, and planets with few extractors get no advanced factory for a long time
        alone = [[MANY_PLANETS, count(WORKS, ">=", 4), energy_below(0.6 * p["grid_e"]), metal_banked(0.05), place("HwPower")]] if p["grid_any"] else []
        return [
            entry("Grid Heavy", "HwPower2", 902, ADVANCED, [[grown, energy_below(p["grid_e"]), metal_banked(0.05), place("HwPower2")]], n=p["grid"],
                  helpers=(1, 8), shared="hw-grid2", placement=rules()),
            entry("Grid", "HwPower", 942, ANY, [[grown, energy_below(0.6 * p["grid_e"]), metal_banked(0.25), place("HwPower")]] + alone, n=1 + p["grid"],
                  helpers=(0, 2), shared="hw-grid", placement=rules()),
        ]

    # --- factories: one for every so many extractors, sooner when metal is banked

    def works(self):
        p = self.p
        second = {"bot": "tank", "tank": "bot", "air": "tank"}[p["first"]]
        few_air = [ratio(AIR_WORKS, SEA_WORKS, "<", 1.0 / p["blue"])] if p["blue"] else []
        return [
            self.factory("air", "Air Works", 830, [[count(AIR_WORKS, "<", 1), count(WORKS, ">=", 1), count(EXTRACTORS, ">=", 4)]], shared="hw-works"),
            self.factory(second, "Second Works", 825, [[count(WORKS_OF[second], "<", 1), LAND, count(EXTRACTORS, ">=", 6)]], shared="hw-works"),
            *self.land_pair("{} Works", 868, lambda mix: [[self.room, self.cap, LAND, mix]], shared="hw-works"),
            *self.land_pair("{} Works Bank", 869, lambda mix: [self.bank + [self.cap, LAND, mix, self.hot]], n=p["bank_n"], shared="hw-works-bank"),
            self.factory("air", "Air Works More", 815, (self.few if p["rest_air"] else list)([
                [self.room, self.cap, LAND, ratio(AIR_WORKS, WORKS, "<", p["air_more"])], [self.room, self.cap, NO_LAND] + few_air]), shared="hw-works"),
            self.factory("sea", "Sea Works", 818, [
                [SEA, NO_LAND, count(SEA_WORKS, "<", 4), self.room, count(AIR_WORKS, ">=", 1)], [SEA, seen(SHIPS), count(SEA_WORKS, "<", 2)]],
                         shared="hw-works"),
        ]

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
        return [self.factory("sea", "Sea Answer", 870, [
            [SEA, seen(SHIPS), self.sea_need(), count(EXTRACTORS, ">=", 7), count(SEA_WORKS, "<", p["sea_max"]), ratio(SEA_WORKS, WORKS, "<", p["sea_share"])]],
                             n=p["sea_n"], shared="hw-works-sea")]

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
        started = count(TANK_WORKS_2, ">=", 1, False)
        works = [
            self.advanced("HwVehicleWorks2", "Heavy Works", 865, [[RICH, LAND, count(TANK_WORKS_2, "<", 1), count(TANK_WORKS, ">=", 1)]]),
            self.advanced("HwVehicleWorks2", "Heavy Works More", 835, [
                [RICH, LAND, count(TANK_WORKS_2, "<", p["adv_fac"]), started, count(FABBERS_2, ">=", 2), metal_banked(p["adv_metal"])]]),
            self.advanced("HwAirWorks2", "High Works", 864, [
                [RICH, NO_LAND, count(AIR_WORKS_2, "<", 2), count(AIR_WORKS, ">=", 2)],
                [RICH, count(LAND_WORKS, "<", p["fall"]), count(HEAVY_WORKS, "<", 1), count(AIR_WORKS, ">=", 2)]]),
            self.advanced("HwNavalWorks2", "Deep Works", 866, [
                [RICH, NO_LAND, SEA, count(SEA_WORKS_2, "<", 1), count(SEA_WORKS, ">=", 1)],
                [RICH, SEA, seen(SHIPS), self.sea_need(), count(SEA_WORKS_2, "<", 2), count(SEA_WORKS, ">=", 1)]]),
        ]
        if p["quiet_heavy"]:   # above the extractors: the advanced ones wait for this factory
            works.append(entry("Heavy Works Quiet", "HwVehicleWorks2", p["quiet_heavy_pri"], MASTERS["HwVehicleWorks2"], [
                self.calm_home + [LAND, count(TANK_WORKS_2, "<", 1), count(TANK_WORKS, ">=", 1), count(EXTRACTORS, ">=", p["quiet_heavy"]), place("HwVehicleWorks2")]],
                               helpers=(2, 8), shared="hw-works2", placement=rules(buffer=5)))
        if p["sink"]:   # a flood of metal buys heavier works
            works.append(self.advanced("HwVehicleWorks2", "Sink Heavy Works", 903, [
                [RICH, LAND, metal_banked(p["sink_m"]), energy_banked(0.3), started, count(TANK_WORKS_2, "<", p["sink_adv"])]], n=p["sink"],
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
        if p["quiet_cannon"]:
            banked = self.calm_home + [RICH, *spare(p), count(CANNONS, "<", p["cannon_rich"]), place("HwCannon")]
            out.append(entry("Cannon Quiet", "HwCannon", p["cannon_pri"], ADVANCED, [
                self.calm_home + [RICH, count_all(EXTRACTORS, ">=", p["cannon_all"]), count(CANNONS, "<", p["quiet_cannon"]), *saving(p), *grown_up(p), place("HwCannon")]] + (
                    [banked] if p["cannon_rich"] else []), helpers=(2, 6), placement=rules(buffer=4)))
            if p["cannon_crews"]:   # more at once from banked metal
                out.append(entry("Cannon Crews", "HwCannon", p["cannon_pri"], ADVANCED, [banked], n=p["cannon_crews"], helpers=(1, 6), placement=rules(buffer=4)))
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
        fed = [[count("Commander", "<", 1)], [count(EXTRACTORS, ">=", p["gate_mex"])]] if p["gate_mex"] else [[]]   # at home, income comes first
        if p["gas"]:   # nothing can go through a gate to a gas giant, and an orbital fabber's trip there counts as presence on another planet
            fed = [f + [count_all(ORBITAL_FABBERS, "<", 1, True)] for f in fed]
        return [
            self.pad(),
            entry("Gate", "HwGate", 872, ANY, [f + [yes("PresenceOnOtherPlanet"), count(GATES, "<", 1), place("HwGate")] for f in fed], helpers=(0, 3),
                  placement=rules(buffer=4)),
            entry("Step Through", None, 995, ON_FOOT, [
                [yes("PlanetWithoutFabberWithTeleporter"), count(GATES, ">=", 1, False), count(FABBERS, ">=", 4)]], n=2, task="TeleportFabberToPlanet"),
            *self.gates(), *self.ferries(), *self.flight(), *self.gas(), *self.raid(), *self.yard(), *self.engines(),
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
        # a land fabber on its way counts as presence, and then a raid finds no planet to go to
        alone = [count_all(ORBITAL_FABBERS, "<", 1)] if p["raid"] else []
        ready = [count(FABBERS, ">=", p["ferry_fab"]), pool(FERRIES, ">=", 1)] + alone
        crew = ["HwTankFab"] if p["ferry_tank"] else ON_FOOT   # one fabber goes to each planet, and a tank fabber raises a teleporter in 91 s, a bot in 143
        out = [entry("Ferry", None, 1000, crew, [[FREE_PLANET] + ready + ([count_all(EXTRACTORS, ">=", p["ferry_safe"])] if p["ferry_safe"] else [])], n=p["ferry"],
                     task="TransportToPlanet")]
        if p["ferry_safe"]:   # a planet that the enemy holds takes 40 to 50 of them in a game, and each lives for seconds
            out.append(entry("Ferry Safe", None, 1000, crew, [[SAFE_PLANET] + ready], n=p["ferry"], task="TransportToSafePlanet"))
        if p["ferry_2"]:   # it raises the gate there six times as fast as a basic one, before the planet's owner finds it
            out.append(entry("Ferry Heavy", None, 1001, ["HwLandFabs2"], [[FREE_PLANET, count(FABBERS_2, ">=", p["ferry_2"]), pool(FERRIES, ">=", 1)]],
                             task="TransportToPlanet"))
        return out

    def gas(self):
        """A gas giant has no ground and no metal spots. A Jig there pays 30 metal and 3750 energy a second for 4000 metal, and only an orbital fabber
        can build one. The trip's task picks any body that nothing of ours holds, so on another kind of planet the fabber raises the gate."""
        p = self.p
        if not p["gas"]:
            return []
        crew = ["HwOrbFabs"]
        guard = [entry("Anchor", "HwAnchor", 950, crew, [
            [GAS_GIANT, count(JIGS, ">=", 1), ratio(ANCHORS, JIGS, "<", p["gas_guard"]), place("HwAnchor")]],
                       placement=rules(buffer=2))] if p["gas_guard"] else []
        return guard + [
            entry("Jig", "HwJig", 940, crew, [[GAS_GIANT, count(JIGS, "<", p["gas"]), place("HwJig")]], placement=rules(buffer=2)),
            self.orbit_gate(),
            entry("Orbit Trip", None, 900, crew, [[SOLID, FREE_BODY] + may for may in (
                [[count(ORBITAL_FABBERS, ">=", 2)], [enemy_ratio(">=", p["quiet"])]] + ([[count(EXTRACTORS, "<", p["yard_mex"])]] if p["gas_any"] else [])
                + ([[SAFE_PLANET, count("Commander", ">=", 1)], [SAFE_PLANET, count(GATES, ">=", 1, False)]] if p["orb_lead"] else [])
                if p["yard"] else [[]])], task="OrbitalFabberMoveToSafePlanet"),
        ]

    def raid(self):
        """A land fabber dies before it has raised a gate among the enemy's army: 95 seconds of work. An orbital one needs 22, out of the army's reach."""
        p = self.p
        if not p["raid"]:
            return []
        ready = [count(EXTRACTORS, ">=", p["raid_mex"])] + ([count(HOME_ARMY, ">=", p["raid_army"], False)] if p["raid_army"] else [])
        return ([] if p["gas"] else [self.orbit_gate()]) + [
            entry("Raid Gate Home", "HwGate", p["gate_pri"], ANY, [[FREE_PLANET, count(PADS, ">=", 1, False), count(GATES, "<", 1), *ready, place("HwGate")]],
                  helpers=(0, 4), placement=rules(buffer=4)),
            entry("Raid", None, 905, ["HwOrbFabs"], [[SOLID, FREE_PLANET, count(GATES, ">=", 1, False)]], n=p["raid"], task="OrbitalFabberMoveToPlanet"),
        ]

    def yard(self):
        """An orbital factory at a quiet home, and an orbital fabber that goes ahead of its lasers: units fly only to a planet that asks for them, and only
        a planet with a base of ours asks. The trip founds one before the fabber is there."""
        p = self.p
        if not p["yard"]:
            return []
        crew = ["HwOrbFabs"]
        yards = [self.calm_home + [count(YARDS, "<", p["yard"]), count(EXTRACTORS, ">=", p["yard_mex"]), *saving(p), place("HwOrbitYard")]]
        if p["halley_home"]:   # a home that engines can move wins without lasers
            yards[0].append(no("PlanetCanBeUsedAsKineticWeapon"))
        if p["yard_max"]:   # each takes 60 metal and 2000 energy a second
            yards.append(self.calm_home + [count(YARDS, ">=", 1, False), count(YARDS, "<", p["yard_max"]), metal_banked(p["yard_bank"]), energy_banked(0.3),
                                           place("HwOrbitYard")])
        more = [entry("Pad Second", "OrbitalLauncher", 903, ANY, [
            self.calm_home + [count(PADS, ">=", 1, False), count(PADS, "<", p["pads"]), metal_banked(p["yard_bank"]), place("OrbitalLauncher")]
            + ([count_all(EXTRACTORS, ">=", p["pads_mex"])] if p["pads_mex"] else [])],   # one costs as much as 16 extractors
                      helpers=(0, 4), placement=rules(buffer=4))] if p["pads"] else []
        return more + [
            entry("Orbit Yard", "HwOrbitYard", 1000, crew, yards, helpers=(1, 4), placement=rules(buffer=4, threat=False)),
            entry("Vanguard Trip", None, 1003, crew, [[SOLID, FREE_PLANET, count(BEAMS, ">=", p["laser_go"], False)]], task="OrbitalFabberMoveToPlanet"),
            entry("Orbit Assist", None, 5, crew, [[count(YARDS, ">=", 1)]], n=-1, task="BuilderAssist"),
        ]

    @staticmethod
    def orbit_gate():
        return entry("Orbit Gate", "HwGate", 1007, ["HwOrbFabs"], [[SOLID, count("Commander", "<", 1), count(GATES, "<", 1), place("HwGate")]],
                     placement=rules(buffer=4))

    def pad(self):
        p = self.p
        first = [FREE_PLANET, count(PADS, "<", 1)]
        groups = [
            first + [NO_ENEMY_HERE, count(EXTRACTORS, ">=", 12), count(WORKS, ">=", 4), place("OrbitalLauncher")],
            first + [count(EXTRACTORS, ">=", p["pad_mex"]), count(WORKS, ">=", p["pad_fac"]), place("OrbitalLauncher")]]
        if p["pad_soon"]:
            groups.append(first + [count(EXTRACTORS, ">=", p["pad_soon"]), count(WORKS, ">=", p["pad_sf"]), place("OrbitalLauncher")])
        if p["crowd"]:   # no metal spot is left at home: 1 this builder finds none, 2 the engine says so
            full = FULL_PLANET if p["crowd"] > 1 else NO_METAL_SPOT
            groups.append(first + [count(EXTRACTORS, ">=", 6), count(WORKS, ">=", p["crowd_fac"]), full, place("OrbitalLauncher")])
        if p["gas"]:   # with no planet left to take, a free body is a gas giant
            groups.append([FREE_BODY, NO_FREE_PLANET, count(PADS, "<", 1), count(EXTRACTORS, ">=", p["gas_mex"]), count(WORKS, ">=", p["gas_fac"]),
                           place("OrbitalLauncher")])
        if p["pad_back"]:   # once every planet is held, only the enemy in orbit brings a lost pad back: no other works makes orbital fighters
            groups.append([MANY_PLANETS, yes("EnemyOrbitalPresenceOnPlanet"), HERE, count(PADS, "<", 1), count(WORKS, ">=", p["pad_sf"]),
                           place("OrbitalLauncher")])
        return entry("Pad", "OrbitalLauncher", p["pad_pri"], ANY, groups, helpers=(0, 4), placement=rules(buffer=4))

    def gates(self):
        p = self.p
        out = []
        if p["gate_first"]:   # the army can't follow before there is one, and the enemy finds a new base within minutes
            out.append(entry("Gate First", "HwGate", 1006, ANY, [[count("Commander", "<", 1), count(GATES, "<", 1), place("HwGate")]], helpers=(0, p["gate_help"] - 1),
                             placement=rules(buffer=4)))
        if p["gate_two"]:   # a gate links to one other at a time, so the armies of two planets can't both come here through one
            out.append(entry("Gate Second", "HwGate", 868, ANY, [
                [value("PlanetCount", ">=", 3), count_all(GATES, ">=", 3), count(GATES, ">=", 1, False), count(GATES, "<", 2), count(WORKS, ">=", 4), place("HwGate")]],
                             helpers=(0, 4), placement=rules(buffer=4)))
        if p["gate_any"]:   # the home gate, as soon as any gate stands. 2: as soon as the pad stands
            groups = [[count_all(GATES, ">=", 1), count(GATES, "<", 1), place("HwGate")]]
            if p["gate_any"] > 1:
                groups.append([FREE_PLANET, count(PADS, ">=", 1, False), count(GATES, "<", 1), place("HwGate")])
            out.append(entry("Gate Home", "HwGate", p["gate_pri"], ANY, groups, helpers=(0, p["gate_help"]), placement=rules(buffer=4)))
        return out

    # --- defence and sight

    def from_orbit(self, types):
        """The test for a unit once seen leaves out units that come from space, so where the enemy lives on another planet it never passes. The other test
        reads what is remembered now."""
        p = self.p
        signs = [[seen(types)]]
        if p["umb_sky"]:
            signs.append([yes("EnemyOrbitalPresenceOnPlanet")] + ([count(EXTRACTORS, ">=", p["umb_mex"])] if p["umb_mex"] else []))
        if p["umb_pre"]:   # before the first of them comes
            signs.append([MANY_PLANETS, HERE, count(EXTRACTORS, ">=", p["umb_pre"]), count(UMBRELLAS, "<", 2)])
        return signs

    def shields(self):
        p = self.p
        out = []
        if p["umb_com"]:   # an orbital laser takes 50 s to kill a Commander, and two Umbrellas take 8 s to kill the laser
            out.append(entry("Umbrella Guard", "HwUmbrella", 902, ANY, [
                [HERE, *sign, count(UMBRELLAS, "<", p["umb_com"] + p["umb_net"]), place("HwUmbrella")] for sign in self.from_orbit(BEAMS)], n=2, helpers=(1, 3), shared="hw-umb",
                             placement=rules(near=("Commander", 60), apart=(UMBRELLAS, 15))))
        if p["umb_wall"]:   # five lasers kill a Commander in 5 s. Each costs as much as eight Umbrellas
            out.append(entry("Umbrella Wall", "HwUmbrella", 903, ANY, [
                [HERE, MANY_PLANETS, *sign, count(UMBRELLAS, "<", p["umb_wall"]), ratio(UMBRELLAS, EXTRACTORS, "<", p["umb_wall_r"]), place("HwUmbrella")]
                for sign in self.from_orbit(BEAMS)], n=2, helpers=(1, 3), shared="hw-umb", placement=rules(near=("Commander", 90), apart=(UMBRELLAS, 14))))
        if p["umb_rich"]:   # a long game brings 20 lasers and a dozen Omegas, and the metal to stop them lies unused
            out.append(entry("Umbrella Rich", "HwUmbrella", 904, ANY, [
                [HERE, MANY_PLANETS, *spare(p), count(UMBRELLAS, "<", p["umb_rich"]), place("HwUmbrella")]], n=3, helpers=(1, 3),
                             shared="hw-umb-rich", placement=rules(near=("Commander", 90), apart=(UMBRELLAS, 14))))
        if p["umb_net"]:   # an orbital fabber raises a teleporter in 22 s, and an Umbrella kills one in a second or two from 200 away
            out.append(entry("Umbrella Net", "HwUmbrella", p["umb_net_pri"], ANY, [
                self.calm_home + [HERE, count(EXTRACTORS, ">=", p["umb_net_mex"]), count(UMBRELLAS, "<", p["umb_net"]), place("HwUmbrella")]], n=p["umb_net_n"],
                             helpers=(1, 3), sort="FromBuilder", placement=rules("FromBaseCenter", near=(EXTRACTORS, 50), apart=(UMBRELLAS, p["umb_gap"]))))
        if p["fort"]:   # the enemy's army comes to a quiet home by teleporter, and only the Commander's death loses the game
            out.append(entry("Fort", "HwGunTower", p["fort_pri"], BASIC, [
                self.calm_home + [HERE, count(EXTRACTORS, ">=", p["fort_mex"]), count(GUN_TOWERS, "<", p["fort"]), place("HwGunTower")]], n=2, helpers=(1, 3),
                             placement=rules(near=("Commander", 60), apart=(GUN_TOWERS, 12))))
        if p["umb"]:
            out.append(entry("Umbrella Field", "HwUmbrella", 846, ANY, [
                [*sign, ratio(UMBRELLAS, WORKS, "<", p["umb"]), count(UMBRELLAS, "<", p["umb_max"]), place("HwUmbrella")]
                for sign in self.from_orbit(ORBITAL_FLEET)], n=2,
                             helpers=(0, 2), shared="hw-umb", placement=rules(near=(WORKS + " | Commander", 70), apart=(UMBRELLAS, 45))))
        if p["anti"]:
            few = [count(SHIELDS, "<", p["anti"]), place("HwShield")]
            out.append(entry("Shield", "HwShield", 899, ADVANCED, [
                [RICH, seen(SILOS)] + few, [RICH, count(EXTRACTORS, ">=", p["anti_mex"]), NO_ENEMY_HERE] + few], helpers=(2, 6),
                             placement=rules(buffer=3)))
        if p["anti_all"]:   # an enemy launcher on another planet is never seen from here, but the threat of the whole system has it
            few = self.calm_home + [HERE, RICH, count(FABBERS_2, ">=", 2, False), count(SHIELDS, "<", 1), place("HwShield")]
            reasons = [[check("SystemThreat", string0="Nuke", compare0=">", value0=0)] + few, [count_all(EXTRACTORS, ">=", p["anti_all"])] + few]
            if p["anti_n"] > 1:   # one launcher stops one missile at a time
                reasons.append(self.calm_home + [HERE, RICH, count(SHIELDS, ">=", 1, False), count(SHIELDS, "<", p["anti_n"]),
                                                 count_all(EXTRACTORS, ">=", 2 * p["anti_all"]), place("HwShield")])
            out.append(entry("Shield Quiet", "HwShield", p["anti_pri"], ADVANCED, reasons, helpers=(2, 6), shared="hw-shield-quiet",
                             placement=rules(near=("Commander", 90), buffer=3)))
            if p["anti_wide"]:   # a crowded home has no room beside the Commander, and one reaches 300
                out.append(entry("Shield Quiet Wide", "HwShield", p["anti_pri"] - 1, ADVANCED, reasons, helpers=(2, 6), shared="hw-shield-quiet",
                                 placement=rules(near=("Commander", 200), buffer=1)))
        return out

    def silos(self):
        """One missile does a third of its damage to a Commander, so only two at once kill it"""
        p = self.p
        if not p["nuke"]:
            return []
        ready = self.calm_home + [RICH, count_all(EXTRACTORS, ">=", p["nuke_mex"]), count(FABBERS_2, ">=", p["nuke_hands"], False),
                                  count(SILOS, "<", p["nuke"]), metal_banked(p["nuke_bank"]), place("HwSilo")]
        return [entry("Silo", "HwSilo", p["nuke_pri"], ADVANCED, [ready], n=p["nuke"], helpers=(2, 8), placement=rules(buffer=4))]

    def engines(self):
        """Planet engines. With enough of them on a planet, the AI flies it into the one where the enemy's Commander and economy are worth most, and waits only
        while its own Commander is on either. On a third planet an advanced factory makes the crew. At home the crew is there, and the Commander leaves."""
        p = self.p
        if not (p["halley"] or p["halley_home"] or p["cata"]):
            return []
        out = [entry("Flag", "HwWall", 866, ANY, [self.calm_home + [HERE, count_all(WALLS, "<", 1, True), place("HwWall")]], placement=rules(buffer=1))]
        crew = {"helpers": (4, 30), "placement": rules(buffer=3)}
        sites = []
        if p["halley"]:
            away = [site + [count("Commander", "<", 1), count_all(WALLS, ">=", 1), count_all(EXTRACTORS, ">=", p["halley"])] for site in launch_site()]
            sites += away
            out += [entry("Engine Works " + kind, key, p["halley_pri"], builders, [r + [count(HEAVY_WORKS, "<", 1), place(key)] for r in away], shared="hw-engine-works", **crew)
                    for kind, key, builders in (("Tank", "HwVehicleWorks2", ["HwTankFab"]), ("Bot", "HwBotWorks2", ["HwBotFab"]))]
        if p["halley_home"]:   # a planet that flies where the enemy's Commander isn't costs a home for nothing
            aim = [check("SystemThreat", string0="Commander", compare0=">", value0=0)] if p["halley_see"] else []
            sites += [site + aim + self.calm_home + [HERE, yes("PresenceOnOtherPlanet"), count(EXTRACTORS, ">=", p["halley_home"]), count(FABBERS_2, ">=", 2, False)]
                      for site in launch_site()]
            if p["halley_works"]:
                out.append(entry("Engine Works Home", "HwVehicleWorks2", 1002, ["HwTankFab", "HwTankFab2"], [
                    site + self.calm_home + [HERE, count(HEAVY_WORKS, "<", 1), count(EXTRACTORS, ">=", p["halley_works"]), place("HwVehicleWorks2")] for site in launch_site()],
                                 helpers=(4, 12), placement=rules(buffer=5)))
            out.append(entry("Flight Before Launch", None, 1021, COMMANDER, [
                [yes("HaveThrustToMovePlanet"), yes("WantCommanderOffPlanetByTeleporter"), count(GATES, ">=", 1, False)]], task="TeleportFabberToPlanet"))
        if sites:
            out.append(entry("Engine", "HwEngine", p["halley_pri"], ADVANCED, [r + [place("HwEngine")] for r in sites], n=p["halley_n"], **crew))
        if p["halley_send"]:
            out.append(entry("Engine Crew Out", None, 1003, ["HwLandFabs2"], [
                self.calm_home + [HERE, count(GATES, ">=", 1, False), count_all(GATES, ">=", 2), count_all(EXTRACTORS, ">=", p["halley"]),
                                  count(FABBERS_2, ">=", p["halley_send"])]], n=2, task="TeleportFabberToPlanet"))
        if p["cata"]:
            out.append(entry("Catalyst", "ControlModule", p["halley_pri"] - 1, ADVANCED, [
                [yes("PlanetHasUseablePlanetWeapon"), yes("CanFindControlPointToBuild"), enemy_commander("<="), count_all(WALLS, ">=", 1),
                 count_all(EXTRACTORS, ">=", p["cata"])]], helpers=(4, 30)))
        return out

    def eyes_and_towers(self):
        p = self.p
        return [
            entry("Radar", "HwRadar", 800, BASIC + ADVANCED, [[count(RADARS, "<", 1), count(EXTRACTORS, ">=", 6), place("HwRadar")]], helpers=(0, 1),
                  placement=rules(buffer=2)),
            entry("Radar Field", "HwRadar", 500, BASIC + ADVANCED, [
                [count(EXTRACTORS, ">=", p["radar_mex"]), value("CurrentEnergyEfficiency", ">", 1), place("HwRadar")]], sort="FromBuilder",
                  placement=rules("FromBaseCenter", 2, apart=(RADARS, 190))),
            entry("Flak First", "HwFlakTower", 845, ANY, [[seen(RAIDERS_AIR), count(FLAK, "<", p["flak_n"]), place("HwFlakTower")]], helpers=(0, 1),
                  shared="hw-flak", placement=rules(near=(WORKS, 60), apart=(FLAK, 45))),
            entry("Flak Field", "HwFlakTower", 780, ANY, [[seen(RAIDERS_AIR), ratio(FLAK, EXTRACTORS, "<", p["flak"]), place("HwFlakTower")]], n=2,
                  shared="hw-flak", sort="FromBuilder", placement=rules("FromBaseCenter", near=("Structure & Economy", 40), apart=(FLAK, 80))),
            entry("Gun Field", "HwSmallTower", p["tow_pri"], BASIC, [
                [count(EXTRACTORS, ">=", 6), ratio("Structure & SurfaceDefense", EXTRACTORS, "<", p["tower"]), place("HwSmallTower")]], sort="FromBuilder",
                  placement=rules("FromBasePerimeter", near=(EXTRACTORS, 40), apart=("Structure & SurfaceDefense", p["tower_gap"]))),
            entry("Umbrella", "HwUmbrella", 790, ANY, [
                [*sign, count(UMBRELLAS, "<", 4), place("HwUmbrella")] for sign in self.from_orbit(ORBITAL_FLEET)], helpers=(0, 2),
                  placement=rules(apart=(UMBRELLAS, 60))),
        ]

    def lend_a_hand(self):
        p = self.p
        out = [entry("Lend a Hand", None, 5, ANY, [[energy_banked(p["lend"])]], n=p["lend_n"] or -1, task="BuilderAssist")]   # it holds a fabber until the building stands
        if p["lend_com"]:   # the Commander draws less energy for its metal than a fabber
            out.append(entry("Lend a Hand Commander", None, 6, COMMANDER, [[energy_banked(p["lend_com"])]], n=-1, task="BuilderAssist"))
        return out
