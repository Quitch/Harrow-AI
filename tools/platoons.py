"""Which groups the units form, and what each group does"""
from conditions import (
    CANNONS, DOX, ENEMY_HERE, EXTRACTORS, FABBERS, GATES, NO_ENEMY_HERE, ORBITAL_FABBERS, PADS, SILOS, STRYKERS, WORKS, check, count, count_all, enemy_commander,
    enemy_ratio, in_transit, no, pool, ratio, value, yes)

SURFACE, SKY, ORBIT = "WL_AnySurface", "WL_Air", "WL_Orbital"
NEEDS_ORBITAL = yes("OtherPlanetNeedsOrbitalUnitAssistance")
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
        self.silo = params["silo"] or params["float_silo"] or params["won_silo"]
        self.can_attack = check("CanAttackWithPoolUnitsLand", string0=SURFACE, string1=SURFACE)

    # --- templates

    def host(self, most, fewest=0):
        rest = self.army + " - Heavy - Artillery - SelfDestruct"
        # A General squad holds at one range, the average of its units' own, so a Dox (75) among Ants (100) may never fire. A Close one just attacks.
        light = [row(rest, fewest, most, "Close" if self.p["stand"] else "General")]
        if self.p["dash"]:   # bots hold at their own range, and sidestep when they back off
            light = [dict(light[0], unit_types=rest + " - Bot"), row(rest + " - Tank", 0, most, "Fast")]
        return {"units": light + [row(self.heavy, 0, most, self.p["close"]),
                          row(self.guns, 0, most // 2, "Artillery"), row(self.flak, 0, max(2, most // 8), self.p["flak_in"]), row(self.boom, 0, most, "Suicide")]}

    def templates(self):
        p = self.p
        one = {
            "HarrowEyeLand": row(self.scouts["Land"], 1, 1), "HarrowEyeAir": row(self.scouts["Air"], 1, 1),
            "HarrowKites": row(self.fighters, 4, 60), "HarrowWatch": row(self.fighters, 2, 4), "HarrowRain": row(self.bombers, 6, 60),
            "HarrowHail": row(self.gunships, 4, 60), "HarrowFleet": row(self.ships, p["fleet_min"], 60),
            "HarrowSky": row(self.orbital_fighters, 3, 40)}
        options = (("silo", "HarrowStrike", row(SILOS, p["strike_n"], max(p["strike_n"], p["strike_max"]))),
                   ("pads", "HarrowSkyFleet", row(self.orbital_fighters, 6, 60)), ("yard", "HarrowBeams", row(self.beams, p["laser_n"], 20)),
                   ("won_cannon", "HarrowVolley", row(CANNONS, 1, 1)),
                   ("swift", "HarrowSwift", row("(%s) | (%s)" % (DOX, STRYKERS), 4, 8)),
                   ("picket", "HarrowPicket", row(DOX, p["picket_n"], p["picket_n"])), ("recon", "HarrowArkyd", row(self.eyes, 1, 1)))
        grab = {"HarrowGrab": self.host(160, p["grab_n"])} if p["grab"] else {}
        one.update({name: squad for option, name, squad in options if (self.silo if option == "silo" else p[option])})
        return {
            "HarrowBand": self.host(30), "HarrowHost": self.host(70), "HarrowHorde": self.host(160),
            "HarrowCrossing": {"units": [row(self.crossers, self.p["cross_min"], 60), row(self.flak, 0, 6, "Escort")]},
            **grab, **{name: {"units": [squad]} for name, squad in one.items()}}

    # --- what they do

    def entries(self):
        """Order matters only between entries of the same priority"""
        parts = (self.land, self.scouting, self.air, self.sea, self.orbit, self.sieges, self.recon, self.away, self.crossings, self.probes)
        return [e for part in parts for e in part()]

    def land(self):
        p = self.p

        # while home is won and another planet asks for the army, these leave the pool to the crossing, which waits for a large group
        may = [[no(ASKED)], [count(GATES, "<", 1, False)], [enemy_ratio(">=", p["muster"])]] if p["muster"] else [[]]

        def attack(name, priority, fewest, *more):
            return form(name, "Harrow" + name, priority, "LandAttack", [
                [ENEMY_HERE, *free, pool(self.army, ">=", fewest), *more, self.can_attack] for free in may], layers=[SURFACE])
        big, mid, few, waves = [], [], [], []
        if p["wave"]:   # a group waits until it is this share of the whole army, or a long train of small groups dies one at a time
            size = p["att_big"]
            big, mid, few = ([count(self.army, "<", n / p["wave"], False)] for n in (size, p["att_mid"], p["att_min"]))
            for step, name in enumerate(("Wave", "Flood")):
                least = size * 2 ** (step + 1)
                more = [count(self.army, "<", least / p["wave"], False)] if not step else []
                waves.append(form(name, "HarrowHorde", 302 + step, "LandAttack", [
                    [ENEMY_HERE, pool(self.army, ">=", least if not step else 150), *more, self.can_attack]], layers=[SURFACE]))
        picket = [form("Picket", "HarrowPicket", 320, "Patrol", [[pool(DOX, ">=", p["picket_n"])]], n=p["picket"])] if p["picket"] else []
        swift = [form("Swift", "HarrowSwift", 295, "LandAttack", [[ENEMY_HERE, pool("(%s) | (%s)" % (DOX, STRYKERS), ">=", 4), self.can_attack]],
                      n=p["swift_n"], layers=[SURFACE])] if p["swift"] and p["swift_n"] else []
        # A base under threat takes every unit that waits in the pool, so an army well ahead leaves a few at a time, and groups on the way merge
        kill = [form("Kill", "HarrowHorde", 305, "LandAttack", [
            [ENEMY_HERE, enemy_ratio("<", p["kill"]), count(self.army, ">=", p["kill_army"], False), pool(self.army, ">=", p["kill_n"]), self.can_attack]],
                     layers=[SURFACE])] if p["kill"] else []
        # A threat at any base takes the whole pool once a second, and gives it back all at once. Builds look ten times a second, but a pool count is two seconds
        # old. So this one counts the army on the planet, and leaves it to the template to find enough of it in the pool.
        grab = [form("Grab", "HarrowGrab", 306, "LandAttack", [[ENEMY_HERE, enemy_ratio("<", p["grab"]), count(self.army, ">=", p["grab_army"], False)]],
                     layers=[SURFACE])] if p["grab"] else []
        return picket + waves + swift + grab + kill + [
            attack("Horde", 300, p["att_big"], *big),
            attack("Host", 290, p["att_mid"], enemy_ratio("<", p["beh_host"]), *mid),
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
            form("Hail", "HarrowHail", 251, "BomberAttack", [[pool(self.gunships, ">=", 5), bomb]]),
        ]

    def sea(self):
        return [form("Fleet", "HarrowFleet", 240, "NavalAttack", [
            [pool(self.ships, ">=", self.p["fleet_pool"]), yes("CanAttackWithPoolUnits", string0=SURFACE)]])]

    def orbit(self):
        fighters = self.orbital_fighters
        out = [form("Sky", "HarrowSky", 230, "OrbitalFighterAttack", [[pool(fighters, ">=", 4), no("CanAttackWithPoolUnits", string0=ORBIT)]])]
        if self.p["pads"]:
            out.append(form("Sky Move", "HarrowSkyFleet", 235, "TransferOrbitalToPlanet", [
                [NEEDS_ORBITAL, no("EnemyOrbitalPresenceOnPlanet"), pool(fighters, ">=", 10)], [NEEDS_ORBITAL, pool(fighters, ">=", 24)]]))
        if self.p["yard"]:
            enough = pool(self.beams, ">=", self.p["laser_n"])
            idle = no("CanAttackWithPoolUnits", string0=SURFACE)
            away = enemy_commander("<=")   # its own planet's request comes first, then any planet that asks
            if self.p["beam_go"]:   # to the enemy Commander's planet first
                out += [
                    form("Beams Go", "HarrowBeams", 345, "TransferOrbitalToPlanet", [[away, NEEDS_ORBITAL, enough]]),
                    form("Beams", "HarrowBeams", 340, "OrbitalLaserAttack", [
                        [enough, idle, enemy_commander()], [enough, idle, no("OtherPlanetNeedsOrbitalUnitAssistance")]])]
            else:
                out += [
                    form("Beams", "HarrowBeams", 340, "OrbitalLaserAttack", [[enough, idle]]),
                    form("Beams Move", "HarrowBeams", 335, "TransferOrbitalToPlanet", [[NEEDS_ORBITAL, enough]])]
        return out

    def sieges(self):
        out = []
        if self.silo:
            out.append(form("Strike", "HarrowStrike", 400, "Nuke", [[pool(SILOS, ">=", self.p["strike_n"])]]))
        if self.p["won_cannon"]:
            out.append(form("Volley", "HarrowVolley", 320, "UnitCannon", [[pool(CANNONS, ">=", 1)]]))
        return out

    def recon(self):
        if not self.p["recon"]:
            return []
        one = pool(self.eyes, ">=", 1)
        # sent from home only: a satellite that any planet may send on spends the whole game between planets
        home = [count("Commander", ">=", 1)] if self.p["eyes_stay"] else []
        return [
            form("Far Eye", "HarrowArkyd", 330, "TransferReconToPlanet", [[yes("OtherPlanetNeedsReconAssistance"), one] + home], n=1),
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
        out = []
        if p["cross2"]:
            out.append(form("Crossing Free", "HarrowCrossing", 309, "TeleportLandToPlanet", [
                [yes("PresenceOnOtherPlanet"), count("Commander", ">=", 1), gate, NO_ENEMY_HERE, pool(self.army, ">=", p["cross2_n"])]], n=p["cross2"]))
        if p["cross_go"]:   # small groups leave the pool as soon as they stand in it, so a test for a larger pool never passes
            # the army keeps leaving until these fail, so they decide what stays at home
            stays = [count(self.army, ">=", p["cross_go"], False)] + ([ratio(self.army, EXTRACTORS, ">=", p["cross_keep"])] if p["cross_keep"] else [])
            out.append(form("Crossing Now", "HarrowCrossing", 330, "TeleportLandToPlanet", [[asked, gate, enemy_ratio("<", p["cross_r"])] + stays]))
        out.append(form("Crossing", "HarrowCrossing", 310, "TeleportLandToPlanet", [
            [asked, gate, NO_ENEMY_HERE, pool(self.army, ">=", p["cross"])],
            [asked, gate, pool(self.army, ">=", 2 * p["cross"]), count(self.army, ">=", p["cross_home"], False)]]))
        return out

    def probes(self):
        """Debug entries that never form. Each logs what this AI has on each planet: a letter and "at least" a number."""
        if not self.p["probe"]:
            return []
        steps = (
            ("X", EXTRACTORS, (1, 4, 8, 12, 16, 24, 32)), ("F", FABBERS, (1, 2, 4, 8)), ("W", WORKS, (1, 2, 4, 8, 16)), ("N", self.army, (1, 10, 40, 100)),
            ("T", GATES, (1,)), ("O", ORBITAL_FABBERS, (1,)), ("P", PADS, (1,)), ("S", "Orbital & Fighter & Mobile", (1, 10, 30)), ("C", "Commander", (1,)))
        found = [("%s%d" % (tag, n), count(types, ">=", n - 0.01, False)) for tag, types, numbers in steps for n in numbers]
        # a probe identical to a real test logs nothing, so each has a value that no real one has
        tests = {"E1": "EnemySurfacePresenceOnPlanet", "A1": "EnemyOrbitalPresenceOnPlanet", "B1": "PresenceOnOtherPlanet", "H1": "PlanetWithoutPresence",
                 "Q1": "PlanetWithoutFabberWithTeleporter", "R1": "OtherPlanetCanReceiveLandUnitAssistance", "D1": "ThisPlanetNeedsLandUnitAssistance",
                 "V1": "WantCommanderOffPlanet"}
        found += [(tag, yes(name, value0=9001)) for tag, name in tests.items()]
        found += [("G1", count_all(GATES, ">=", 0.98)), ("I1", in_transit(ORBITAL_FABBERS, ">=", 0.98))]
        if self.p["probe"] > 1:   # what is stored, and what comes in for each unit spent
            stores = (("M", "MetalStorageFrac"), ("E", "EnergyStorageFrac"))
            found += [("%s%02d" % (tag, share), value(name, ">", share / 100 + 0.001)) for tag, name in stores for share in (2, 15, 30, 50, 75, 95)]
            rates = (("Y", "CurrentMetalEfficiency"), ("Z", "CurrentEnergyEfficiency"))
            found += [("%s%03d" % (tag, share), value(name, ">", share / 100 + 0.001)) for tag, name in rates for share in (70, 90, 110, 140, 190)]
        return [dict(form("Probe " + tag, "HarrowHorde", 10000, "LandAttack", [[dict(test, debug=True), value("PlanetCount", ">=", 50000)]]), debug=True)
                for tag, test in found]
