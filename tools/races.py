"""Legion, Bugs, and Exiles. build.py makes its entries once more for each faction, with that faction's parameters, and add() puts the faction's own keys
into them. A builder carries its faction's type marker, so an army only ever matches its own entries and one tree serves every faction.
In a table: a path is the faction's unit in that role, "=" keeps the base game's unit (some faction factories build those), and a key that is missing has no
counterpart, so its entries are left out. A pair (path, factory key) is a unit that another factory makes than in the base game.
Which unit takes which role follows from the units' own costs, health, damage, and types."""
import copy, json
L, A, S, O = "/pa/units/land/", "/pa/units/air/", "/pa/units/sea/", "/pa/units/orbital/"
B = "/pa/units/structure/"
def f(root, *names): return [root + "%s/%s.json" % (n, n) for n in names]
def table(**groups):
    t = {}
    for keys, paths in groups.values(): ks = keys.split(); assert len(ks) == len(paths), (len(ks), len(paths), keys); t.update(zip(ks, paths))
    return t
ECO = "BasicMetalExtractor AdvancedMetalExtractor BasicVehicleFactory HwVehicleWorks2 HwPower HwPower2 HwFlakTower HwGunTower HwSmallTower HwUmbrella HwRadar HwGate HwSilo HwShield ControlModule"
FABS = "HwTankFab HwTankFab2 HwAirFab HwAirFab2 HwShipFab HwShipFab2"
RACES = {
  "legion": dict(mark="Custom1", tag="Lg", mex=("LegionEcoBasicMetalExtractor", "LegionEcoAdvancedMetalExtractor"), params={},
    keys=table(
      eco=(ECO, f(L, "l_mex", "l_mex_adv", "l_vehicle_factory", "l_vehicle_factory_adv", "l_energy_plant", "l_energy_plant_adv", "l_air_defense", "l_t1_turret_adv", "l_t1_turret_basic") + f(O, "l_ion_defense") + f(L, "l_radar", "l_teleporter", "l_nuke_launcher", "l_anti_nuke_launcher", "l_control_module")),
      works=("BasicBotFactory HwBotWorks2 BasicAirFactory HwAirWorks2 BasicNavalFactory HwNavalWorks2", f(L, "l_bot_factory", "l_bot_factory_adv") + f(A, "l_air_factory", "l_air_factory_adv") + f(S, "l_naval_factory", "l_naval_factory_adv")),
      fabs=(FABS + " HwBotFab HwBotFab2", f(L, "l_fabrication_vehicle", "l_fabrication_vehicle_adv") + f(A, "l_fabrication_aircraft", "l_fabrication_aircraft_adv") + f(S, "l_fabrication_ship", "l_fabrication_ship_adv") + f(L, "l_fabrication_bot", "l_fabrication_bot_adv")),
      orbit=("OrbitalLauncher HwOrbitYard HwOrbitalFab HwAvenger HwBeam HwArkyd", f(O, "l_orbital_launcher", "l_orbital_factory", "l_orbital_fabrication_bot", "l_orbital_fighter", "l_orbital_laser", "l_radar_satellite")),
      ammo=("HwRocket HwShieldRocket", [L + "l_nuke_launcher/l_nuke_launcher_ammo.json", L + "l_anti_nuke_launcher/l_anti_nuke_launcher_ammo.json"]),
      land=("HwDox HwStinger HwAnt HwInferno HwLeveler HwVanguard HwSlammer", f(L, "l_assault_bot", "l_bot_aa", "l_tank_shank", "l_shotgun_tank", "l_tank_laser_adv", "l_tank_heavy_armor", "l_riot_bot")),
      moved=("HwSpinner HwSkitter", [(L + "l_bot_aa/l_bot_aa.json", "BasicBotFactory"), (L + "l_scout_bot/l_scout_bot.json", "BasicBotFactory")]),
      air=("HwFirefly HwHummingbird HwBumblebee HwPhoenix HwKestrel", f(A, "l_raider", "l_fighter", "l_bomber", "l_fighter_adv", "l_gunship")),
      sea=("HwNarwhal HwOrca HwBarracuda HwLeviathan", f(S, "l_frigate", "l_destroyer", "l_attack_sub", "l_battleship"))),
    # more units: name, spec, factory key, priority, ratio of these types to those, below this value
    more=[("Mortar", L + "l_mortar_tank/l_mortar_tank.json", "BasicVehicleFactory", 402, "Tank & Sub & Basic & Mobile", "Tank & Basic & Mobile & Offense & Land", 0.4)]),
  "bugs": dict(mark="Custom2", tag="Bg", mex=("BugBasicMetalExtractor", "BugAdvancedMetalExtractor"), params=dict(first="tank", deep_com=0),   # the Swarm Hive makes no fabbers, and the Commander no advanced extractors
    keys=table(
      eco=(ECO, f(B, "bug_basic_extractor", "bug_advanced_extractor", "basic_hive", "advanced_hive", "bug_basic_energy", "bug_advanced_energy", "bug_aa_small", "bug_turret_small", "bug_turret_needle", "bug_anti_orbital", "bug_radar", "bug_teleporter", "bug_nuke", "bug_anti_nuke", "bug_catalyst")),
      works=("BasicBotFactory BasicAirFactory HwAirWorks2 BasicNavalFactory HwNavalWorks2", f(B, "bug_swarm_hive", "basic_air_hive", "advanced_air_hive", "basic_naval_hive", "advanced_naval_hive")),
      fabs=(FABS, f(L, "bug_bot_fab", "bug_bot_fab_advanced") + f(A, "bug_air_fab", "bug_air_fab_adv") + f(S, "bug_ship_fab", "bug_ship_fab_adv")),
      orbit=("OrbitalLauncher HwOrbitYard HwOrbitalFab HwAvenger HwArkyd", f(B, "bug_orbital_launcher", "bug_gas_hive") + f(O, "bug_orbital_fabricator", "bug_orbital_fighter", "bug_orbital_radar")),
      ammo=("HwRocket HwShieldRocket", [B + "bug_nuke/ammo/bug_nuke_ammo.json", "="]),
      land=("HwDox HwAnt HwInferno HwSpinner HwLeveler", ["/pa/units/land/bug_ripper/bug_ripper.json", "/pa/units/land/bug_needler/bug_needler.json", "/pa/units/land/bug_grunt/bug_grunt.json", "/pa/units/land/bug_aa/bug_aa.json", "/pa/units/land/bug_scorcher/bug_scorcher.json"]),
      moved=("HwSkitter", [("/pa/units/land/bug_runner/bug_runner.json", "BasicBotFactory")]),
      air=("HwHummingbird HwBumblebee HwPhoenix HwKestrel", ["/pa/units/air/bug_fighter/bug_fighter.json", "/pa/units/air/bug_bomber/bug_bomber.json", "/pa/units/air/bug_fighter_adv/bug_fighter_adv.json", "/pa/units/air/bug_basilisk/bug_basilisk.json"]),
      sea=("HwNarwhal HwOrca HwBarracuda HwLeviathan", ["="] * 4)),
    more=[("Belcher", "/pa/units/land/bug_belcher/bug_belcher.json", "BasicBotFactory", 402, "Tank & Amphibious & Basic & Mobile", "(Bot | Tank) & Basic & Mobile & Offense & Land", 0.25),
          ("Bombardier", "/pa/units/land/bug_gren/bug_gren.json", "BasicVehicleFactory", 402, "Tank & Artillery & Basic & Mobile", "Tank & Basic & Mobile & Offense & Land", 0.3)]),
  "exiles": dict(mark="Custom6", tag="Ex", mex=("ExilesBasicMetalExtractor", "ExilesAdvancedMetalExtractor"), params=dict(deep_com=0),
    keys=table(
      eco=(ECO, f(L, "t_metal_extractor_0", "t_metal_extractor_2", "t_tank_fac", "t_tank_fac_adv", "pylon", "adv_pylon", "t_aa_twr", "quad_turret") + [L + "ambush_twr/hid/ambush_twr_hid.json"] + f("/pa/units/addon/", "r_umbrella", "r_radar", "r_teleporter") + f(L, "missile_facility", "t_anti_nuke_launcher") + f("/pa/units/addon/", "t_control_module")),
      works=("BasicBotFactory HwBotWorks2 BasicAirFactory HwAirWorks2 BasicNavalFactory HwNavalWorks2", f(L, "t_bot_fac", "t_bot_fac_adv") + f(A, "t_air_fac", "t_air_fac_adv") + f(S, "t_naval_fac", "t_naval_fac_adv")),
      fabs=(FABS + " HwBotFab HwBotFab2", f("/pa/units/exiles/", "battle_fab", "battle_fab_adv") + f(A, "t_air_fab", "t_air_fab_adv") + f(S, "t_naval_fab", "t_naval_fab_adv") + f(L, "t_bot_fab", "t_bot_fab_adv")),
      orbit=("OrbitalLauncher HwOrbitYard HwOrbitalFab HwAvenger HwBeam HwArkyd", f(O, "t_orbital_launcher") + ["="] * 5),   # the launcher builds the base game's orbital units
      ammo=("HwRocket HwShieldRocket", [L + "missile_facility/precision_strike_ammo.json", "="]),
      land=("HwDox HwSpark HwGrenadier HwAnt HwInferno HwSpinner HwLeveler HwVanguard", ["/pa/units/land/can/can.json", "/pa/units/land/tin/tin.json", "/pa/units/land/hunter/hunter.json", "/pa/units/land/lightning/lightning.json", "/pa/units/land/tank_wheel/tank_wheel.json", "/pa/units/land/t_tank_flak/t_tank_flak.json", "/pa/units/land/hail/hail.json", "/pa/units/land/tank_heavy_adv/tank_heavy_adv.json"]),
      moved=("HwSkitter", [("/pa/units/land/lice/lice.json", "BasicBotFactory")]),
      air=("HwFirefly HwHummingbird HwBumblebee HwPhoenix HwKestrel", ["/pa/units/air/scout/dragonfly.json", "/pa/units/air/fighter_stealth/fighter_stealth.json", "/pa/units/air/t_bomber/t_bomber.json", "/pa/units/air/t_int/t_int.json", "/pa/units/air/t_gunship/t_gunship.json"]),
      sea=("HwNarwhal HwOrca HwBarracuda HwLeviathan", ["/pa/units/sea/hardtack/hardtack.json", "/pa/units/sea/a_croc/a_croc.json", "/pa/units/sea/scilla/scilla.json", "/pa/units/sea/t_battleship/t_battleship.json"])),
    more=[]),
}
def add(race, parts, um, eco, works):
    R = RACES[race]; mark, tag, keys = R["mark"], R["tag"], R["keys"]; own, e2, w2, _, _ = parts; name = {}
    def new(k): return dict(BasicMetalExtractor=R["mex"][0], AdvancedMetalExtractor=R["mex"][1]).get(k) or "Hw" + tag + k.replace("Hw", "", 1)
    for k, v in own.items():
        t = keys.get(k)
        if "unit_types" in v: name[k] = new(k); um[name[k]] = {"unit_types": v["unit_types"].replace("Custom58", mark) + (" - Amphibious" if race == "bugs" and k == "HwFabs2" else "")}   # a landed orbital fabber builds little
        elif t == "=": name[k] = k
        elif t: name[k] = new(k); um[name[k]] = {"spec_id": t[0] if isinstance(t, tuple) else t}
    def take(items, out):
        for it in items:
            it = json.loads(json.dumps(it).replace("Custom58", mark)); to = it.get("to_build")
            if to and to not in name: continue
            who = [keys[to][1]] if to and isinstance(keys.get(to), tuple) else it.get("builders", [])
            who = [name[b] for b in who if b in name]
            if to:
                if name[to] != to: who = [b for b in who if b.startswith("Hw" + tag) or b in name and name[b] != b]   # a borrowed builder can't make the faction's own
                it["to_build"] = name[to]
            if race == "bugs" and to in ("BasicMetalExtractor", "AdvancedMetalExtractor"): who = [b for b in who if "OrbitalFab" not in b]
            if not who or (all(b in own for b in who) and (not to or name[to] == to)): continue   # the base game's entry already covers it
            it["builders"] = who; it["name"] = it["name"].replace("Harrow", "Harrow " + tag, 1)
            for g in it["build_conditions"]:
                for c in g:
                    if c["test_type"] == "CanFindPlaceToBuild": c["string0"] = name.get(c["string0"], c["string0"])
            out.append(it)
    take(e2, eco); take(w2, works)
    for nm, spec, fac, pri, a, b, v in R["more"]:
        k = "Hw" + tag + nm; um[k] = {"spec_id": spec}
        works.append(dict(name="Harrow %s %s" % (tag, nm), instance_count=-1, priority=pri, to_build=k, builders=[name[fac]],
          build_conditions=[[dict(test_type="UnitRatioOnPlanet", unit_type_string0=a, unit_type_string1=b, compare0="<", value0=v)]]))
