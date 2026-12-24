"""What the Commander and the fabbers build"""
from conditions import (
    ADVANCED_SPOT, AIR_WORKS, AIR_WORKS_2, BEAMS, BOT_WORKS, BUILDERS, CANNONS, ENEMY_HERE, EXTRACTORS, FABBERS, FABBERS_2, FERRIES, FLAK, FREE_PLANET, FULL_PLANET,
    GATES, HEAVY_WORKS, HERE, HOME_ARMY, LAND, LAND_WORKS, MANY_PLANETS, METAL_SPOT, NO_ENEMY_HERE, NO_LAND, NO_METAL_SPOT, NO_SEA, ONE_PLANET, ORBITAL_FABBERS, ORBITAL_FLEET, PADS,
    POWER, RADARS, RAIDERS_AIR, RICH, SEA, SEA_WORKS, SEA_WORKS_2, SHIELDS, SHIPS, SILOS, TANK_WORKS, TANK_WORKS_2, UMBRELLAS, UNREACHED_SPOT,
    WORKS, YARDS, count, count_all, enemy_ratio, energy_banked, energy_below, entry, in_transit, metal_banked, place, pool, raiders_near,
    ratio, rules, sailing, seen, value, yard_wanted, yes)

COMMANDER, BASIC, ADVANCED, ORBITAL = ["HwCommander"], ["HwFabs"], ["HwFabs2"], ["HwOrbitalFab"]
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
        self.ruling = [MANY_PLANETS, enemy_ratio("<", p["won"]), count(HOME_ARMY, ">=", p["won_army"], False)]

    def entries(self):
        """Order matters only between entries of the same priority"""
        parts = (self.opening, self.blue_opening, self.power, self.metal, self.works, self.cramped_works, self.late_works, self.sea_answer, self.wet_works,
                 self.diver_works, self.heavy_works, self.shore_works, self.won_works, self.swim_works, self.space, self.orbit, self.grid, self.shields,
                 self.eyes_and_towers, self.lend_a_hand, self.silos)
        return [e for part in parts for e in part()]

    # --- shapes that many entries share

    def with_room(self, groups):
        """Nothing but the army needs metal where there is no other planet, so more factories may stand there"""
        if not self.room_alone:
            return groups
        return groups + [[t for t in g if t is not self.room] + self.room_alone for g in groups if any(t is self.room for t in g)]

    def factory(self, kind, name, priority, groups, n=1, shared=None, buffer=None):
        groups = self.with_room(groups)
        if buffer is None:
            buffer = self.p["sea_buf"] if kind == "sea" else 5
        key = FACTORY[kind]
        if kind == "air" and self.p["blue"] and not name.startswith("Opening"):
            groups = [g + [count(WORKS, ">=", 1)] for g in groups]
        if kind == "sea":
            groups = [g + may for g in groups for may in sailing(self.p["lake"], self.p["lake_r"])]
        return entry(name, key, priority, ANY, [g + [place(key)] for g in groups], n=n, helpers=(0, 3), shared=shared, placement=rules(buffer=buffer))

    def land_pair(self, name, priority, groups, **more):
        """A tank and a bot entry. groups(mix) gives the condition groups, and mix picks the kind that is short of its share."""
        return [self.factory(kind, name.format(kind.capitalize()), priority, groups(ratio(BOT_WORKS, TANK_WORKS, op, self.p["heavy"])), **more)
                for kind, op in (("tank", ">"), ("bot", "<="))]

    def advanced(self, key, name, priority, groups, n=1, shared="hw-works2"):
        p = self.p   # no test knows the time, so the number of works stands in for it: a long game needs advanced units on any number of extractors
        fewest = p["deep_mex"] if p["deep_mex"] and key == "HwNavalWorks2" else p["adv_mex"]
        ready = [[count(EXTRACTORS, ">=", fewest)]] + ([[count(WORKS, ">=", p["age"])]] if p["age"] else []) if p["adv_mex"] else [[]]
        return entry(name, key, priority, MASTERS[key], [g + r + [place(key)] for g in groups for r in ready], n=n, helpers=(self.p["adv_lo"], 8), shared=shared,
                     placement=rules(buffer=5))

    # --- the opening

    def opening(self):
        p = self.p
        fly = [self.factory("air", "Opening Works Fly", 1002, [[count(WORKS, "<", 1), NO_METAL_SPOT]])] if p["fly"] else []   # metal that only fliers reach
        return fly + [
            self.factory(p["first"], "Opening Works", 1000, [[count(WORKS, "<", 1), LAND]]),
            self.factory("air", "Opening Works Air", 999, [[count(WORKS, "<", 1)] + dry for dry in self.sea_first()]),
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
        # what draws energy is builders, not extractors
        work = [entry("Power Work", "HwPower", 863, ANY, [
            [ratio(POWER, BUILDERS, "<", p["pw_work"]), energy_below(0.6), count(EXTRACTORS, ">=", 4), place("HwPower")]], n=2, helpers=(0, 3),
                      shared="hw-power-work", placement=rules())] if p["pw_work"] else []
        if p["com_pow"]:   # the strongest builder of the first minutes, and nothing that it builds is worth much without power
            work.append(entry("Power Commander", "HwPower", 901, COMMANDER, [
                [energy_below(p["com_pow"]), value("CurrentEnergyEfficiency", "<", 1), count(EXTRACTORS, ">=", 4), place("HwPower")]], helpers=(0, 2),
                              placement=rules()))
        return self.beside_commander(work + [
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
        mines = [
            entry("Mine", "BasicMetalExtractor", 860, BASIC, [[METAL_SPOT] + calm], n=p["mine_n"], shared="hw-mine", sort=p["mine_sort"], placement=free,
                  task="AreaBuild" if p["mine_area"] else None),
            entry("Mine Commander", "BasicMetalExtractor", 850, COMMANDER, [[METAL_SPOT, count(EXTRACTORS, "<", p["com_mine"])]], sort="FromBuilder", placement=free),
            entry("Mine Veteran", "BasicMetalExtractor", 700, ADVANCED, [[METAL_SPOT]], shared="hw-mine", sort="FromBuilder", placement=free),
            entry("Deep Mine", "AdvancedMetalExtractor", 900, ADVANCED, [[ADVANCED_SPOT, count(HEAVY_WORKS, ">=", 1)]], n=p["deep_n"],
                  helpers=(0, p["deep_hi"]), sort="FromBuilder", placement=free, task="AreaBuild" if p["deep_area"] else None),
        ]
        if p["deep_com"]:   # a Commander can't carry out AreaBuild
            mines.append(entry("Deep Mine Commander", "AdvancedMetalExtractor", 872, COMMANDER, [
                [ADVANCED_SPOT, count(EXTRACTORS, ">=", p["deep_com"]), count(WORKS, ">=", p["dc_fac"]), metal_banked(p["dc_m"])]],
                               helpers=(0, p["dc_hi"]), sort="FromBuilder",
                               placement=rules("FromBaseCenter", near=("Commander", p["dc_near"])) if p["dc_near"] else free))
        return mines

    def grid(self):
        """Power that follows storage: an advanced extractor pays as much as two basic ones, so the extractor count says too little"""
        p = self.p
        if not p["grid"]:
            return []
        grown = count(HEAVY_WORKS, ">=", 1, False)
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
            self.factory("air", "Air Works", 830, [[count(AIR_WORKS, "<", 1), count(WORKS, ">=", 1), count(EXTRACTORS, ">=", 4)]], shared="hw-works"),
            self.factory(second, "Second Works", 825, [[count(WORKS_OF[second], "<", 1), LAND, count(EXTRACTORS, ">=", 6)]], shared="hw-works"),
            *self.land_pair("{} Works", 868, lambda mix: [[self.room, self.cap, LAND, mix]], shared="hw-works"),
            *self.land_pair("{} Works Bank", 869, lambda mix: [self.bank + [self.cap, LAND, mix, self.hot]], n=p["bank_n"], shared="hw-works-bank"),
            self.factory("air", "Air Works More", 815, [
                [self.room, self.cap, LAND, ratio(AIR_WORKS, WORKS, "<", p["air_more"])], [self.room, self.cap, NO_LAND] + few_air], shared="hw-works"),
            self.factory("sea", "Sea Works", 818, [
                [SEA, NO_LAND, count(SEA_WORKS, "<", 4), self.room, count(AIR_WORKS, ">=", 1)], [SEA, seen(SHIPS), count(SEA_WORKS, "<", 2)]],
                         shared="hw-works"),
        ]

    def cramped_works(self):
        """No metal spot is left, so what comes in goes into land works"""
        p = self.p
        if not p["cramp"]:
            return []
        full = [NO_METAL_SPOT, count(EXTRACTORS, ">=", 5), self.cap, LAND]
        share, hot = (ratio(WORKS, EXTRACTORS, "<", p[k]) for k in ("cramp", "cramp_hot"))
        return self.land_pair("Cramped {} Works", 868, lambda mix: [full + [share, mix], self.bank + full + [hot, mix]], shared="hw-works")

    def late_works(self):
        p = self.p
        if not p["late"]:
            return []
        cap = count(WORKS, "<", p["late_cap"]) if p["late_cap"] else self.cap
        flood = [metal_banked(p["late_m"]), energy_banked(0.4), count(EXTRACTORS, ">=", p["late_mex"]), cap, LAND]
        return self.land_pair("Late {} Works", 869, lambda mix: [flood + [mix]], n=p["late"], shared="hw-works-late")

    def sea_answer(self):
        p = self.p
        return [self.factory("sea", "Sea Answer", 870, [
            [SEA, seen(SHIPS), self.sea_need(), count(EXTRACTORS, ">=", 7), count(SEA_WORKS, "<", p["sea_max"]), ratio(SEA_WORKS, WORKS, "<", 0.45)]],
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
        out = []
        if p["won_cannon"]:
            out.append(entry("Cannon Won", "HwCannon", 901, ADVANCED, [
                self.ruling + [RICH, count(CANNONS, "<", p["won_cannon"]), place("HwCannon")]], helpers=(1, 6), placement=rules(buffer=4)))
        if p["won_silo"]:
            out.append(entry("Silo Won", "HwSilo", 902, ADVANCED, [
                self.ruling + [RICH, count(SILOS, "<", p["won_silo"]), place("HwSilo")]], n=2, helpers=(2, 8), placement=rules(buffer=4)))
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

    def silos(self):
        p = self.p
        out = []
        if p["float_silo"]:
            out.append(entry("Silo Float", "HwSilo", 904, ADVANCED, [
                [RICH, count(FABBERS_2, ">=", 1, False), metal_banked(p["sink_m"]), energy_banked(0.3), count(SILOS, "<", p["float_silo"]), place("HwSilo")]],
                             helpers=(1, 6), placement=rules(buffer=4)))
        if p["silo"]:
            calm = [enemy_ratio("<", 0.7), count(HOME_ARMY, ">=", p["silo_army"], False)] if p["silo_calm"] else []
            out.append(entry("Silo", "HwSilo", p["silo_pri"], ADVANCED, [
                [RICH, count(FABBERS_2, ">=", p["silo_fab"], False), count(SILOS, "<", p["silo"]), count(EXTRACTORS, ">=", p["silo_mex"]), place("HwSilo")]
                + calm], helpers=(2, 6), placement=rules(buffer=4)))
        return out

    # --- other planets: a pad, an orbital fabber that lands and raises a gate, then fabbers and armies through the gates

    def space(self):
        p = self.p
        alone = in_transit(ORBITAL_FABBERS, "<", p["settle_n"])
        no_gate = count(GATES, "<", 1)
        fed = [[count("Commander", "<", 1)], [count(EXTRACTORS, ">=", p["gate_mex"])]] if p["gate_mex"] else [[]]   # at home, income comes first
        return [
            self.pad(),
            entry("Settle", None, 1010, ORBITAL, [
                [FREE_PLANET, count(WORKS, ">=", 1, False), alone], [FREE_PLANET, count(GATES, ">=", 1, False), alone]], task="OrbitalFabberMoveToPlanet"),
            entry("Gate Away", "HwGate", 1005, ORBITAL, [[no_gate, count(WORKS, "<", 1), place("HwGate")]], placement=rules(buffer=4)),
            entry("Gate", "HwGate", 872, ANY + ORBITAL, [
                f + [test, no_gate, place("HwGate")] for test in (yes("PresenceOnOtherPlanet"), in_transit(ORBITAL_FABBERS, ">=", 1)) for f in fed],
                  helpers=(0, 3), placement=rules(buffer=4)),
            entry("Step Through", None, 995, ON_FOOT, [
                [yes("PlanetWithoutFabberWithTeleporter"), count(GATES, ">=", 1, False), count(FABBERS, ">=", 4)]], n=2, task="TeleportFabberToPlanet"),
            entry("Mine Orbital", "BasicMetalExtractor", 700, ORBITAL, [[METAL_SPOT]], shared="hw-mine", sort="FromBuilder",
                  placement=rules("FromBaseCenter", self.p["mine_buf"])),
            *self.gates(), *self.ferries(),
        ]

    def ferries(self):
        """A transport is a tenth of the price of an orbital fabber and two teleporters, and leaves as soon as the pad stands"""
        p = self.p
        if not p["ferry"]:
            return []
        return [entry("Ferry", None, 1000, ["HwTankFab"] if p["ferry_tank"] else ON_FOOT, [[FREE_PLANET, count(FABBERS, ">=", p["ferry_fab"]), pool(FERRIES, ">=", 1)]], n=p["ferry"],
                      task="TransportToPlanet")]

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
            safe = [enemy_ratio("<", p["crowd_safe"])] if p["crowd_safe"] else []
            groups.append(first + [count(EXTRACTORS, ">=", 6), count(WORKS, ">=", p["crowd_fac"]), full] + safe + [place("OrbitalLauncher")])
        return entry("Pad", "OrbitalLauncher", 871, ANY, groups, helpers=(0, 4), placement=rules(buffer=4))

    def gates(self):
        p = self.p
        out = []
        if p["gate_first"]:   # the army can't follow before there is one, and the enemy finds a new base within minutes
            out.append(entry("Gate First", "HwGate", 1006, ANY, [[count("Commander", "<", 1), count(GATES, "<", 1), place("HwGate")]], helpers=(0, 3),
                             placement=rules(buffer=4)))
        if p["step2"]:   # more fabbers through the gates: it doesn't ask whether the other planet has one
            out.append(entry("Step Follow", None, 994, ON_FOOT, [
                [FREE_PLANET, count_all(GATES, ">=", 2), count(GATES, ">=", 1, False), count(FABBERS, ">=", 4)]], n=p["step2"],
                             task="TeleportFabberToPlanet"))
        if p["gate_any"]:   # the home gate, as soon as any gate stands. 2: as soon as the pad stands
            groups = [[count_all(GATES, ">=", 1), count(GATES, "<", 1), place("HwGate")]]
            if p["gate_any"] > 1:
                groups.append([FREE_PLANET, count(PADS, ">=", 1, False), count(GATES, "<", 1), place("HwGate")])
            out.append(entry("Gate Home", "HwGate", p["gate_pri"], ANY, groups, helpers=(0, 4), placement=rules(buffer=4)))
        return out

    def orbit(self):
        """Orbit as a front of its own: pads that come back when lost, and a yard for the beams"""
        p = self.p
        out = []
        if p["pads"]:
            out.append(entry("Pad Field", "OrbitalLauncher", 873, ANY, [
                [MANY_PLANETS, seen(ORBITAL_FLEET), count(PADS, "<", max(1, p["pads"] // 2)), count(EXTRACTORS, ">=", 8), place("OrbitalLauncher")],
                [MANY_PLANETS, count(PADS, ">=", 1, False), count(PADS, "<", p["pads"]), count(EXTRACTORS, ">=", p["pads_mex"]), metal_banked(0.3),
                 place("OrbitalLauncher")]], helpers=(0, 4), placement=rules(buffer=4)))
        if p["yard"]:
            when = [yard_wanted(p) + [place("HwOrbitYard")]]
            if p["yard_max"]:   # and more of them while metal piles up
                when.append([MANY_PLANETS, count(YARDS, ">=", 1, False), count(YARDS, "<", p["yard_max"]), metal_banked(0.4), place("HwOrbitYard")])
            out.append(entry("Orbit Yard", "HwOrbitYard", p["yard_pri"], ORBITAL, when, helpers=(0, 2),
                             placement=rules(buffer=4, threat=False)))
        return out

    # --- defence and sight

    def shields(self):
        p = self.p
        out = []
        danger = seen(BEAMS if p["umb_late"] else ORBITAL_FLEET)
        if p["umb_com"]:   # an orbital laser is the cheapest way to kill a Commander, and two Umbrellas in reach of it kill one in 6 s
            few = max(1, p["umb_com"] // 3)
            out.append(entry("Umbrella Guard", "HwUmbrella", 902, ANY, [
                [HERE, seen(BEAMS), count(UMBRELLAS, "<", p["umb_com"]), place("HwUmbrella")],
                [HERE, seen(ORBITAL_FLEET), count(UMBRELLAS, "<", few), place("HwUmbrella")]], n=2, helpers=(1, 3), shared="hw-umb",
                             placement=rules(near=("Commander", 60), apart=(UMBRELLAS, 15))))
        if p["umb"]:
            out.append(entry("Umbrella Field", "HwUmbrella", 846, ANY, [
                [danger, ratio(UMBRELLAS, WORKS, "<", p["umb"]), count(UMBRELLAS, "<", p["umb_max"]), place("HwUmbrella")]], n=2,
                             helpers=(0, 2), shared="hw-umb", placement=rules(near=(WORKS + " | Commander", 70), apart=(UMBRELLAS, 45))))
        if p["anti"]:
            few = [count(SHIELDS, "<", p["anti"]), place("HwShield")]
            out.append(entry("Shield", "HwShield", 899, ADVANCED, [
                [RICH, seen(SILOS)] + few, [RICH, count(EXTRACTORS, ">=", p["anti_mex"]), NO_ENEMY_HERE] + few], helpers=(2, 6),
                             placement=rules(buffer=3)))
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
            entry("Umbrella", "HwUmbrella", 790, ANY, [[seen(BEAMS if p["umb_late"] else ORBITAL_FLEET), count(UMBRELLAS, "<", 4), place("HwUmbrella")]], helpers=(0, 2),
                  placement=rules(apart=(UMBRELLAS, 60))),
        ]

    def lend_a_hand(self):
        p = self.p
        out = [entry("Lend a Hand", None, 5, ANY, [[energy_banked(p["lend"])]], n=-1, task="BuilderAssist")]
        if p["lend_com"]:   # the Commander draws less energy for its metal than a fabber
            out.append(entry("Lend a Hand Commander", None, 6, COMMANDER, [[energy_banked(p["lend_com"])]], n=-1, task="BuilderAssist"))
        return out
