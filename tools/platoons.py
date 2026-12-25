"""Which groups the units form, and what each group does"""
from conditions import (
    CANNONS, ENEMY_HERE, ENGINES, EXTRACTORS, FABBERS, FABBERS_2, GATES, HEAVY_WORKS, MANY_PLANETS, NO_ENEMY_HERE, PADS, SILOS, WORKS, check, count, count_all, enemy_commander, enemy_ratio, no, pool, ratio, seen, value, yes)

SURFACE, SKY, ORBIT = "WL_AnySurface", "WL_Air", "WL_Orbital"
NO_COMMANDER = count("Commander", "<", 1)
ASKED = "OtherPlanetCanReceiveLandUnitAssistance"


def row(types, fewest, most, squad="General"):
    return {"unit_types": types, "min_count": fewest, "max_count": most, "squad": squad}


def form(name, template, priority, task, groups, n=-1, layers=None):
    out = {"name": "Harrow " + name, "to_build": template, "instance_count": n, "priority": priority, "task_type": task, "build_conditions": groups}
    if layers:
        out["target_layers"] = layers
    return out


class Platoons:
    def __init__(self, params):
        self.p = params
        mine = " & Mobile" if params["races"] else " & Mobile & Custom58"   # every faction's units have the same roles
        self.army = "(Tank | Bot) & Land & Offense" + mine + " - AirDefense - Scout"
        self.crossers = "(Tank | Bot) & Land & Offense" + mine + " - Scout - Titan"
        self.heavy = "(Tank | Bot) & Land & Offense & Heavy" + mine
        self.guns = "(Tank | Bot) & Land & Offense & Artillery" + mine
        self.boom = "Bot & SelfDestruct" + mine
        self.flak = "Land & AirDefense" + mine
        self.scouts = {"Land": "Scout & Land" + mine, "Air": "Scout & Air" + mine}
        self.fighters = "Fighter & Air" + mine
        self.bombers = "Bomber & Air" + mine
        self.gunships = "Gunship & Air" + mine
        self.ships = "Naval & Offense" + mine
        self.orbital_fighters = "Orbital & Fighter" + mine
        self.eyes = "Orbital & Recon" + mine
        self.beams = "Orbital & LaserPlatform" + mine
        self.can_attack = check("CanAttackWithPoolUnitsLand", string0=SURFACE, string1=SURFACE)

    # --- templates

    def host(self, most):
        rest = self.army + " - Heavy - Artillery - SelfDestruct"
        # A General squad holds at one range, the average of its units' own, so a Dox (75) among Ants (100) may never fire. A Close one just attacks.
        return {"units": [
            row(rest, 0, most, "Close" if self.p["stand"] else "General"), row(self.heavy, 0, most, self.p["close"]),
            row(self.guns, 0, most // 2, "Artillery"), row(self.flak, 0, max(2, most // 8), self.p["flak_in"]), row(self.boom, 0, most, "Suicide")]}

    def templates(self):
        p = self.p
        one = {
            "HarrowEyeLand": row(self.scouts["Land"], 1, 1), "HarrowEyeAir": row(self.scouts["Air"], 1, 1),
            "HarrowKites": row(self.fighters, 4, 60), "HarrowWatch": row(self.fighters, 2, 4), "HarrowRain": row(self.bombers, 6, 60),
            "HarrowHail": row(self.gunships, 4, 60), "HarrowFleet": row(self.ships, p["fleet_min"], 60),
            "HarrowSky": row(self.orbital_fighters, 3, 40)}
        options = (("won_cannon" if p["won_cannon"] else "quiet_cannon", "HarrowVolley", row(CANNONS, 1, 1)), ("recon", "HarrowArkyd", row(self.eyes, 1, 1)))
        one.update({name: squad for option, name, squad in options if p[option]})
        if p["volley_n"] > 1:
            one["HarrowBarrage"] = row(CANNONS, p["volley_n"], p["volley_n"])
        orbit = {"HarrowBeams": {"units": [row(self.beams, 1, 20)]},
                 "HarrowConvoy": {"units": [row(self.beams, p["laser_go"], 20), row(self.orbital_fighters, 0, 60)]}} if p["yard"] else {}
        if p["onward"]:
            orbit["HarrowOnward"] = {"units": [row(self.beams, p["onward"], 40), row(self.orbital_fighters, 0, 60)]}
        if p["nuke"]:
            orbit["HarrowStrike"] = {"units": [row(SILOS, p["nuke_need"], p["nuke_need"])]}
        return {
            **orbit, "HarrowBand": self.host(30), "HarrowHost": self.host(70), "HarrowHorde": self.host(160),
            "HarrowCrossing": {"units": [row(self.crossers, self.p["cross_min"], 60), row(self.flak, 0, 6, "Escort")]},
            **{name: {"units": [squad]} for name, squad in one.items()}}

    # --- what they do

    def entries(self):
        """Order matters only between entries of the same priority"""
        parts = (self.land, self.scouting, self.air, self.sea, self.orbit, self.sieges, self.strike, self.recon, self.away, self.crossings, self.probes)
        return [e for part in parts for e in part()]

    def land(self):
        p = self.p

        def attack(name, priority, fewest, *more):
            return form(name, "Harrow" + name, priority, "LandAttack", [
                [ENEMY_HERE, pool(self.army, ">=", fewest), *more, self.can_attack]], layers=[SURFACE])
        few = [count(self.army, "<", p["mass"], False)] if p["mass"] else []   # a big army that leaves in small groups arrives as a trickle
        return [
            attack("Horde", 300, p["att_big"]),
            attack("Host", 290, p["att_mid"], enemy_ratio("<", p["beh_host"]), *few),
            attack("Band", 280, p["att_min"], enemy_ratio("<", p["beh_band"]), *few),
        ]

    def scouting(self):
        return [form("Eye " + k, "HarrowEye" + k, 200, "Scout", [[pool(types, ">=", 1)]]) for k, types in self.scouts.items()]

    def air(self):
        support = check("CanProvideAirSupportWithPoolUnits", string0="fighter_attack", string1=SKY, string2=SKY, unit_type_string0="Mobile | Structure")
        bomb = check("CanAttackWithPoolUnitsBomber", string0=SURFACE, string1=SKY)
        return [
            form("Kites", "HarrowKites", 260, "FighterAttack", [
                [pool(self.fighters, ">=", 6), check("CanAttackWithPoolUnitsFighter", string0=SKY, string1=SKY)]]),
            form("Kites Support", "HarrowKites", 261, "FighterAttack", [[pool(self.fighters, ">=", 4), support]]),
            form("Watch", "HarrowWatch", 262, "Patrol", [[pool(self.fighters, ">=", 2)]], n=2),
            form("Rain", "HarrowRain", 250, "BomberAttack", [[pool(self.bombers, ">=", self.p["rain"]), bomb]]),
            *([form("Rain Guard", "HarrowRain", 252, "BomberAttack", [
                [MANY_PLANETS, enemy_commander("<="), pool(self.bombers, ">=", self.p["rain_home"]), bomb]])] if self.p["quiet_bombs"] else []),
            form("Hail", "HarrowHail", 251, "BomberAttack", [[pool(self.gunships, ">=", 5), bomb]]),
        ]

    def sea(self):
        return [form("Fleet", "HarrowFleet", 240, "NavalAttack", [
            [pool(self.ships, ">=", self.p["fleet_pool"]), yes("CanAttackWithPoolUnits", string0=SURFACE)]])]

    def orbit(self):
        p = self.p
        beams = [
            form("Convoy", "HarrowConvoy", 345, "TransferOrbitalToPlanet", [
                [enemy_commander("<="), yes("OtherPlanetNeedsOrbitalUnitAssistance"), pool(self.beams, ">=", p["laser_go"])]]),
            form("Beams", "HarrowBeams", 340, "OrbitalLaserAttack", [
                [pool(self.beams, ">=", 1), NO_COMMANDER], [pool(self.beams, ">=", 1), ENEMY_HERE, enemy_ratio(">=", p["laser_home"])]])] if p["yard"] else []
        if p["onward"]:   # a third planet asks first, and the lasers would stay there. The enemy Commander's planet ranks above it once a base of ours stands there
            beams.append(form("Onward", "HarrowOnward", 350, "TransferOrbitalToPlanet", [
                [pool(self.beams, ">=", p["onward"]), NO_COMMANDER, enemy_commander("<="), yes("OtherPlanetNeedsOrbitalUnitAssistance")]]))
        # the attack test passes for a few seconds a minute, even with the enemy's fighters over the planet all the time, and the group waits in the pool
        target = yes("EnemyOrbitalPresenceOnPlanet") if p["sky_free"] else no("CanAttackWithPoolUnits", string0=ORBIT)
        return beams + [form("Sky", "HarrowSky", 230, "OrbitalFighterAttack", [[pool(self.orbital_fighters, ">=", max(4, p["sky_free"])), target]])]

    def sieges(self):
        p = self.p
        if not (p["won_cannon"] or p["quiet_cannon"]):
            return []
        if p["volley_n"] == 1:
            return [form("Volley", "HarrowVolley", 320, "UnitCannon", [[pool(CANNONS, ">=", 1)]])]
        # one load dies among a few defenders. The cannons of a group fire at the same moment.
        return [form("Barrage", "HarrowBarrage", 321, "UnitCannon", [[pool(CANNONS, ">=", p["volley_n"])]]),
                form("Volley", "HarrowVolley", 320, "UnitCannon", [[pool(CANNONS, ">=", 1), count(CANNONS, "<", p["volley_n"], False)]])]

    def strike(self):
        """No test sees a finished missile. See missiles() for how a group's launchers get ready together."""
        p = self.p
        return [form("Strike", "HarrowStrike", 400, "Nuke", [[pool(SILOS, ">=", p["nuke_need"])]])] if p["nuke"] else []

    def recon(self):
        if not self.p["recon"]:
            return []
        one = pool(self.eyes, ">=", 1)
        return [
            form("Far Eye", "HarrowArkyd", 330, "TransferReconToPlanet", [[yes("OtherPlanetNeedsReconAssistance"), one]], n=1),
            form("Sky Eye", "HarrowArkyd", 205, "OrbitalRecon", [[one, yes("ThisPlanetNeedsReconAssistance")], [one, NO_COMMANDER]]),
        ]

    def away(self):
        """Where the Commander isn't, nothing may have scouted the enemy yet, so these don't ask whether one has been seen"""
        p = self.p
        return [
            form("Away Host", "HarrowHost", 285, "LandAttack", [[NO_COMMANDER, pool(self.army, ">=", p["att_mid"]), self.can_attack]], layers=[SURFACE]),
            form("Away Band", "HarrowBand", 284, "LandAttack", [
                [NO_COMMANDER, NO_ENEMY_HERE, pool(self.army, ">=", p["away_n"]), self.can_attack]], n=3, layers=[SURFACE]),
        ]

    def crossings(self):
        p = self.p
        gate = count(GATES, ">=", 1, False)
        asked = yes(ASKED)
        # two planets that both ask send their armies to and fro
        calm = [no("ThisPlanetNeedsLandUnitAssistance")] if p["cross_calm"] else []
        out = []
        if p["cross_go"]:   # small groups leave the pool as soon as they stand in it, so a test for a larger pool never passes
            # the army keeps leaving until these fail, so they decide what stays at home
            stays = [count(self.army, ">=", p["cross_go"], False)] + ([ratio(self.army, EXTRACTORS, ">=", p["cross_keep"])] if p["cross_keep"] else [])
            burst = [pool(self.army, ">=", p["cross_pool"])] if p["cross_pool"] else []
            out.append(form("Crossing Now", "HarrowCrossing", 330, "TeleportLandToPlanet", [[asked, gate, enemy_ratio("<", p["cross_r"])] + stays + calm + burst],
                            n=p["cross_n"]))
        out.append(form("Crossing", "HarrowCrossing", 310, "TeleportLandToPlanet", [
            [asked, gate, NO_ENEMY_HERE, pool(self.army, ">=", p["cross_pool"] or p["cross"])],
            [asked, gate, pool(self.army, ">=", p["cross_pool"] or 2 * p["cross"]), count(self.army, ">=", p["cross_home"], False)] + calm], n=p["cross_n"]))
        return out

    def probes(self):
        """Debug entries that never form. Each logs what this AI has on each planet: a letter and "at least" a number."""
        if not self.p["probe"]:
            return []
        steps = (
            ("X", EXTRACTORS, (1, 4, 8, 12, 16, 24, 32)), ("F", FABBERS, (1, 2, 4, 8)), ("W", WORKS, (1, 2, 4, 8, 16)), ("N", self.army, (1, 10, 40, 100)),
            ("T", GATES, (1,)), ("P", PADS, (1,)), ("L", "Orbital & LaserPlatform & Mobile", (1, 4, 8, 16, 24)), ("S", "Orbital & Fighter & Mobile", (1, 10, 30)), ("C", "Commander", (1,)))
        if self.p["halley"]:
            steps += (("En", ENGINES, (1, 2, 3)), ("Hw", HEAVY_WORKS, (1, 2)), ("Hf", FABBERS_2, (1, 2, 4, 8, 12)))
        found = [("%s%d" % (tag, n), count(types, ">=", n - 0.01, False)) for tag, types, numbers in steps for n in numbers]
        # a probe identical to a real test logs nothing, so each has a value that no real one has
        tests = {"E1": "EnemySurfacePresenceOnPlanet", "A1": "EnemyOrbitalPresenceOnPlanet", "B1": "PresenceOnOtherPlanet", "H1": "PlanetWithoutPresence",
                 "Q1": "PlanetWithoutFabberWithTeleporter", "R1": "OtherPlanetCanReceiveLandUnitAssistance", "D1": "ThisPlanetNeedsLandUnitAssistance",
                 "V1": "WantCommanderOffPlanet", "J1": "OtherPlanetNeedsOrbitalUnitAssistance", "K1": "ThisPlanetNeedsOrbitalUnitAssistance", "Mv1": "PlanetCanBeUsedAsKineticWeapon"}
        found += [(tag, yes(name, value0=9001)) for tag, name in tests.items()]
        # enemy structures near the main base
        found += [("O%d" % (reach // 100), check("UnitCountAroundBase", string0="Enemy", unit_type_string0="Structure", compare0=">=", value0=reach, value1=3)) for reach in (300, 620)]
        found += [("G1", count_all(GATES, ">=", 0.98)), ("U1", dict(enemy_commander(), value1=9001)), ("I1", enemy_ratio("<", 0.151))]
        if self.p["probe"] > 1:   # what is stored, and what comes in for each unit spent
            stores = (("M", "MetalStorageFrac"), ("E", "EnergyStorageFrac"))
            found += [("%s%02d" % (tag, share), value(name, ">", share / 100 + 0.001)) for tag, name in stores for share in (2, 15, 30, 50, 75, 95)]
            rates = (("Y", "CurrentMetalEfficiency"), ("Z", "CurrentEnergyEfficiency"))
            found += [("%s%03d" % (tag, share), value(name, ">", share / 100 + 0.001)) for tag, name in rates for share in (70, 90, 110, 140, 190)]
        return [dict(form("Probe " + tag, "HarrowHorde", 10000, "LandAttack", [[dict(test, debug=True), value("PlanetCount", ">=", 50000)]]), debug=True)
                for tag, test in found]
