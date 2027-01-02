"""What the factories build"""
from conditions import (
    AIR_FABBERS, AIR_FABBERS_2, AWAY, BEAMS, BOMBERS, CATALYSTS, DEEP_EXTRACTORS, ENEMY_HERE, ENGINES, EXTRACTORS, FABBERS, FABBERS_2, FERRIES, FREE_BODY, FREE_PLANET, GATES, HEAVY_WORKS, HERE, HOME_ARMY, LAND, LAND_WORKS, MANY_PLANETS, MARKS, ONE_PLANET,
    NO_FREE_PLANET, NO_LAND, NO_SEA, ORBITAL_FABBERS, ORBITAL_FIGHTERS, PADS, RAIDERS_AIR, ROOM_LEFT, SAFE_PLANET, SEA, SEA_FABBERS, SILOS, SKY_TITANS, TANK_WORKS, UNREACHED_SPOT, WARSHIPS, always, awake, calm_start, check, count, count_all, elsewhere, enemy_commander, here, enemy_ratio, entry, ferry_crew, flooded, engine_crews, launch_site, quiet, no, ratio, ruled, sailing, sailing_time, seen, spare, unmet, weapon_site, weapon_wings, yes)
from races import HIDERS

BOT, TANK, AIR, SHIP = ["BasicBotFactory"], ["BasicVehicleFactory"], ["BasicAirFactory"], ["BasicNavalFactory"]
TANK_2, BOT_2, AIR_2, SHIP_2 = ["HwVehicleWorks2"], ["HwBotWorks2"], ["HwAirWorks2"], ["HwNavalWorks2"]
PAD, CANNON, YARD = ["OrbitalLauncher"], ["HwCannon"], ["HwOrbitYard"]
TANKS = "Tank & Mobile & Offense & Land - AirDefense - Scout"
TANKS_2 = "Tank & Advanced & Mobile & Offense & Land"
BOTS_2 = "Bot & Advanced & Mobile & Offense & Land"
BOTS = "Bot & Mobile & Offense & Land - AirDefense"
LAND_SCOUTS = "Scout & Land & Mobile"
ROVERS = "Tank & Hover & Basic & Mobile & Offense & Land"
SPIES = "(Scout | Recon) & Land & Basic & Mobile"
FLAK_UNITS = "Mobile & Land & AirDefense"
LAND_UNITS = "Mobile & Land & Offense"
SUPPORT = "Mobile & Land & Offense & Basic & (Hover | Artillery | Recon | AirDefense)"
FIGHTERS = "Fighter & Air & Mobile"
SATELLITES = "Orbital & Recon & Mobile"


def make(name, key, priority, builders, groups, n=-1, shared=None, helpers=(0, 0)):
    return entry(name, key, priority, builders, groups, n=n, shared=shared, sort=None, helpers=helpers)


def support(params):
    """The test that a unit for support waits for, or none"""
    return [ratio(SUPPORT, LAND_UNITS, "<", params["core"])] if params["core"] else []


def army_room(params):
    """The limit on a planet's land army, or none. An army at the engine's limit of units gets no fabbers or transports either"""
    return [count(HOME_ARMY, "<", params["army_top"], False)] if params["army_top"] else []


def won_room(params):
    """Condition groups, any of which allows another land fighter: the land isn't won, or few enough stand on it"""
    if not params["won_top"]:
        return [[]]
    return [[ONE_PLANET], [enemy_ratio(">=", params["won"])], [count(HOME_ARMY, "<", params["won_top"], False)]]


def fighter_room(params):
    """All the limits as condition groups. Any of them allows another land fighter"""
    rooms = [army_room(params) + room for room in won_room(params)]
    if params["flag_top"]:   # the enemy's fleet in orbit counts as an army here, and a thousand tanks would wait for it at home
        rooms = [room + [test] for room in rooms for test in (here(params), count(HOME_ARMY, "<", params["flag_top"], False))]
    return rooms


class Factories:
    def __init__(self, params):
        self.p = params

    def entries(self):
        """Order matters only between entries of the same priority"""
        parts = (self.land_hands, self.air_hands, self.sea_hands, self.land_units, self.air_units, self.sea_units, self.heavy_hands, self.heavy_units,
                 self.ferries, self.orbital_hands, self.titans, self.yard, self.avengers, self.satellites, self.volley, self.missiles, self.probes)
        return [e for part in parts for e in part()]

    def probes(self):
        """probe=3: debug entries that never pass. A factory's list is read whatever the state of its base, so they log that state and what threatens the base"""
        if self.p["probe"] != 3:
            return []
        steps = {"AntiSurface": (0, 50, 200, 800, 3000), "Air": (0, 200), "Orbital": (0, 200), "Land": (0, 200), "AntiOrbital": (0,), "AntiAir": (0,)}
        found = [("Status", yes("BaseThreatened", value0=9001))]
        found += [("%s%d" % (kind, n), check("BaseThreat", string0=kind, compare0=">", value0=n + 0.01)) for kind, numbers in steps.items() for n in numbers]
        return [make("Probe Base %s %s" % (kind, tag), key, 3000, builders, [unmet(dict(test, value1=9000 + n))])
                for n, (kind, key, builders) in enumerate((("Bot", "HwBotFab", BOT + BOT_2), ("Tank", "HwTankFab", TANK + TANK_2), ("Air", "HwAirFab", AIR + AIR_2))) for tag, test in found]

    # --- fabbers

    def land_hands(self):
        p = self.p
        out = []
        for builders, key, kind in ((BOT, "HwBotFab", "Bot"), (TANK, "HwTankFab", "Tank")):
            early, steady = [[count(FABBERS, "<", p["fab_early"])]], [count(FABBERS, "<", p["fab_max"]), ratio(FABBERS, EXTRACTORS, "<", 0.6)]
            if p["fab_free"]:   # past the first few, more fabbers only while there is somewhere to expand to
                early = [[count(FABBERS, "<", p["fab_free"])], early[0] + [ROOM_LEFT]]
                steady.append(ROOM_LEFT)
            out += [make(kind + " Hands Early", key, 500, builders, early), make(kind + " Hands", key, 440, builders, [steady], n=1)]
            if p["quiet_fab"]:   # no raider kills them there, so more of them pay
                out.append(make(kind + " Hands Quiet", key, 441, builders, [
                    quiet(p) + [count(FABBERS, "<", p["quiet_fab"]), ratio(FABBERS, EXTRACTORS, "<", p["quiet_fab_r"]), ROOM_LEFT]], n=p["quiet_hands"]))
            if p["tank_hands"] and kind == "Bot":
                for e in out[-3 if p["quiet_fab"] else -2:]:
                    e["build_conditions"] = [group + [count(TANK_WORKS, "<", 1, False)] for group in e["build_conditions"]]
        return out + self.more_land_hands()

    def more_land_hands(self):
        """Those for the transports, for the heavy works, and for metal that nobody else uses"""
        p = self.p
        out = []
        if p["flood_fab"]:
            out += [make(kind + " Hands Flood", key, 442, builders, [flooded(p) + [count(FABBERS, "<", p["flood_fab"])]], n=2)
                    for builders, key, kind in ((TANK, "HwTankFab", "Tank"), (BOT, "HwBotFab", "Bot"))]
        if p["ferry_won"] and not p["ferry_air"] and not p["beach"]:   # aircraft fill the numbers above, and none of them boards a transport
            for builders, key, kind in ((TANK, "HwTankFab", "Tank"), (BOT, "HwBotFab", "Bot"))[:1 if p["ferry_tank"] else 2]:
                out.append(make(kind + " Hands Crew", key, 506, builders, [ruled(p) + [FREE_PLANET, count(ferry_crew(p), "<", p["ferry_won"])]], n=1))
        if p["vfab"]:   # only the fabber of its own kind can raise the heavy works
            kind, key, builders = ("Bot", "HwBotFab", BOT) if p["works2"] == "bot" else ("Tank", "HwTankFab", TANK)
            out.append(make(kind + " Hands Master", key, 505, builders, [
                [count("Fabber & Basic & Mobile & " + kind, "<", p["vfab"]), count(EXTRACTORS, ">=", p["vfab_mex"])]], n=1))
        return out

    def dry_or_few(self, groups):
        """On an all-water planet that ships can serve, stop at a few air fabbers"""
        p = self.p
        if not p["blue"]:
            return groups
        return [dry + g for g in groups for dry in ([LAND], [NO_SEA])] + [[NO_LAND, SEA, count(AIR_FABBERS, "<", p["blue_fab"])]]

    def air_hands(self):
        p = self.p
        need = [FREE_PLANET, count(PADS, ">=", 1), count(AIR_FABBERS, "<", 2)]
        when = [[]]
        if p["ferry_air"] == 4 and p["flag_mark"]:
            when = [[count_all(MARKS, "<", 1, True)]]
        elif p["ferry_air"] in (3, 4):
            when = [[alone] for alone in calm_start(p)]
        crew = [make("Air Hands Crew", "HwAirFab", 506, AIR, [need + more for more in when], n=1)] if p["ferry"] and p["ferry_air"] else []
        if p["quiet_air"]:
            crew.append(make("Air Hands Quiet", "HwAirFab", 501, AIR, [quiet(p) + [count(AIR_FABBERS, "<", p["quiet_air"]), ratio(AIR_FABBERS, EXTRACTORS, "<", 0.4), ROOM_LEFT]], n=2))
        return crew + [
            make("Air Hands", "HwAirFab", 500, AIR, self.dry_or_few([
                [count(AIR_FABBERS, "<", p["air_fab"])],
                [count(LAND_WORKS, "<", 1), count(AIR_FABBERS, "<", p["wet_fab"]), count(EXTRACTORS, ">=", 6)]]), n=1),
            make("Air Divers", "HwAirFab", 499, AIR, self.dry_or_few([
                [count(AIR_FABBERS, "<", p["dive"]), UNREACHED_SPOT, ratio(AIR_FABBERS, EXTRACTORS, "<", 0.6)],
                [count(EXTRACTORS, "<", 3), count(AIR_FABBERS, "<", 6)]]), n=2),
        ]

    def sea_hands(self):
        more = self.p["sea_fab"]
        groups = [[count(SEA_FABBERS, "<", 2)]]
        if more > 2:
            groups.append([count(LAND_WORKS, "<", 2), count(SEA_FABBERS, "<", more)])
        return [make("Sea Hands", "HwShipFab", 500, SHIP, groups, n=1)]

    def heavy_hands(self):
        hands = self.p["hands2"]
        key, builders, army = ("HwBotFab2", BOT_2, BOTS_2) if self.p["works2"] == "bot" else ("HwTankFab2", TANK_2, TANKS_2)
        guns = [count(army, ">=", self.p["guns2"])] if self.p["guns2"] else []   # advanced fighters before advanced fabbers
        return [
            make("Heavy Hands", key, 500, builders, [
                [count(FABBERS_2, "<", hands)] + guns, [count(FABBERS_2, "<", 2 * hands), ratio(FABBERS_2, HEAVY_WORKS, "<", 1.5)] + guns], n=1),
            *([make("Heavy Hands Deep", key, 529, builders, self.deep_hands(), n=2)] if self.p["deep_hands"] else []),
            *([make("Rich Hands", key, 528, builders, [where + spare(self.p) + [count(FABBERS_2, "<", self.p["rich_hands"])] for where in ([elsewhere(self.p)], ruled(self.p))], n=2)] if self.p["rich_hands"] else []),
            make("High Hands", "HwAirFab2", 500, AIR_2, [[count(FABBERS_2, "<", 2)]], n=1),
            *([make("Beach Hands", "HwAirFab2", 510, AIR_2, [ruled(self.p) + [FREE_PLANET, count(AIR_FABBERS_2, "<", self.p["beach"])]], n=1)] if self.p["ferry"] and self.p["beach"] else []),
            make("Deep Hands", "HwShipFab2", 500, SHIP_2, [[count(FABBERS_2, "<", 2)]], n=1),
            *self.engine_hands(), *self.catalyst_hands(),
        ]

    def deep_hands(self):
        """Six advanced fabbers need the whole game for the extractors of one planet, and there the army has nothing else to spend the metal on"""
        p = self.p
        room = [count(EXTRACTORS, ">=", p["deep_hands_mex"]), count(FABBERS_2, "<", p["deep_hands"]), ratio(DEEP_EXTRACTORS, EXTRACTORS, "<", p["deep_hands_r"])]
        return [where + room for where in ([elsewhere(p)], ruled(p))]

    def engine_hands(self):
        """On the planet that gets engines: the advanced fabbers that build them, the basic ones that help, and fighters"""
        p = self.p
        if not p["halley"]:
            return []
        crews = [("Tank", "HwTankFab2", TANK_2), ("Bot", "HwBotFab2", BOT_2)] + ([("Air", "HwAirFab2", AIR_2)] if p["ferry_air"] else [])
        out = [make("Engine Crew " + kind, unit, 530, works, [
            [*site, elsewhere(p), count_all(EXTRACTORS, ">=", mex), count(FABBERS_2, "<", most)] for site in launch_site() for mex, most in engine_crews(p)], n=max(2, p["doom_works"]), helpers=(0, p["doom_push"]))
               for kind, unit, works in crews]
        if p["halley_hands"]:
            out += [make("Engine Hands " + kind, unit, 530, works, [
                [*site, elsewhere(p), count_all(EXTRACTORS, ">=", p["halley_works"] or p["halley"]), count(FABBERS, "<", p["halley_hands"])] for site in launch_site()], n=2)
                    for kind, unit, works in (("Tank", "HwTankFab", TANK), ("Bot", "HwBotFab", BOT), ("Air", "HwAirFab", AIR))]
        if p["halley_air"]:
            out.append(make("Engine Guard", "HwHummingbird", 535, AIR, [[*site, elsewhere(p), count(FIGHTERS, "<", p["halley_air"])] for site in launch_site()], n=2))
        return out

    def catalyst_hands(self):
        """On the metal planet: the advanced fabbers that build the Catalysts"""
        p = self.p
        helpers = (0, p["cata_push"] or p["doom_push"])
        out = []
        if p["cata"] and p["cata_crew"]:
            out += [make("Catalyst Crew " + kind, unit, 530, works, [weapon_site(p) + [count(FABBERS_2, "<", p["cata_crew"])]], n=2, helpers=helpers)
                    for kind, unit, works in (("Tank", "HwTankFab2", TANK_2), ("Bot", "HwBotFab2", BOT_2))]
        if p["cata_air"]:
            out.append(make("Catalyst Crew Air", "HwAirFab2", 531, AIR_2, [weapon_wings(p) + [count(AIR_FABBERS_2, "<", p["cata_air"])]], n=2, helpers=helpers))
        return out

    # --- units: the last entry of each works takes what the ones above leave

    def busy(self, groups):
        """At a quiet home land units stop at a guard, unless another planet can take them: their metal does more in orbit"""
        p = self.p
        groups = [g + room for g in groups for room in fighter_room(p)]
        if not p["rest_army"]:
            return groups
        reasons = [[test] for test in (*awake(p), count(HOME_ARMY, "<", p["rest_army"], False), yes("OtherPlanetCanReceiveLandUnitAssistance"))]
        if p["rest_mex"]:   # the enemy's army comes through a gate or by unit cannon in the end, so the guard grows with what it guards
            reasons.append([ratio(HOME_ARMY, EXTRACTORS, "<", p["rest_mex"])])
        if p["rest_out"]:   # the enemy's whole army comes to the planet in between, and only what stands there meets it
            reasons.append([AWAY])
        if p["rest_bank"]:   # in a long game the caps would leave more than half of the metal unused
            groups = [g + [count(HOME_ARMY, "<", p["rest_top"], False)] for g in groups]   # thousands wait there and only slow the game
        reasons += [spare(p)] if p["rest_bank"] else []
        return [g + reason for g in groups for reason in reasons]

    def land_units(self):
        p = self.p
        few = support(p)
        flown, swarmed = (enemy_ratio(">", p[k], "Air", "AntiAir") for k in ("aa_ratio", "aa_panic"))

        def fight(name, key, priority, builders, tests):
            return make(name, key, priority, builders, self.busy([tests or [always()]]))
        return [
            make("Skitter", "HwSkitter", 460, TANK, [([count_all(EXTRACTORS, ">=", p["eyes_land_mex"])] if p["eyes_land_mex"] else []) + [count(LAND_SCOUTS, "<", p["eyes_land"])]], n=1),
            *([make("Mine Eyes", "HwSkitter", 461, TANK, [
                [seen(HIDERS), count(EXTRACTORS, ">=", p["mine_eyes_mex"]), few_eyes] for few_eyes in (count(LAND_SCOUTS, "<", 2 + p["mine_eyes_out"]), ratio(LAND_SCOUTS, HOME_ARMY, "<", p["mine_eyes"]))], n=1)]
              if p["mine_eyes"] else []),
            *([make("Skitter First", "HwSpy", 503, TANK, [[count(FABBERS, ">=", p["spy_fab"]), count(SPIES, "<", p["spy"])]], n=1)] if p["spy"] else []),
            *([make("Stryker", "HwStryker", 455, TANK, [[SEA, count(ROVERS, "<", p["rovers"]), *few]], n=2)] if p["rovers"] else []),
            make("Spinner Sky", "HwSpinner", 435, TANK, [
                [flown, ratio(FLAK_UNITS, LAND_UNITS, "<", 0.25)], [swarmed, ratio(FLAK_UNITS, LAND_UNITS, "<", 0.5)]], n=3, shared="hw-aa"),
            make("Stinger Sky", "HwStinger", 435, BOT, [[swarmed, ratio(FLAK_UNITS, LAND_UNITS, "<", 0.3)]], n=2, shared="hw-aa"),
            make("Spinner", "HwSpinner", 430, TANK, [[seen(RAIDERS_AIR), ratio(FLAK_UNITS, LAND_UNITS, "<", 0.12), *few]], n=2, shared="hw-aa"),
            make("Stinger", "HwStinger", 430, BOT, [[seen(RAIDERS_AIR), ratio(FLAK_UNITS, LAND_UNITS, "<", 0.08), *few]], n=2, shared="hw-aa"),
            fight("Inferno", "HwInferno", 400, TANK, [ratio("Tank & Heavy & Basic & Mobile", TANKS, "<", p["inferno"])]),
            fight("Ant", "HwAnt", 390, TANK, []),
            fight("Grenadier", "HwGrenadier", 402, BOT, [ratio("Bot & Artillery & Basic & Mobile", BOTS, "<", p["gren"]), *few]),
            fight("Spark", "HwSpark", 400, BOT, [ratio("Bot & Heavy & Basic & Mobile", BOTS, "<", p["spark"])]),
            fight("Dox", "HwDox", 390, BOT, []),
        ]

    def air_units(self):
        p = self.p
        bombs = [[test] for test in awake(p)] if p["rest_air"] else [[always()]]   # aircraft can't leave a planet
        return [
            *self.air_scouts(),
            make("Hummingbird Sky", "HwHummingbird", 505, AIR, [[enemy_ratio(">", p["aa_ratio"], "Air", "AntiAir")]]),
            *([make("Hummingbird Sea", "HwHummingbird", 503, AIR, [
                [NO_LAND, count(FIGHTERS, "<", p["sky_sea"]), count(AIR_FABBERS, ">=", 2)]])] if p["sky_sea"] else []),   # only aircraft and ships expand there
            *([make("Hummingbird Early", "HwHummingbird", 502, AIR, [[ENEMY_HERE, count(FIGHTERS, "<", p["wing"]), count(AIR_FABBERS, ">=", 1)]])] if p["wing"] else []),
            *([make("Bumblebee Early", "HwBumblebee", p["sting_pri"], AIR, [
                [ENEMY_HERE, count(BOMBERS, "<", p["sting"]), count(AIR_FABBERS, ">=", 1)]])] if p["sting"] else []),
            make("Hummingbird", "HwHummingbird", 420, AIR, [
                [seen(RAIDERS_AIR), count(FIGHTERS, "<", p["duel_n"])], [count(FIGHTERS, "<", 2)],
                [seen(RAIDERS_AIR), ratio(FIGHTERS, BOMBERS, "<", p["duel"])]]),
            make("Bumblebee", "HwBumblebee", 400, AIR, bombs),
            *self.guard_bombers(),
        ]

    def air_scouts(self):
        """The enemy shoots scouts down all the time, so replacing them ahead of the air fabbers can leave the factory no time for any"""
        flying, late = "Scout & Air & Mobile", self.p["eyes_late"]
        first = min(1, self.p["eyes"]) if late else self.p["eyes"]
        out = [make("Firefly", "HwFirefly", 510, AIR, [[count(flying, "<", first)]], n=1)]
        if late:
            out.append(make("Firefly Late", "HwFirefly", late, AIR, [[count(flying, "<", self.p["eyes"])]], n=1))
        return out

    def guard_bombers(self):
        """The enemy's orbital fabber raises a teleporter on the far side of a quiet home. Bombers get there in time, the army needs two minutes."""
        p = self.p
        most = p["hold_bombs"] or p["quiet_bombs"]
        out = [make("Bumblebee Moon", "HwBumblebee", 416, AIR, [
            [AWAY, enemy_commander("<="), count(GATES, ">=", 1, False), count(BOMBERS, "<", p["moon_bombs"])]])] if p["moon_bombs"] else []
        if p["quiet_kites"]:   # its lone air fabber lives for minutes where nothing but a few towers can shoot at it
            out.append(make("Hummingbird Guard", "HwHummingbird", 417, AIR, [
                [MANY_PLANETS, elsewhere(p), count(EXTRACTORS, ">=", p["quiet_mex"] or 6), count(FIGHTERS, "<", p["quiet_kites"])]]))
        return out + ([make("Bumblebee Guard", "HwBumblebee", 415, AIR, [
            [MANY_PLANETS, elsewhere(p), count(EXTRACTORS, ">=", p["quiet_mex"] or 6), count(BOMBERS, "<", most)]])] if most else [])

    def sea_units(self):
        p = self.p
        sail = sailing(p["lake"], p["lake_r"])
        return [
            make("Narwhal", "HwNarwhal", 400, SHIP, [[ratio("Naval & AirDefense & Mobile & Basic", WARSHIPS, "<", p["frig"])] + may for may in sail]),
            make("Barracuda", "HwBarracuda", 395, SHIP, [[ratio("Sub & Naval & Mobile", WARSHIPS, "<", p["subs"])] + may for may in sail]),
            make("Orca", "HwOrca", 390, SHIP, [may or [always()] for may in sail]),
        ]

    def heavy_units(self):
        few = [count(DEEP_EXTRACTORS, ">=", self.p["hold2"])] if self.p["hold2"] else []   # advanced extractors before advanced tanks
        tanks = [
            make("Storm", "HwStorm", 430, TANK_2, [[seen(RAIDERS_AIR), ratio("Tank & Advanced & AirDefense & Mobile", TANKS_2, "<", 0.1)] + few], n=1),
            make("Vanguard", "HwVanguard", 410, TANK_2, self.busy([[ratio("Tank & Heavy & Advanced & Mobile", TANKS_2, "<", self.p["van"])] + few])),
            make("Leveler", "HwLeveler", 400, TANK_2, self.busy([few or [always()]]))]
        bots = [make("Slammer", "HwSlammer", 400, BOT_2, self.busy([few or [always()]]))]
        return [
            *(bots if self.p["works2"] == "bot" else tanks),
            make("Phoenix", "HwPhoenix", 410, AIR_2, [[ratio("Fighter & Advanced & Mobile", "Gunship & Mobile", "<", 0.5)]]),
            make("Kestrel", "HwKestrel", 400, AIR_2, [[test] for test in awake(self.p)] if self.p["rest_air"] else [[always()]]),
            make("Leviathan", "HwLeviathan", 400, SHIP_2, [may or [always()] for may in sailing(self.p["lake"], self.p["lake_r"])]),
        ]

    # --- orbit, and what launchers hold

    def ferries(self):
        p = self.p
        out = []
        if p["orb_lead"]:   # a transport over water never unloads, and holds the planet for good. An orbital fabber that is there first raises the gate all the same
            before = [count_all(FERRIES, ">=", 1)] if p["orb_lead"] == 2 else []
            out.append(make("Lead Hands", "HwOrbFab", 511, PAD, [[SAFE_PLANET, count_all(ORBITAL_FABBERS, "<", p["orb_n"], True)] + before], n=1))
        if p["ferry"]:
            trips = [[FREE_PLANET, count_all(EXTRACTORS, ">=", p["ferry_safe"])], [SAFE_PLANET]] if p["ferry_safe"] else [[FREE_PLANET]]
            won = [ruled(p) + [FREE_PLANET, count(FERRIES, "<", max(2, p["beach"]))]] if p["ferry_won"] or p["beach"] else []   # an empty one stays where it unloaded, and counts there
            out.append(make("Ferry Boat", "HwFerry", 510, PAD, sailing_time(p, [trip + few for trip in trips for few in self.few_boats()] + won), n=1))
        return out

    def few_boats(self):
        """Condition groups, any of which allows another transport"""
        p = self.p
        boats = [[count_all(FERRIES, "<", p["ferry"], True)]]
        if p["ferry_adv"] and p["ferry_air"] in (3, 4):   # then the home sends them, and an empty one elsewhere mustn't keep it from building another
            boats.append([HERE, count(FERRIES, "<", p["ferry"], True)])
        if p["orb_lead"]:
            boats = [boat + [test] for boat in boats for test in (count_all(ORBITAL_FABBERS, ">=", 1), count_all(EXTRACTORS, ">=", p["orb_free"]))]
        if p["orb_lead"] == 2:
            boats.append([count_all(FERRIES, "<", 1, True)])
        return boats

    def orbital_hands(self):
        p = self.p
        out = []
        if p["orb_plant"]:
            out.append(make("Plant Hands", "HwOrbFab", 518, PAD, [[no("AllEnergySpotsFull"), count(ORBITAL_FABBERS, "<", p["orb_plant"])]], n=1))
        if p["gas"]:
            out.append(make("Orbital Hands", "HwOrbFab", 512, PAD, [
                [FREE_BODY, count_all(ORBITAL_FABBERS, "<", 1, True), NO_FREE_PLANET]], n=1))
        if p["gate_crew"]:
            out.append(make("Gate Hands", "HwOrbFab", 513, PAD, [
                [HERE, elsewhere(p), count_all(EXTRACTORS, ">=", p["gate_crew_mex"]), count_all(ORBITAL_FABBERS, "<", p["gate_crew"], True)]], n=1))
        return out

    def titans(self):
        """The crew that builds the orbital titans, and the fighters that go with them"""
        p = self.p
        if not p["sky_titan"]:
            return []
        crews = [(p["titan_mex"], p["titan_crew"])] + ([(p["titan_big"], 2 * p["titan_crew"])] if p["titan_big"] else [])
        out = [make("Titan Hands", "HwOrbFab", 515, PAD, [
            [HERE, count_all(EXTRACTORS, ">=", mex), count(ORBITAL_FABBERS, "<=", crew)] for mex, crew in crews], n=p["titan_pads"])]
        if p["titan_escort"]:
            out.append(make("Titan Escort", "HwAvenger", 460, PAD, [
                [HERE, MANY_PLANETS, count_all(SKY_TITANS, ">=", 1, True), count(ORBITAL_FIGHTERS, "<", 2 * p["titan_escort"])]] + ([
                    [HERE, MANY_PLANETS, count_all(EXTRACTORS, ">=", p["titan_big"]), count_all(SKY_TITANS, ">=", 1, True),
                     count(ORBITAL_FIGHTERS, "<", (p["titan_fleet"] + 1) * p["titan_escort"])]] if p["titan_fleet"] else [])))
        return out

    def yard(self):
        p = self.p
        if not p["yard"]:
            return []
        fighters = count(ORBITAL_FIGHTERS, "<", 60)
        convoy = [count(BEAMS, ">=", 1), ratio(ORBITAL_FIGHTERS, BEAMS, "<", p["escort"]), fighters]
        hands = [make("Yard Hands", "HwOrbFab", 514, PAD, [
            quiet(p) + [count(EXTRACTORS, ">=", p["yard_mex"]), count(ORBITAL_FABBERS, "<", p["yard_fab"])]], n=1)] if p["yard_fab"] else []
        return hands + [
            make("Beam", "HwBeam", 500, YARD, [[count_all(BEAMS, "<", p["lasers"], True)]]),
            make("Avenger Convoy", "HwAvenger", 445, PAD, [convoy]), make("Avenger Yard", "HwAvenger", 510, YARD, [convoy])]

    def avengers(self):
        """Orbital fighters for a planet that has the enemy in orbit, and from banked metal"""
        p = self.p
        if not p["sky"]:
            return []
        known = yes("EnemyOrbitalPresenceOnPlanet")
        fleet = [[known, count("Orbital & Fighter & Mobile", "<", p["sky"])]]
        return [make("Avenger", "HwAvenger", 450, PAD, fleet + (
            [[MANY_PLANETS, *spare(p), count(ORBITAL_FIGHTERS, "<", p["sky_rich"])]] if p["sky_rich"] else []))]

    def satellites(self):
        """Scout satellites: for other planets, for the targets of launchers, engines, and Catalysts, and for a home without the enemy"""
        p = self.p
        out = []
        if p["recon"]:
            aimed = [[MANY_PLANETS, count_all(SILOS, ">=", 1), count_all(SATELLITES, "<", p["silo_eyes"], True)]] if p["silo_eyes"] else []
            if p["halley"] or p["cata"]:
                aimed += [[MANY_PLANETS, count_all(doom, ">=", 1, True), count_all(SATELLITES, "<", p["doom_eyes"], True)] for doom in (ENGINES, CATALYSTS)]
            out.append(make("Arkyd", "HwArkyd", 470, PAD, [[MANY_PLANETS, count_all(SATELLITES, "<", p["recon"], True)]] + aimed, n=1))
        if p["hold_eyes"]:
            out.append(make("Arkyd Home", "HwArkyd", 468, PAD, [[MANY_PLANETS, elsewhere(p), count(EXTRACTORS, ">=", 16), count(SATELLITES, "<", p["hold_eyes"])]], n=1))
        return out

    def volley(self):
        if not self.p["won_cannon"] and not self.p["quiet_cannon"]:
            return []
        if self.p["volley"] != "slam":
            return [make("Volley", {"spark": "HwSpark", "dox": "HwDox"}[self.p["volley"]], 520, CANNON, [[always()]])]
        return [make("Volley Slammer", "HwSlammer", 520, CANNON, [[always()]]), make("Volley Inferno", "HwInferno", 500, CANNON, [[always()]])]

    def missiles(self):
        """Every kind of launcher needs a string of its own, or a full one of another kind answers for one that has room"""
        salvo = [count(SILOS, ">=", self.p["salvo"], False)] if self.p["salvo"] else []
        rockets = [make("Rocket", "HwRocket", 500, ["HwSilo"], [[yes("FactoryHasOpenSlot", string0="harrow-silo")] + salvo], helpers=(0, self.p["silo_help"]))] if self.p["silo"] else []
        shields = any(self.p[key] for key in ("anti", "anti_all", "guard_all", "fort_anti", "halley_guard"))
        return rockets + ([make("Shield Rocket", "HwShieldRocket", 500, ["HwShield"], [[yes("FactoryHasOpenSlot", string0="harrow-shield")]])] if shields else [])
