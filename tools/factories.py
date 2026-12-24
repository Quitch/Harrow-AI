"""What the factories build"""
from conditions import (
    AIR_FABBERS, BEAMS, DEEP_EXTRACTORS, DOX, EXTRACTORS, FABBERS, FABBERS_2, FERRIES, FREE_PLANET, HEAVY_WORKS, HOME_ARMY, LAND, LAND_WORKS, MANY_PLANETS, NO_LAND, NO_SEA, ORBITAL_FABBERS,
    ORBITAL_FIGHTERS, RAIDERS_AIR, ROOM_LEFT, STRYKERS, SEA, SEA_FABBERS, UNREACHED_SPOT, WARSHIPS, always, count, count_all, enemy_ratio, entry,
    metal_banked, ratio, sailing, seen, value, yard_wanted, yes)

BOT, TANK, AIR, SHIP = ["BasicBotFactory"], ["BasicVehicleFactory"], ["BasicAirFactory"], ["BasicNavalFactory"]
TANK_2, AIR_2, SHIP_2 = ["HwVehicleWorks2"], ["HwAirWorks2"], ["HwNavalWorks2"]
PAD, YARD, CANNON = ["OrbitalLauncher"], ["HwOrbitYard"], ["HwCannon"]
TANKS = "Tank & Mobile & Offense & Land - AirDefense - Scout"
TANKS_2 = "Tank & Advanced & Mobile & Offense & Land"
BOTS = "Bot & Mobile & Offense & Land - AirDefense"
FLAK_UNITS = "Mobile & Land & AirDefense"
LAND_UNITS = "Mobile & Land & Offense"
FIGHTERS = "Fighter & Air & Mobile"


def make(name, key, priority, builders, groups, n=-1, shared=None):
    return entry(name, key, priority, builders, groups, n=n, shared=shared, sort=None)


class Factories:
    def __init__(self, params):
        self.p = params

    def entries(self):
        """Order matters only between entries of the same priority"""
        parts = (self.land_hands, self.air_hands, self.sea_hands, self.land_units, self.air_units, self.sea_units, self.heavy_hands, self.heavy_units,
                 self.orbital, self.yard, self.volley, self.missiles)
        return [e for part in parts for e in part()]

    # --- fabbers

    def safe(self):
        """Raiders kill fabbers as fast as they are made while the enemy's army is this much larger"""
        return [enemy_ratio("<", self.p["fab_safe"])] if self.p["fab_safe"] else []

    def land_hands(self):
        p = self.p
        out = []
        for builders, key, kind in ((BOT, "HwBotFab", "Bot"), (TANK, "HwTankFab", "Tank")):
            early, steady = [[count(FABBERS, "<", p["fab_early"])]], [count(FABBERS, "<", p["fab_max"]), ratio(FABBERS, EXTRACTORS, "<", 0.6)]
            if p["fab_free"]:   # past the first few, more fabbers only while there is somewhere to expand to
                early = [[count(FABBERS, "<", p["fab_free"])], early[0] + [ROOM_LEFT]]
                steady.append(ROOM_LEFT)
            steady += self.safe()
            out += [make(kind + " Hands Early", key, 500, builders, early), make(kind + " Hands", key, 440, builders, [steady], n=1)]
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
                [count(AIR_FABBERS, "<", p["dive"]), UNREACHED_SPOT, ratio(AIR_FABBERS, EXTRACTORS, "<", 0.6)] + self.safe(),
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
            make("High Hands", "HwAirFab2", 500, AIR_2, [[count(FABBERS_2, "<", 2)]], n=1),
            make("Deep Hands", "HwShipFab2", 500, SHIP_2, [[count(FABBERS_2, "<", 2)]], n=1),
        ]

    # --- units: the last entry of each works takes what the ones above leave

    def busy(self, groups):
        """Once the army has won this planet and no other can take it, its metal does more in orbit"""
        p = self.p
        if not p["rest"]:
            return groups
        reasons = (value("PlanetCount", "<", 2), enemy_ratio(">=", p["rest"]), count(HOME_ARMY, "<", p["rest_army"], False),
                   yes("OtherPlanetCanReceiveLandUnitAssistance"))
        return [g + [reason] for g in groups for reason in reasons]

    def land_units(self):
        p = self.p
        flown, swarmed = (enemy_ratio(">", p[k], "Air", "AntiAir") for k in ("aa_ratio", "aa_panic"))
        guard = [make("Picket Dox", "HwDox", 470, BOT, [
            [count(FABBERS, ">=", 3, False), count(DOX, "<", p["picket"] * p["picket_n"])]])] if p["picket"] else []
        swift = [   # fast units first: nothing else catches the Dox that hunt fabbers
            make("Stryker First", "HwStryker", 465, TANK, [[count(STRYKERS, "<", p["swift"])]]),
            make("Dox First", "HwDox", 465, BOT, [[count(DOX, "<", p["swift"])]])] if p["swift"] else []
        if p["away_dox"]:   # a few Dox decide who keeps the first base on another planet
            guard.append(make("Away Dox", "HwDox", 510, BOT, [[count("Commander", "<", 1), count(FABBERS, ">=", 1, False), count(DOX, "<", p["away_dox"])]]))
        return guard + swift + [
            make("Skitter", "HwSkitter", 460, TANK, [[count("Scout & Land & Mobile", "<", p["eyes_land"])]], n=1),
            make("Spinner Sky", "HwSpinner", 435, TANK, [
                [flown, ratio(FLAK_UNITS, LAND_UNITS, "<", 0.25)], [swarmed, ratio(FLAK_UNITS, LAND_UNITS, "<", 0.5)]], n=3, shared="hw-aa"),
            make("Stinger Sky", "HwStinger", 435, BOT, [[swarmed, ratio(FLAK_UNITS, LAND_UNITS, "<", 0.3)]], n=2, shared="hw-aa"),
            make("Spinner", "HwSpinner", 430, TANK, [[seen(RAIDERS_AIR), ratio(FLAK_UNITS, LAND_UNITS, "<", 0.12)]], n=2, shared="hw-aa"),
            make("Stinger", "HwStinger", 430, BOT, [[seen(RAIDERS_AIR), ratio(FLAK_UNITS, LAND_UNITS, "<", 0.08)]], n=2, shared="hw-aa"),
            make("Inferno", "HwInferno", 400, TANK, self.busy([[ratio("Tank & Heavy & Basic & Mobile", TANKS, "<", p["inferno"])]])),
            make("Ant", "HwAnt", 390, TANK, self.busy([[always()]])),
            make("Grenadier", "HwGrenadier", 402, BOT, self.busy([[ratio("Bot & Artillery & Basic & Mobile", BOTS, "<", p["gren"])]])),
            make("Spark", "HwSpark", 400, BOT, self.busy([[ratio("Bot & Heavy & Basic & Mobile", BOTS, "<", p["spark"])]])),
            make("Dox", "HwDox", 390, BOT, self.busy([[always()]])),
        ]

    def air_units(self):
        p = self.p
        return [
            make("Firefly", "HwFirefly", 510, AIR, [[count("Scout & Air & Mobile", "<", p["eyes"])]], n=1),
            make("Hummingbird Sky", "HwHummingbird", 505, AIR, [[enemy_ratio(">", p["aa_ratio"], "Air", "AntiAir")]]),
            make("Hummingbird", "HwHummingbird", 420, AIR, [
                [seen(RAIDERS_AIR), count(FIGHTERS, "<", 8)], [count(FIGHTERS, "<", 2)],
                [seen(RAIDERS_AIR), ratio(FIGHTERS, "Bomber & Air & Mobile", "<", 1.0)]]),
            make("Bumblebee", "HwBumblebee", 400, AIR, self.busy([[always()]])),
        ]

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
            make("Phoenix", "HwPhoenix", 410, AIR_2, self.busy([[ratio("Fighter & Advanced & Mobile", "Gunship & Mobile", "<", 0.5)]])),
            make("Kestrel", "HwKestrel", 400, AIR_2, self.busy([[always()]])),
            make("Leviathan", "HwLeviathan", 400, SHIP_2, [may or [always()] for may in sailing(self.p["lake"], self.p["lake_r"])]),
        ]

    # --- orbit, and what launchers hold

    def orbital(self):
        p = self.p
        out = [make("Orbital Hands", "HwOrbitalFab", 500, PAD, [[FREE_PLANET, count_all(ORBITAL_FABBERS, "<", p["orb_fab"] + p["settle_n"], True)]], n=1)]
        if p["ferry"]:
            out.append(make("Ferry Boat", "HwFerry", 510, PAD, [[FREE_PLANET, count_all(FERRIES, "<", p["ferry"], True)]], n=1))
        if p["sky"]:
            out.append(make("Avenger", "HwAvenger", 450, PAD, [
                [yes("EnemyOrbitalPresenceOnPlanet"), count("Orbital & Fighter & Mobile", "<", p["sky"])]]))
        if p["pads"]:
            out.append(make("Avenger Fleet", "HwAvenger", 440, PAD, [[count_all(ORBITAL_FIGHTERS, "<", p["fleet_sky"], True), metal_banked(0.15)]]))
        if p["recon"]:
            out.append(make("Arkyd", "HwArkyd", 470, PAD, [[MANY_PLANETS, count_all("Orbital & Recon & Mobile", "<", p["recon"], True)]], n=1))
        return out

    def yard(self):
        p = self.p
        if not p["yard"]:
            return []
        return [
            make("Beam", "HwBeam", 520, YARD, [[count_all(BEAMS, "<", p["lasers"], True)]], n=2),
            make("Avenger Yard", "HwAvenger", 450, YARD, [[count_all(ORBITAL_FIGHTERS, "<", p["yard_sky"], True)]]),
            make("Orbital Hands Yard", "HwOrbitalFab", 520, PAD, [yard_wanted(p) + [count(ORBITAL_FABBERS, "<", 1)]], n=1),
        ]

    def volley(self):
        if not self.p["won_cannon"]:
            return []
        return [make("Volley Slammer", "HwSlammer", 520, CANNON, [[always()]]), make("Volley Inferno", "HwInferno", 500, CANNON, [[always()]])]

    def missiles(self):
        """Each launcher needs a string of its own, or a full silo answers for a shield that has room"""
        p = self.p
        out = []
        if p["anti"]:
            out.append(make("Shield Rocket", "HwShieldRocket", 500, ["HwShield"], [[yes("FactoryHasOpenSlot", string0="harrow-shield")]]))
        if p["silo"] or p["float_silo"] or p["won_silo"]:
            out.append(make("Rocket", "HwRocket", 500, ["HwSilo"], [[yes("FactoryHasOpenSlot", string0="harrow-silo")]]))
        return out
