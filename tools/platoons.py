"""Which groups the units form, and what each group does"""
from conditions import (
    AWAY, CANNONS, ENEMY_HERE, EXTRACTORS, FABBERS, GATES, HERE, MANY_PLANETS, NO_ENEMY_HERE, PADS, SILOS, WORKS, check, count, count_all, elsewhere, enemy_commander, enemy_ratio, no, pool, ratio, value, yes)
from races import HIDERS, RACES

SURFACE, SKY, ORBIT = "WL_AnySurface", "WL_Air", "WL_Orbital"
ON_THE_GROUND = "Structure & (Economy | Factory | Teleporter) - Orbital | Fabber & Mobile - Orbital"   # what gives an attack from orbit its rally point
EYES = "Eyes"   # the end of the names of the groups and templates with scouts that see mines
ASKED = "OtherPlanetCanReceiveLandUnitAssistance"


def commander_of(marks):
    """The Commanders of the factions with these marks. The platoons are shared, so the Commander tells whose they are"""
    return "Commander & (%s)" % marks


def row(types, fewest, most, squad="General"):
    return {"unit_types": types, "min_count": fewest, "max_count": most, "squad": squad}


def form(name, template, priority, task, groups, n=-1, layers=None):
    out = {"name": "Harrow " + name, "to_build": template, "instance_count": n, "priority": priority, "task_type": task, "build_conditions": groups}
    if layers:
        out["target_layers"] = layers
    return out


def limit(factions):
    """The end of a unit test that only the factions with an option pass. Without any, there's nothing to add"""
    return " & (%s)" % factions if factions else ""


class Platoons:
    def __init__(self, params):
        self.p = params
        mine = " & Mobile" if params["races"] else " & Mobile & Custom58"   # every faction's units have the same roles
        # with seers on, a unit that sees mines goes with a group and never makes one
        self.seers = "Tank & Recon & Land & Offense" + mine + " - Scout"
        self.army = "(Tank | Bot) & Land & Offense" + mine + " - AirDefense - Scout" + (" - Recon" if params["seers"] else "")
        self.loners = self.army.replace(mine, mine + limit(params["lone_of"]))
        self.crossers = "(Tank | Bot) & Land & Offense" + mine + " - Scout - Titan" + (" - Recon" if params["seers"] else "")
        self.heavy = "(Tank | Bot) & Land & Offense & Heavy" + mine
        self.guns = "(Tank | Bot) & Land & Offense & Artillery" + mine
        self.boom = "Bot & SelfDestruct" + mine
        self.rovers = "Tank & Hover & Basic & Land & Offense" + mine + limit(params["rovers_of"])
        # tanks that a faction fights with, although their type says anti-air
        self.fights = [RACES[race]["fights"] for race in params["races"].split("+") if race and "fights" in RACES[race]]
        self.flak = "Land & AirDefense" + mine
        self.prowlers = "Bot & Basic & Land & Offense" + mine + " - Heavy - Artillery - AirDefense - SelfDestruct - Scout - Construction"
        self.scouts = {"Land": "Scout & Land" + mine, "Air": "Scout & Air" + mine}
        self.mine_eyes = self.scouts["Land"] + limit(params["mine_eyes_of"]) if params["mine_eyes_of"] else ""
        self.spies = "(Scout | Recon) & Land & Basic" + mine + limit(params["spy_of"])
        self.fighters = "Fighter & Air" + mine
        self.bombers = "Bomber & Air" + mine
        self.stingers = self.bombers + limit(params["sting_of"])
        self.gunships = "Gunship & Air" + mine
        self.ships = "Naval & Offense" + mine
        self.orbital_fighters = "Orbital & Fighter" + mine
        self.eyes = "Orbital & Recon" + mine
        self.beams = "Orbital & LaserPlatform" + mine
        self.sky_titans = "Orbital & Titan" + mine
        self.can_attack = check("CanAttackWithPoolUnitsLand", string0=SURFACE, string1=SURFACE)

    # --- templates

    def host(self, most):
        rest = self.army + " - Heavy - Artillery - SelfDestruct"
        # A General squad holds at one range, the average of its units' own, so a Dox (75) among Ants (100) may never fire. A Close one just attacks.
        return {"units": [
            row(rest, 0, most, "Close" if self.p["stand"] else "General"), row(self.heavy, 0, most, self.p["close"]),
            *(row(types, 0, most, "Close") for types in self.fights),
            row(self.guns, 0, most // 2, "Artillery"), row(self.flak, 0, max(2, most // 8), self.p["flak_in"]), row(self.boom, 0, most, "Suicide"),
            *([row(self.seers, 0, max(2, most // 10), "Defense")] if self.p["seers"] else [])]}

    def hosts(self):
        """The attack groups' templates, and for each one with scouts that see mines"""
        most = {**{band: sizes["band_max"] for _, band, sizes, _ in self.sizes()}, "HarrowHost": 70, "HarrowHorde": 160}
        out = {name: self.host(number) for name, number in most.items()}
        for name, number in most.items() if self.mine_eyes else ():
            out[name + EYES] = {"units": out[name]["units"] + [row(self.mine_eyes, 0, max(1, number // 12), "Defense")]}
        return out

    def with_eyes(self, groups):
        """Against a faction with units that only mine vision sees, each attack group takes scouts along"""
        if not self.mine_eyes:
            return groups
        return [dict(group, name=" ".join(filter(None, (group["name"], more))), to_build=group["to_build"] + more, build_conditions=[tests + [known("HaveSeenEnemyUnits", unit_type_string0=HIDERS)]
                     for tests in group["build_conditions"]]) for group in groups for more, known in (("", no), (EYES, yes))]

    def templates(self):
        return {
            **self.orbital_hosts(), **self.hosts(),
            "HarrowCrossing": {"units": [
                row(self.crossers, self.p["cross_min"], 60), row(self.flak, 0, 6, "Escort"), *([row(self.seers, 0, 6, "Defense")] if self.p["seers"] else [])]},
            **{name: {"units": [squad]} for name, squad in self.squads().items()}}

    def squads(self):
        """The templates with one kind of unit"""
        p = self.p
        out = {
            "HarrowEyeLand": row(self.scouts["Land"], 1, 1), "HarrowEyeAir": row(self.scouts["Air"], 1, 1),
            "HarrowKites": row(self.fighters, 4, 60), "HarrowWatch": row(self.fighters, 2, 4), "HarrowRain": row(self.bombers, 6, 60),
            "HarrowHail": row(self.gunships, 4, 60), "HarrowFleet": row(self.ships, p["fleet_min"], 60),
            "HarrowSky": row(self.orbital_fighters, 3, 40)}
        optional = (   # any one of the options is enough
            ("HarrowVolley", ("won_cannon", "quiet_cannon"), row(CANNONS, 1, 1)), ("HarrowArkyd", ("recon",), row(self.eyes, 1, 1)),
            ("HarrowSting", ("sting", "sting_of"), row(self.stingers, p["sting_n"], p["sting_n"] + 2)), ("HarrowSpy", ("spy", "spy_of"), row(self.spies, 1, 1)),
            ("HarrowStrike", ("silo", "silo_of"), row(SILOS, 1, 12)), ("HarrowEyeWing", ("eye_wing",), row(self.fighters, 1, 1)),
            ("HarrowRaid", ("raid",), row(self.army + " - Heavy - Artillery - SelfDestruct", 1, p["raid_n"])),
            ("HarrowProwl", ("prowl",), row(self.prowlers, p["prowl_n"], p["prowl_n"])),
            ("HarrowRovers", ("rovers", "rovers_of"), row(self.rovers, p["rover_n"], p["rover_n"] + 2)), ("HarrowSkyBand", ("sky_go",), row(self.orbital_fighters, 1, p["sky_go"])))
        out.update({name: squad for name, options, squad in optional if any(p[option] for option in options)})
        return out

    def orbital_hosts(self):
        """The templates of the groups that lasers and titans go in"""
        p = self.p
        out = {"HarrowBeams": {"units": [row(self.beams, 1, 20)]},
               "HarrowConvoy": {"units": [row(self.beams, p["laser_go"], 20), row(self.orbital_fighters, 0, 60)]}} if p["yard"] else {}
        if p["sky_titan"] or p["sky_titan_of"]:
            most = 60 if p["titan_fleet"] < 2 else 120
            out["HarrowTitanConvoy"] = {"units": [row(self.sky_titans, 1, 4), row(self.beams + " - Titan", 0, 20), row(self.orbital_fighters, 0, most)]}
            if p["titan_wing"]:
                out["HarrowSkyWing"] = {"units": [row(self.orbital_fighters, 3, p["titan_wing"])]}
            # it can't shoot at anything in orbit, and one Omega kills it in under a minute. The fighters move with it only in its own group
            out["HarrowSkyTitan"] = {"units": [row(self.sky_titans, 1, 4), *([row(self.orbital_fighters, 0, most, "Defense")] if p["titan_escort"] else [])]}
        return out

    # --- what they do

    def sizes(self):
        """Each set of group sizes: the end of its entries' names, its template for small groups, the sizes, and the test for whom it is.
        The platoons are shared, so the Commander tells whose they are"""
        own = {race: commander_of(RACES[race]["mark"]) for race in self.p["sizes_of"]}
        others = [count_all(commander_of(" | ".join(RACES[race]["mark"] for race in own)), "<", 1)] if own else []
        return [("", "HarrowBand", self.p, others)] + [
            (" " + race.title(), "HarrowBand" + race.title(), self.p["sizes_of"][race], [count_all(mark, ">=", 1)]) for race, mark in own.items()]

    def entries(self):
        """Order matters only between entries of the same priority"""
        parts = (self.land, self.scouting, self.air, self.sea, self.lasers, self.titans, self.sky, self.sieges, self.recon, self.away, self.crossings, self.probes)
        return [e for part in parts for e in part()]

    def attacks(self, end, small, sizes, whose):
        """The three attack groups, for one set of sizes"""
        def attack(name, template, priority, fewest, *more):
            return form(name + end, template, priority, "LandAttack", [
                [*whose, ENEMY_HERE, pool(self.army, ">=", fewest), *more, self.can_attack]], layers=[SURFACE])
        weaker = enemy_ratio("<", sizes["beh_band"])
        band = attack("Band", small, 280, sizes["att_min"] + sizes["keep"], weaker)
        if self.p["lone"] or self.p["lone_of"]:
            band["build_conditions"].append([*whose, ENEMY_HERE, pool(self.loners, ">=", 1), weaker, self.can_attack])
        rout = [attack("Rout", "HarrowHost", 295, sizes["rout"], elsewhere(self.p, True), enemy_commander("<="), weaker)] if sizes["rout"] else []
        return [attack("Horde", "HarrowHorde", 300, sizes["att_big"]), *rout, attack("Host", "HarrowHost", 290, sizes["att_mid"], enemy_ratio("<", sizes["beh_host"])), band]

    def land(self):
        p = self.p
        # a hover tank crosses water, and the rest of the army can't follow it, so it raids alone
        rovers = [form("Rovers", "HarrowRovers", 310, "LandAttack", [
            [ENEMY_HERE, pool(self.rovers, ">=", p["rover_n"]), self.can_attack]], layers=[SURFACE])] if p["rovers"] or p["rovers_of"] else []
        # a scout group never goes back to the pool, so a threat at home can't call it off. It goes from metal spot to metal spot, where the enemy's fabbers are
        prowlers = [form("Prowl", "HarrowProwl", 325, "Scout", [[pool(self.prowlers, ">=", p["prowl_n"])]], n=p["prowl"])] if p["prowl"] else []
        # one or two units find what a whole army is too slow for, and a threat at home empties the pool before three have come together
        raiders = [form("Raid", "HarrowRaid", 312, "LandAttack", [[ENEMY_HERE, pool(self.army, ">=", 1), self.can_attack]], n=p["raid"], layers=[SURFACE])] if p["raid"] else []
        return prowlers + raiders + rovers + self.with_eyes([group for kind in self.sizes() for group in self.attacks(*kind)])

    def scouting(self):
        # the Bugs have no scout that swims or flies, and an army that has seen nothing doesn't attack
        wing = [form("Eye Wing", "HarrowEyeWing", 270, "Scout", [[pool(self.fighters, ">=", 1), count("Scout & Mobile", "<", 1)]], n=self.p["eye_wing"])] if self.p["eye_wing"] else []
        # ahead of the attack groups, which would take a unit with radar along
        spies = [form("Spy", "HarrowSpy", 326, "Scout", [[pool(self.spies, ">=", 1)]], n=self.p["spy_n"])] if self.p["spy"] or self.p["spy_of"] else []
        eyes = {k: form("Eye " + k, "HarrowEye" + k, 190, "Scout", [[pool(types, ">=", 1)]]) for k, types in self.scouts.items()}
        if not self.mine_eyes:
            return wing + spies + list(eyes.values())
        every, few = self.with_eyes([eyes["Land"]])
        few.update(to_build=every["to_build"], instance_count=self.p["mine_eyes_out"])   # the others wait for an attack group
        return wing + spies + [every, few, eyes["Air"]]

    def air(self):
        support = check("CanProvideAirSupportWithPoolUnits", string0="fighter_attack", string1=SKY, string2=SKY, unit_type_string0="Mobile | Structure")
        bomb = check("CanAttackWithPoolUnitsBomber", string0=SURFACE, string1=SKY)
        return [
            form("Kites", "HarrowKites", 260, "FighterAttack", [
                [pool(self.fighters, ">=", 6), check("CanAttackWithPoolUnitsFighter", string0=SKY, string1=SKY)]]),
            form("Kites Support", "HarrowKites", 261, "FighterAttack", [[pool(self.fighters, ">=", 4), support]]),
            form("Watch", "HarrowWatch", 262, "Patrol", [[pool(self.fighters, ">=", 2)]], n=2),
            form("Rain", "HarrowRain", 250, "BomberAttack", [[pool(self.bombers, ">=", self.p["rain"]), bomb]]),
            *([form("Sting", "HarrowSting", 248, "BomberAttack", [[pool(self.stingers, ">=", self.p["sting_n"]), bomb]])] if self.p["sting"] or self.p["sting_of"] else []),
            *([form("Rain Guard", "HarrowRain", 252, "BomberAttack", [
                [MANY_PLANETS, enemy_commander("<="), pool(self.bombers, ">=", self.p["rain_home"]), bomb]])] if self.p["quiet_bombs"] else []),
            form("Hail", "HarrowHail", 251, "BomberAttack", [[pool(self.gunships, ">=", 5), bomb]]),
        ]

    def sea(self):
        return [form("Fleet", "HarrowFleet", 240, "NavalAttack", [
            [pool(self.ships, ">=", self.p["fleet_pool"]), yes("CanAttackWithPoolUnits", string0=SURFACE)]])]

    def lasers(self):
        p = self.p
        return [
            form("Convoy", "HarrowConvoy", 345, "TransferOrbitalToPlanet", [
                [enemy_commander("<="), yes("OtherPlanetNeedsOrbitalUnitAssistance"), pool(self.beams, ">=", p["laser_go"])]]),
            form("Beams", "HarrowBeams", 340, "OrbitalLaserAttack", [
                [pool(self.beams, ">=", 1), AWAY], [pool(self.beams, ">=", 1), ENEMY_HERE, enemy_ratio(">=", p["laser_home"])]])] if p["yard"] else []

    def titans(self):
        p = self.p
        if not (p["sky_titan"] or p["sky_titan_of"]):
            return []
        some = pool(self.sky_titans, ">=", 1)
        ready = [[some, pool(self.orbital_fighters, ">=", p["titan_escort"])] if p["titan_escort"] else [some]]
        if p["titan_escort"] and p["titan_pair"]:   # without fighters to spare it would wait until the home is lost
            ready.append([pool(self.sky_titans, ">=", p["titan_pair"])])
        if p["titan_fleet"]:   # titans that go one by one die one by one, and from titan_big extractors on there is metal for more
            ready = [test + [count_all(EXTRACTORS, "<", p["titan_big"])] for test in ready] + [
                [pool(self.sky_titans, ">=", p["titan_fleet"]), pool(self.orbital_fighters, ">=", p["titan_fleet"] * p["titan_escort"])]]
        out = [form("Titan Convoy", "HarrowTitanConvoy", 347, "TransferOrbitalToPlanet", [[elsewhere(p, True), yes("OtherPlanetNeedsOrbitalUnitAssistance"), *test] for test in ready]),
               form("Sky Titan", "HarrowSkyTitan", 341, "OrbitalLaserAttack", [[some, AWAY], [some, ENEMY_HERE]])]
        if p["titan_roam"]:
            alone = [count(ON_THE_GROUND, "<", 1, False)] if p["titan_roam"] == 1 else []
            out.append(form("Titan Roam", "HarrowSkyTitan", 342, "Scout", [[some, AWAY] + alone]))
        return out

    def sky(self):
        """The groups of orbital fighters"""
        p = self.p
        out = []
        if p["sky_go"]:   # one enemy transport that hangs over a planet keeps the base there on alert, and then its fabbers get no work
            out += [form("Sky Crossing", "HarrowSkyBand", 346, "TransferOrbitalToPlanet", [
                        [yes("OtherPlanetNeedsOrbitalUnitAssistance"), pool(self.orbital_fighters, ">=", p["sky_go"]), count(self.orbital_fighters, ">=", 2 * p["sky_go"], False)]], n=1),
                    form("Sky Away", "HarrowSkyBand", 231, "Scout", [[AWAY, pool(self.orbital_fighters, ">=", 1)]])]   # an attack needs a rally point, and a base on alert has none
        # the attack test passes for a few seconds a minute, even with the enemy's fighters over the planet all the time, and the group waits in the pool
        titans = p["sky_titan"] or p["sky_titan_of"]
        apart = [[count_all(self.sky_titans, "<", 1, True)], [AWAY]] if titans else [[]]   # fighters in a group of their own don't go with a titan
        if titans and p["titan_wing"]:   # between two titans such a group would take every fighter at home
            whose, before = [], [count_all(EXTRACTORS, "<", p["titan_mex"])]
            if p["sky_titan_of"]:
                owner = commander_of(p["sky_titan_of"])
                whose, before = [count_all(owner, ">=", 1)], before + [count_all(owner, "<", 1)]
            apart = [apart[0] + [test] for test in before] + apart[1:]
            out.append(form("Sky Wing", "HarrowSkyWing", 229, "OrbitalFighterAttack", [
                [HERE, *whose, count_all(EXTRACTORS, ">=", p["titan_mex"]), pool(self.orbital_fighters, ">=", p["titan_escort"] * max(1, p["titan_fleet"]) + p["titan_wing"]), no("CanAttackWithPoolUnits", string0=ORBIT)]]))
        return out + [form("Sky", "HarrowSky", 230, "OrbitalFighterAttack", [
            [pool(self.orbital_fighters, ">=", 4), *test, no("CanAttackWithPoolUnits", string0=ORBIT)] for test in apart])]

    def sieges(self):
        p = self.p
        strikes = [form("Strike", "HarrowStrike", 400, "Nuke", [[pool(SILOS, ">=", 1)]])] if p["silo"] or p["silo_of"] else []
        return strikes + ([form("Volley", "HarrowVolley", 320, "UnitCannon", [[pool(CANNONS, ">=", 1)]])] if p["won_cannon"] or p["quiet_cannon"] else [])

    def recon(self):
        if not self.p["recon"]:
            return []
        one = pool(self.eyes, ">=", 1)
        return [
            form("Far Eye", "HarrowArkyd", 330, "TransferReconToPlanet", [[yes("OtherPlanetNeedsReconAssistance"), one]], n=1),
            form("Sky Eye", "HarrowArkyd", 205, "OrbitalRecon", [[one, yes("ThisPlanetNeedsReconAssistance")], [one, AWAY]]),
        ]

    def away(self):
        """Where the Commander isn't, nothing may have scouted the enemy yet, so these don't ask whether one has been seen"""
        return self.with_eyes([group for end, small, sizes, whose in self.sizes() for group in (
            form("Away Host" + end, "HarrowHost", 285, "LandAttack", [[*whose, AWAY, pool(self.army, ">=", sizes["att_mid"]), self.can_attack]], layers=[SURFACE]),
            form("Away Band" + end, small, 284, "LandAttack", [
                [*whose, AWAY, NO_ENEMY_HERE, pool(self.army, ">=", self.p["away_n"]), self.can_attack]], n=3, layers=[SURFACE]))])

    def inward(self, *groups, quiet=False):
        """A planet with a request of its own sees only one from a planet that matters more: first where our Commander is outgunned, then where the enemy's is.
        Its request is open again a second after help was sent, and until then the planet would send what it has. quiet: the groups already ask for no enemy."""
        needed = yes("OtherPlanetNeedsLandUnitAssistance")
        calm, ahead = [needed, NO_ENEMY_HERE], [needed, enemy_ratio("<", self.p["cross_safe"])]
        # with cross_rest, what leaves a planet with a weaker enemy on it has an entry of its own
        rests, whose = self.resting()
        if rests and not whose:
            ahead = None
        elif rests and not quiet:
            ahead.append(count_all(whose, "<", 1))
        more = [[needed]] if quiet else [m for m in (calm, ahead) if m]
        if self.p["cross_in_of"]:   # the platoons are shared, so the Commander tells whose they are
            ours = commander_of(self.p["cross_in_of"])
            return [g + [count_all(ours, "<", 1)] for g in groups] + [g + [count_all(ours, ">=", 1)] + m for g in groups for m in more]
        return [g + m for g in groups for m in more] if self.p["cross_in"] else list(groups)

    def resting(self):
        """How many units have to be left before a planet with a weaker enemy on it sends help (0 without that rule), and whose Commander it takes, or nothing for all"""
        p = self.p
        if not p["cross_go"] or not (p["cross_in"] or p["cross_in_of"]):
            return 0, ""
        if p["cross_rest_of"]:
            return p["cross_rest_n"], commander_of(p["cross_rest_of"])
        return p["cross_rest"], ""

    def crossings(self):
        p = self.p
        gate = count(GATES, ">=", 1, False)
        asked = yes(ASKED)
        out = []
        if p["cross_go"]:   # small groups leave the pool as soon as they stand in it, so a test for a larger pool never passes
            # the army keeps leaving until these fail, so they decide what stays at home
            stays = [count(self.army, ">=", p["cross_go"], False)] + ([ratio(self.army, EXTRACTORS, ">=", p["cross_keep"])] if p["cross_keep"] else [])
            out.append(form("Crossing Now", "HarrowCrossing", 330, "TeleportLandToPlanet", self.inward([asked, gate, enemy_ratio("<", p["cross_r"])] + stays),
                            n=p["cross_n"]))
            fewest, whose = self.resting()
            if fewest:   # after the attack groups, because this entry would take every unit that comes free
                whose = whose or p["cross_in_of"] and commander_of(p["cross_in_of"])
                ours = [count_all(whose, ">=", 1)] if whose else []
                out.append(form("Crossing Rest", "HarrowCrossing", 275, "TeleportLandToPlanet", [
                    [asked, gate, yes("OtherPlanetNeedsLandUnitAssistance"), pool(self.army, ">=", fewest), enemy_ratio("<", p["cross_safe"]), *stays, *ours]], n=p["cross_n"]))
        off = p["cross_off"] or p.get("cross_off_n")
        if off:   # nothing of the enemy's lives here, so the army belongs on the planet in between
            few = check("UnitCountAroundBase", string0="Enemy", unit_type_string0="Mobile & Land & Offense", compare0="<", value0=620, value1=8)
            out.append(form("Crossing Off", "HarrowCrossing", 331, "TeleportLandToPlanet", [[asked, gate, HERE, elsewhere(p, True), few, pool(self.army, ">=", off)]], n=p["cross_n"]))
        surplus = [pool(self.army, ">=", 2 * p["cross"]), count(self.army, ">=", p["cross_home"], False)]
        out.append(form("Crossing", "HarrowCrossing", 310, "TeleportLandToPlanet",
                        self.inward([asked, gate, NO_ENEMY_HERE, pool(self.army, ">=", p["cross"])], quiet=True) + self.inward([asked, gate, *surplus]), n=p["cross_n"]))
        return out

    def probes(self):
        """Debug entries that never form. Each logs what this AI has on each planet: a letter and "at least" a number."""
        if self.p["probe"] == 3:   # what the pool holds
            pools = (("Bomb", self.bombers, (1, 2, 4, 6, 10, 20)), ("Army", self.army, (1, 10, 40, 100, 200)), ("Kite", self.fighters, (1, 4)))
            return [dict(form("Probe Pool %s%d" % (tag, n), "HarrowHorde", 10000, "LandAttack", [[dict(pool(types, ">=", n - 0.01), debug=True), value("PlanetCount", ">=", 50000)]]), debug=True)
                    for tag, types, numbers in pools for n in numbers]
        if self.p["probe"] not in (1, 2):
            return []
        steps = (
            ("X", EXTRACTORS, (1, 4, 8, 12, 16, 24, 32)), ("F", FABBERS, (1, 2, 4, 8)), ("W", WORKS, (1, 2, 4, 8, 16)), ("N", self.army, (1, 10, 40, 100)),
            ("T", GATES, (1,)), ("P", PADS, (1,)), ("L", "Orbital & LaserPlatform & Mobile", (1, 4, 8, 16, 24)), ("S", "Orbital & Fighter & Mobile", (1, 10, 30)), ("C", "Commander", (1,)))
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
