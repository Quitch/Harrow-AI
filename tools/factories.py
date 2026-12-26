"""What the factories build"""
from conditions import (
    AIR_FABBERS, BEAMS, DEEP_EXTRACTORS, EXTRACTORS, FABBERS, FABBERS_2, FERRIES, FREE_BODY, FREE_PLANET, HEAVY_WORKS, HOME_ARMY, LAND, LAND_WORKS, MANY_PLANETS,
    NO_FREE_PLANET, NO_LAND, NO_SEA, ORBITAL_FABBERS, ORBITAL_FIGHTERS, RAIDERS_AIR, ROOM_LEFT, SAFE_PLANET, SEA, SEA_FABBERS, SILOS, UNREACHED_SPOT, WARSHIPS, always, awake, count, count_all, enemy_commander, enemy_ratio, grown_up, entry, launch_site, quiet, ratio, sailing, saving, seen, spare, yes)

BOT, TANK, AIR, SHIP = ["BasicBotFactory"], ["BasicVehicleFactory"], ["BasicAirFactory"], ["BasicNavalFactory"]
TANK_2, AIR_2, SHIP_2 = ["HwVehicleWorks2"], ["HwAirWorks2"], ["HwNavalWorks2"]
PAD, CANNON, YARD = ["OrbitalLauncher"], ["HwCannon"], ["HwOrbitYard"]
TANKS = "Tank & Mobile & Offense & Land - AirDefense - Scout"
TANKS_2 = "Tank & Advanced & Mobile & Offense & Land"
BOTS = "Bot & Mobile & Offense & Land - AirDefense"
FLAK_UNITS = "Mobile & Land & AirDefense"
LAND_UNITS = "Mobile & Land & Offense"
FIGHTERS = "Fighter & Air & Mobile"


def make(name, key, priority, builders, groups, n=-1, shared=None, helpers=(0, 0)):
    return entry(name, key, priority, builders, groups, n=n, shared=shared, sort=None, helpers=helpers)


class Factories:
    def __init__(self, params):
        self.p = params

    def entries(self):
        """Order matters only between entries of the same priority"""
        parts = (self.land_hands, self.air_hands, self.sea_hands, self.land_units, self.air_units, self.sea_units, self.heavy_hands, self.heavy_units,
                 self.orbital, self.volley, self.missiles)
        return [e for part in parts for e in part()]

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
        if p["halley_basic"]:   # a body to launch may have no metal spots, and the usual number of fabbers follows those
            out += [make(kind + " Hands Engine", key, 507, builders, [
                site + [count("Commander", "<", 1), count(FABBERS, "<", p["halley_basic"]), count_all(EXTRACTORS, ">=", p["halley"] // 2)] for site in launch_site()], n=2)
                    for builders, key, kind in ((BOT, "HwBotFab", "Bot"), (TANK, "HwTankFab", "Tank"))]
        if p["vfab"]:   # a tank works fabber is the one that can raise the heavy works
            out.append(make("Tank Hands Master", "HwTankFab", 505, TANK, [
                [count("Fabber & Basic & Mobile & Tank", "<", p["vfab"]), count(EXTRACTORS, ">=", p["vfab_mex"])]], n=1))
        return out

    def dry_or_few(self, groups):
        """On an all-water planet that ships can serve, stop at a few air fabbers"""
        p = self.p
        if not p["blue"]:
            return groups
        return [dry + g for g in groups for dry in ([LAND], [NO_SEA])] + [[NO_LAND, SEA, count(AIR_FABBERS, "<", p["blue_fab"])]]

    def air_hands(self):
        p = self.p
        return [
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
        return [
            make("Heavy Hands", "HwTankFab2", 500, TANK_2, [
                [count(FABBERS_2, "<", hands)], [count(FABBERS_2, "<", 2 * hands), ratio(FABBERS_2, HEAVY_WORKS, "<", 1.5)]], n=1),
            *([make("Heavy Hands Quiet", "HwTankFab2", 501, TANK_2, [quiet(self.p) + [count(FABBERS_2, "<", self.p["quiet_hands2"])]],
                    n=self.p["quiet_hands2_n"])] if self.p["quiet_hands2"] else []),
            make("High Hands", "HwAirFab2", 500, AIR_2, [[count(FABBERS_2, "<", 2)]], n=1),
            make("Deep Hands", "HwShipFab2", 500, SHIP_2, [[count(FABBERS_2, "<", 2)]], n=1),
            *([make("Engine Crew " + kind, key, 530, works, [site + [count(FABBERS_2, "<", self.p["halley_crew"])] for site in launch_site()])
               for kind, key, works in (("Tank", "HwTankFab2", TANK_2), ("Bot", "HwBotFab2", ["HwBotWorks2"]))] if self.p["halley"] or self.p["halley_home"] else []),
        ]

    # --- units: the last entry of each works takes what the ones above leave

    def busy(self, groups):
        """At a quiet home land units stop at a guard, unless another planet can take them: their metal does more in orbit"""
        p = self.p
        if not p["rest_army"]:
            return groups
        reasons = [*awake(p), count(HOME_ARMY, "<", p["rest_army"], False), yes("OtherPlanetCanReceiveLandUnitAssistance")]
        reasons = [[test] for test in reasons[:-1]] + [[reasons[-1], *saving(p)]]
        if p["rest_mex"]:   # the enemy's army comes through a gate or by unit cannon in the end, so the guard grows with what it guards
            reasons.append([ratio(HOME_ARMY, EXTRACTORS, "<", p["rest_mex"])])
        if p["rest_bank"]:   # in a long game the caps would leave more than half of the metal unused
            groups = [g + [count(HOME_ARMY, "<", p["rest_top"], False)] for g in groups]   # thousands wait there and only slow the game
        reasons += [spare(p)] if p["rest_bank"] else []
        return [g + reason for g in groups for reason in reasons]

    def land_units(self):
        p = self.p
        flown, swarmed = (enemy_ratio(">", p[k], "Air", "AntiAir") for k in ("aa_ratio", "aa_panic"))
        # against an enemy that lives on the water, a land army has nothing to shoot at, so past a guard the metal goes to ships
        ashore = [[count(LAND_UNITS, "<", 12)], [enemy_ratio("<=", 1, "Naval", "Naval")], [enemy_ratio(">=", p["dry"], "Land", "Land")]] if p["dry"] else [[]]

        def fight(name, key, priority, builders, tests):
            return make(name, key, priority, builders, self.busy([(tests + may) or [always()] for may in ashore]))
        return [
            make("Skitter", "HwSkitter", 460, TANK, [[count("Scout & Land & Mobile", "<", p["eyes_land"])]], n=1),
            make("Spinner Sky", "HwSpinner", 435, TANK, [
                [flown, ratio(FLAK_UNITS, LAND_UNITS, "<", 0.25)], [swarmed, ratio(FLAK_UNITS, LAND_UNITS, "<", 0.5)]], n=3, shared="hw-aa"),
            make("Stinger Sky", "HwStinger", 435, BOT, [[swarmed, ratio(FLAK_UNITS, LAND_UNITS, "<", 0.3)]], n=2, shared="hw-aa"),
            make("Spinner", "HwSpinner", 430, TANK, [[seen(RAIDERS_AIR), ratio(FLAK_UNITS, LAND_UNITS, "<", 0.12)]], n=2, shared="hw-aa"),
            make("Stinger", "HwStinger", 430, BOT, [[seen(RAIDERS_AIR), ratio(FLAK_UNITS, LAND_UNITS, "<", 0.08)]], n=2, shared="hw-aa"),
            fight("Inferno", "HwInferno", 400, TANK, [ratio("Tank & Heavy & Basic & Mobile", TANKS, "<", p["inferno"])]),
            fight("Ant", "HwAnt", 390, TANK, []),
            fight("Grenadier", "HwGrenadier", 402, BOT, [ratio("Bot & Artillery & Basic & Mobile", BOTS, "<", p["gren"])]),
            fight("Spark", "HwSpark", 400, BOT, [ratio("Bot & Heavy & Basic & Mobile", BOTS, "<", p["spark"])]),
            fight("Dox", "HwDox", 390, BOT, []),
        ]

    def air_units(self):
        p = self.p
        bombs = [[test] for test in awake(p)] if p["rest_air"] else [[always()]]   # aircraft can't leave a planet
        return [
            make("Firefly", "HwFirefly", 510, AIR, [[count("Scout & Air & Mobile", "<", p["eyes"])]], n=1),
            make("Hummingbird Sky", "HwHummingbird", 505, AIR, [[enemy_ratio(">", p["aa_ratio"], "Air", "AntiAir")]]),
            make("Hummingbird", "HwHummingbird", 420, AIR, [
                [seen(RAIDERS_AIR), count(FIGHTERS, "<", 8)], [count(FIGHTERS, "<", 2)],
                [seen(RAIDERS_AIR), ratio(FIGHTERS, "Bomber & Air & Mobile", "<", 1.0)]]),
            make("Bumblebee", "HwBumblebee", 400, AIR, bombs),
            *self.guard_bombers(),
        ]

    def guard_bombers(self):
        """The enemy's orbital fabber raises a teleporter on the far side of a quiet home. Bombers get there in time, the army needs two minutes."""
        p = self.p
        if not p["quiet_bombs"]:
            return []
        return [make("Bumblebee Guard", "HwBumblebee", 415, AIR, [
            [MANY_PLANETS, enemy_commander("<="), count(EXTRACTORS, ">=", p["quiet_mex"]), count("Bomber & Air & Mobile", "<", p["quiet_bombs"])]])]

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
        return [
            make("Storm", "HwStorm", 430, TANK_2, [[seen(RAIDERS_AIR), ratio("Tank & Advanced & AirDefense & Mobile", TANKS_2, "<", 0.1)] + few], n=1),
            make("Vanguard", "HwVanguard", 410, TANK_2, self.busy([[ratio("Tank & Heavy & Advanced & Mobile", TANKS_2, "<", self.p["van"])] + few])),
            make("Leveler", "HwLeveler", 400, TANK_2, self.busy([few or [always()]])),
            make("Phoenix", "HwPhoenix", 410, AIR_2, [[ratio("Fighter & Advanced & Mobile", "Gunship & Mobile", "<", 0.5)]]),
            make("Kestrel", "HwKestrel", 400, AIR_2, [[test] for test in awake(self.p)] if self.p["rest_air"] else [[always()]]),
            make("Leviathan", "HwLeviathan", 400, SHIP_2, [may or [always()] for may in sailing(self.p["lake"], self.p["lake_r"])]),
        ]

    # --- orbit, and what launchers hold

    def orbital(self):
        p = self.p
        out = []
        if p["ferry"]:
            alone = [count_all(ORBITAL_FABBERS, "<", 1, True)] if p["raid"] else []
            trips = [[FREE_PLANET, count_all(EXTRACTORS, ">=", p["ferry_safe"])], [SAFE_PLANET]] if p["ferry_safe"] else [[FREE_PLANET]]
            boats = [[count_all(FERRIES, "<", p["ferry"], True)] + alone]
            if p["orb_lead"]:   # a transport over water never unloads, and holds the planet for good. An orbital fabber that is there first raises the gate all the same
                boats = [boats[0] + [count_all(ORBITAL_FABBERS, ">=", 1)], boats[0] + [count_all(EXTRACTORS, ">=", p["orb_free"])]]
                if p["orb_lead"] == 2:
                    boats.append([count_all(FERRIES, "<", 1, True)])
                before = [count_all(FERRIES, ">=", 1)] if p["orb_lead"] == 2 else []
                out.append(make("Lead Hands", "HwOrbFab", 511, PAD, [[SAFE_PLANET, count_all(ORBITAL_FABBERS, "<", 1, True)] + before], n=1))
            out.append(make("Ferry Boat", "HwFerry", 510, PAD, [trip + boat for trip in trips for boat in boats], n=1))
        if p["gas"]:
            out.append(make("Orbital Hands", "HwOrbFab", 512, PAD, [
                [FREE_BODY, count_all(ORBITAL_FABBERS, "<", 1, True)] + ([] if p["gas_any"] else [NO_FREE_PLANET])], n=1))
        if p["raid"]:
            ready = [count(EXTRACTORS, ">=", p["raid_mex"])] + ([count(HOME_ARMY, ">=", p["raid_army"], False)] if p["raid_army"] else [])
            out.append(make("Raid Hands", "HwOrbFab", 515, PAD, [[FREE_PLANET, *ready, count_all(ORBITAL_FABBERS, "<", p["raid"], True)]], n=2))
        if p["yard"]:
            fighters = count(ORBITAL_FIGHTERS, "<", 60)
            convoy = [count(BEAMS, ">=", 1), ratio(ORBITAL_FIGHTERS, BEAMS, "<", p["escort"]), fighters]
            stock = [quiet(p) + [count(ORBITAL_FIGHTERS, "<", p["fleet"])]] if p["fleet"] else []
            out += [
                make("Yard Hands", "HwOrbFab", 514, PAD, [quiet(p) + [count(EXTRACTORS, ">=", p["yard_mex"]), count(ORBITAL_FABBERS, "<", p["yard_fab"])]], n=1),
                make("Beam", "HwBeam", 500, YARD, [[count_all(BEAMS, "<", p["lasers"], True), *saving(p), *grown_up(p)]], helpers=(0, p["beam_help"])),
                make("Avenger Convoy", "HwAvenger", 445, PAD, [convoy] + stock), make("Avenger Yard", "HwAvenger", 510, YARD, [convoy])]
        if p["sky"]:
            known = yes("EnemyOrbitalPresenceOnPlanet")
            fleet = [[known, count("Orbital & Fighter & Mobile", "<", p["sky"])]]
            if p["sky_mex"]:   # an orbital fabber needs a few of them, and lasers don't come before the enemy has grown too
                fleet = [fleet[0] + [count_all(EXTRACTORS, ">=", p["sky_mex"])], [known, count("Orbital & Fighter & Mobile", "<", p["sky_lo"])]]
            out.append(make("Avenger", "HwAvenger", 450, PAD, fleet + (
                    [[MANY_PLANETS, *spare(p), count(ORBITAL_FIGHTERS, "<", p["sky_rich"])]] if p["sky_rich"] else [])))
        if p["recon"]:
            out.append(make("Arkyd", "HwArkyd", 470, PAD, [[MANY_PLANETS, count_all("Orbital & Recon & Mobile", "<", p["recon"], True)]], n=1))
        return out

    def volley(self):
        if not self.p["won_cannon"] and not self.p["quiet_cannon"]:
            return []
        # the first unit of each load: groups in orbit attack only where something with economic value stands on the ground, and a scout or a fabber has it
        first = "HwBotFab" if self.p["volley_fab"] else "HwSkitter"
        hands = [make("Volley First", first, 540, CANNON, [[yes("FactorySlotsEmpty", string0="harrow-cannon")]],
                      helpers=(self.p["volley_min"], self.p["volley_help"]))] if self.p["volley_fab"] or self.p["volley_eye"] else []
        if self.p["volley"] != "slam":
            return hands + [make("Volley", {"spark": "HwSpark", "dox": "HwDox"}[self.p["volley"]], 520, CANNON, [saving(self.p) or [always()]], helpers=(self.p["volley_min"], self.p["volley_help"]))]
        return hands + [make("Volley Slammer", "HwSlammer", 520, CANNON, [[always()]]), make("Volley Inferno", "HwInferno", 500, CANNON, [[always()]])]

    def missiles(self):
        """Every kind of launcher needs a string of its own, or a full one of another kind answers for one that has room"""
        p = self.p
        out = [make("Shield Rocket", "HwShieldRocket", 500, ["HwShield"], [[yes("FactoryHasOpenSlot", string0="harrow-shield")]], helpers=(0, p["rocket_help"]))] if p["anti"] else []
        if p["nuke"]:   # a group fires the first missile it has, so its launchers start theirs together
            out.append(make("Rocket", "HwRocket", 500, ["HwSilo"], [[count(SILOS, ">=", p["nuke_need"], False), yes("FactoryHasOpenSlot", string0="harrow-silo")]], helpers=(0, p["rocket_help"])))
        return out
