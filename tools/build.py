"""Harrow generator. python build.py <out folder> [param=value ...]   writes personality.json and pa/ai_harrow/**
Every number here is Harrow's own: chosen from unit specs and tuned in the rig's games."""
import json, os, re, shutil, sys
P = dict(name="Harrow", path="/pa/ai_harrow",
  first="bot", fab_early=6, fab_max=10, air_fab=4, fac_per_mex=0.45, fac_max=26, bank=0.3, fac_hot=0.9, pot_lo=0.5, pot_hi=0.8,
  att_min=12, att_mid=28, att_big=55, adv_mod=0.8, adv_alone=0.6, mdrain=0.6, edrain=0.75, mdem=0.6, edem=0.75, neural=1.5,
  micro=2, bombers=1, heavy=0.35, adv_fac=4, t2mex=1, close="Close", open_mex=3, open_pw=3, pw_short_st=0.5, pw_em_eff=0.9, pw_em_st=0.35, dbg="", mine_task="", mine_task_com="AreaBuild", exp_delay=0, unable=0, probe=0, inferno=0.35, stryker=0, spark=0.45, gren=0.3, boom=0, van=0.3, tower=0.2, pw_mex=0.55, pw_cap=0.9, fac_lo=0, bank_n=1, com_fac=0, raid=16, raid_n=4, raid_max=4, beh_band=0.8, beh_host=1.3, aa=1, flak=0.35, aa_ratio=4.0, aa_panic=10.0, hold1=0, hold2=0, eyes=2, eyes_land=1, deep=1, deep_com=9, air_more=0.33, rain=20, radar_mex=14, hands2=2, water=0, isle=0, drown=1, fall=2, space=1, pad_mex=20, deep_n=3, deep_hi=2, adv_metal=0.25, foe_need=1, cross=8, cross_home=60, bal=1, bal_m=0.25, bal_e=0.5, bal_cap=1.0, bal_n=3, pw_pri=862, late=2, late_mex=12, late_m=0.6, sea=1, sea_r=1.0, sea_max=5, fall_late=1, wet=0, wet_fab=7, guard=0, guard_n=4, tower_gap=70,
  sortie=0, sort_n=5, sort_x=8, sort_mex=6, bfab=0, guntow=0, tow_pri=740, adv_mex=0, adv_lo=2, more_mex=0,
  par=0.0, par_floor=30, par_hands=5, par_deep=4, par_spill=0.85, par_fab=0, par_works=1,
  silo=0, silo_mex=20, silo_fab=2, silo_calm=1, silo_army=25, silo_pri=898, vfab=0, vfab_mex=6, deep_rule=0,
  grid=0, grid_e=0.5, umb=0.0, umb_max=16, anti=0, anti_mex=20, sky=0, calm_area=1, sink=0, sink_m=0.65, sink_adv=10, late_cap=0, float_silo=0, away=0, away_n=12, cross2=0, cross2_n=20, swim=0, swim_r=0.6, swim_army=30, sea_n=1, sea_buf=5, strike_n=1, strike_max=1, com_area=0, cannon=0, recon=0, sea2=0, sea2_r=3.0, sea_fab=2, pad_fac=4,
  sea_open=0, shore=0, shore_fac=2, dive=9, dive_open=0, mine_sort="FromBuilder", mine_n=10, land_fab=0, lend=0,
  dc_fac=4, dc_m=0.2, flak_n=3, fleet_min=6, fleet_pool=8, frig=0.4, subs=0.3, dc_hi=3,
  pads=0, pads_mex=14, fleet_sky=60, yard=0, yard_pri=1000, lasers=8, laser_n=3, won=0.0, won_army=40, won_cannon=0, won_hold=0, anti2=0, won_cross=0, step2=0, gate_any=0, gate_pri=985, settle_n=1, expd=0, expd_home=30, com_away=0,
  won_silo=0, won_sky=0, won_yard=0, won_shield=0, crowd=0, crowd_fac=3, adv_bank=0.0, adv_bank_mex=8, adv_lead=0.0, adv_lead_army=30, adv_full=0, fab_free=0, open_sea=0, blue=0, blue_fab=2, crowd_safe=0.0, cramp=0.0, cramp_hot=1.0, races="")

def lists(P):
    """The unit map, the fabber, factory, and platoon entries, and the platoon templates, for one set of parameters"""
    O = lambda k: P[k]
    U = "/pa/units/"
    sp = lambda p: {"spec_id": U + p + "/" + p.split("/")[-1] + ".json"}
    ty = lambda e: {"unit_types": e}
    um = {
      # names the engine looks up itself
      "BasicMetalExtractor": sp("land/metal_extractor"), "AdvancedMetalExtractor": sp("land/metal_extractor_adv"), "GeothermalPlant": sp("land/geothermal"),
      "ControlModule": sp("land/control_module"), "BasicVehicleFactory": sp("land/vehicle_factory"), "BasicBotFactory": sp("land/bot_factory"),
      "BasicAirFactory": sp("air/air_factory"), "BasicNavalFactory": sp("sea/naval_factory"), "OrbitalLauncher": sp("orbital/orbital_launcher"),
      # Harrow's own names
      "HwVehicleWorks2": sp("land/vehicle_factory_adv"), "HwBotWorks2": sp("land/bot_factory_adv"), "HwAirWorks2": sp("air/air_factory_adv"), "HwNavalWorks2": sp("sea/naval_factory_adv"),
      "HwPower": sp("land/energy_plant"), "HwPower2": sp("land/energy_plant_adv"), "HwRadar": sp("land/radar"), "HwFlakTower": sp("land/air_defense"), "HwGunTower": sp("land/laser_defense"),
      "HwSmallTower": sp("land/laser_defense_single"), "HwUmbrella": sp("orbital/ion_defense"), "HwPelter": sp("land/artillery_short"), "HwTorpedoTower": sp("sea/torpedo_launcher"), "HwMetalStore": sp("land/metal_storage"),
      "HwBotFab": sp("land/fabrication_bot"), "HwTankFab": sp("land/fabrication_vehicle"), "HwAirFab": sp("air/fabrication_aircraft"), "HwShipFab": sp("sea/fabrication_ship"),
      "HwBotFab2": sp("land/fabrication_bot_adv"), "HwTankFab2": sp("land/fabrication_vehicle_adv"), "HwAirFab2": sp("air/fabrication_aircraft_adv"), "HwShipFab2": sp("sea/fabrication_ship_adv"), "HwOrbitalFab": sp("orbital/orbital_fabrication_bot"),
      "HwDox": sp("land/assault_bot"), "HwSpark": sp("land/bot_tesla"), "HwGrenadier": sp("land/bot_grenadier"), "HwStinger": sp("land/bot_aa"),
      "HwAnt": sp("land/tank_light_laser"), "HwInferno": sp("land/tank_armor"), "HwSpinner": sp("land/aa_missile_vehicle"), "HwSkitter": sp("land/land_scout"), "HwDrifter": sp("land/tank_hover"), "HwStryker": sp("land/attack_vehicle"), "HwBoom": sp("land/bot_bomb"),
      "HwLeveler": sp("land/tank_laser_adv"), "HwVanguard": sp("land/tank_heavy_armor"), "HwSheller": sp("land/tank_heavy_mortar"), "HwStorm": sp("land/tank_flak"),
      "HwSlammer": sp("land/assault_bot_adv"), "HwFirefly": sp("air/air_scout"), "HwHummingbird": sp("air/fighter"), "HwBumblebee": sp("air/bomber"), "HwPhoenix": sp("air/fighter_adv"), "HwKestrel": sp("air/gunship"),
      "HwNarwhal": sp("sea/frigate"), "HwOrca": sp("sea/destroyer"), "HwBarracuda": sp("sea/attack_sub"), "HwLeviathan": sp("sea/battleship"),
      "HwGate": sp("land/teleporter"), "HwArkyd": sp("orbital/radar_satellite"), "HwAvenger": sp("orbital/orbital_fighter"),
      "HwSilo": sp("land/nuke_launcher"), "HwRocket": {"spec_id": U + "land/nuke_launcher/nuke_launcher_ammo.json"},
      "HwOrbitYard": sp("orbital/orbital_factory"), "HwBeam": sp("orbital/orbital_laser"),
      "HwCannon": sp("land/unit_cannon"), "HwShield": sp("land/anti_nuke_launcher"), "HwShieldRocket": {"spec_id": U + "land/anti_nuke_launcher/anti_nuke_launcher_ammo.json"},
      # sets
      "HwCommander": ty("Commander & Custom58" if O("races") else "Commander"), "HwFabs": ty("Fabber & Basic & Mobile & Custom58 - Orbital"), "HwFabs2": ty("Fabber & Advanced & Mobile & Custom58 - Orbital - SupportCommander"),
    }
    # --- conditions
    def t(test, **k): return dict(test_type=test, **k)
    yes = lambda n, **k: t(n, boolean=True, **k)
    no = lambda n, **k: t(n, boolean=False, **k)
    cnt = lambda e, op, n, wip=True: t("UnitCountOnPlanet", unit_type_string0=e, compare0=op, value0=n, boolean=wip)
    pool = lambda e, op, n: t("UnitPoolCount", unit_type_string0=e, compare0=op, value0=n, boolean=False)
    rat = lambda a, b, op, v: t("UnitRatioOnPlanet", unit_type_string0=a, unit_type_string1=b, compare0=op, value0=v)
    val = lambda n, op, v: t(n, compare0=op, value0=v)
    seen = lambda e: yes("HaveSeenEnemyUnits", unit_type_string0=e)
    place = lambda k: t("CanFindPlaceToBuild", string0=k)
    MEX = "Structure & MetalProduction"; PWR = "Structure & EnergyProduction"; FAC = "Factory & Construction & Basic & Structure - Orbital"; FAC2 = "Factory & Construction & Advanced & Structure - Orbital"
    LANDF = "Factory & Construction & Land & Structure - Orbital"; FAB = "Fabber & Basic & Mobile - Orbital"; FAB2 = "Fabber & Advanced & Mobile - Orbital"
    land, noland = yes("CanDeployLandFromBase"), no("CanDeployLandFromBase"); naval = yes("CanDeployNavalFromBase")
    EAIR = "Air & Mobile & Offense - Scout"
    SAFE = dict(influence_type="AntiSurface", compare_type="<", radius=20, value=40)
    def rules(ptype="FromBaseCenter", buf=1, near=None, apart=None, threat=True):
        r = dict(placement_type=ptype, buffer=buf); u = []
        if near: u.append(dict(unit_type_string=near[0], alliance="Ally", compare_type=">=", range=near[1], count=1))
        if apart: u.append(dict(unit_type_string=apart[0], alliance="Ally", compare_type="<", range=apart[1], count=apart[2] if len(apart) > 2 else 1))
        if u: r["unit_count_rules"] = u
        if threat: r["threat"] = dict(SAFE)
        return r
    ANY = ["HwCommander", "HwFabs", "HwFabs2"]; FANY = ["HwFabs", "HwFabs2"]; F1 = ["HwFabs"]; F2 = ["HwFabs2"]; COM = ["HwCommander"]
    def item(name, to, pri, who, conds, n=1, shared=None, lo=0, hi=0, sort="FromMainBase", place_rules=None, task=None):
        d = dict(name="Harrow " + name, instance_count=n, priority=pri, build_conditions=conds)
        if to: d["to_build"] = to
        if who: d["builders"] = who
        if shared: d["shared_instance_count"] = shared
        if lo: d["min_num_assisters"] = lo
        if hi: d["max_num_assisters"] = hi
        if sort and who and place_rules: d["base_sort"] = sort
        if place_rules: d["placement_rules"] = place_rules
        if task: d["task_type"] = task
        return d
    FACT = {"bot": "BasicBotFactory", "tank": "BasicVehicleFactory", "air": "BasicAirFactory", "sea": "BasicNavalFactory"}
    def factory(kind, name, pri, who, conds, hi=3, lo=None, n=1, shared=None):
        buf = O("sea_buf") if kind == "sea" else 5
        lo = O("fac_lo") if lo is None else lo; hi = max(hi, lo)
        return item(name, FACT[kind], pri, who, [c + [place(FACT[kind])] for c in conds], n=n, hi=hi, lo=lo, shared=shared, place_rules=rules("FromMainBaseCenter", buf))
    BF, VF, AF, NF = ("Factory & Basic & Bot & Structure", "Factory & Basic & Tank & Structure", "Factory & Basic & Air & Structure", "Factory & Basic & Naval & Structure")
    KIND = dict(bot=BF, tank=VF, air=AF); SEAB = ["HwCommander", "HwFabs", "HwFabs2"]
    f1 = O("first"); f2 = {"bot": "tank", "tank": "bot", "air": "tank"}[f1]
    eco = []
    # opening
    eco += [
      factory(f1, "Opening Works", 1000, ANY, [[cnt(FAC, "<", 1), land]]),
      factory("air", "Opening Works Air", 999, ANY, [[cnt(FAC, "<", 1)]]),
      item("Opening Mine", "BasicMetalExtractor", 990, ANY, [[cnt(MEX, "<", O("open_mex")), yes("CanFindMetalSpotToBuildBasic")]], n=4, shared="hw-mine", sort="FromBuilder", place_rules=rules(), task=O("mine_task") or None),
      item("Opening Power", "HwPower", 980, ANY, [[cnt(PWR, "<", O("open_pw")), place("HwPower")]], n=1, hi=2, shared="hw-power", place_rules=rules("FromMainBaseCenter")),
    ]
    if O("open_sea") or O("blue"): eco += [factory("sea", "Opening Works Sea", 1001, SEAB, [[cnt(FAC, "<", 1), noland, naval]])]
    if O("blue"): eco += [factory("sea", "Blue Sea Works", 870, SEAB, [[noland, naval, cnt(NF, ">=", 1), rat(FAC, MEX, "<", O("fac_per_mex")), cnt(FAC, "<", O("fac_max")), rat(AF, NF, ">=", 1.0 / O("blue"))], [noland, naval, cnt(NF, "<", 2), cnt(AF, ">=", 1), cnt(MEX, ">=", 4)]], shared="hw-works")]
    # power
    eco += [
      item("Power Emergency", "HwPower", 940, ANY, [[val("CurrentEnergyEfficiency", "<", O("pw_em_eff")), val("EnergyStorageFrac", "<", O("pw_em_st")), rat(PWR, MEX, "<", O("pw_cap")), place("HwPower")], [val("CurrentEnergyEfficiency", "<", 0.6), val("EnergyStorageFrac", "<", 0.05), place("HwPower")]], n=2, hi=3, shared="hw-power", place_rules=rules("FromMainBaseCenter")),
      item("Power Emergency 2", "HwPower2", 945, F2, [[val("EnergyStorageFrac", "<", 0.7), rat(PWR, MEX, "<", O("pw_cap")), place("HwPower2")]], n=2, lo=2, hi=6, shared="hw-power2", place_rules=rules("FromMainBaseCenter")),
    ] + ([item("Power Balance", "HwPower", 941, ANY, [[val("MetalStorageFrac", ">", O("bal_m")), val("EnergyStorageFrac", "<", O("bal_e")), rat(PWR, MEX, "<", O("bal_cap")), place("HwPower")]], n=O("bal_n"), hi=3, shared="hw-power-bal", place_rules=rules("FromMainBaseCenter"))] if O("bal") else []) + [
      item("Power Ahead", "HwPower", O("pw_pri"), ANY, [[rat(PWR, MEX, "<", O("pw_mex")), val("EnergyStorageFrac", "<", 0.8), cnt(MEX, ">=", 4), place("HwPower")]], n=1, hi=2, shared="hw-power", place_rules=rules("FromMainBaseCenter")),
      item("Geothermal", "GeothermalPlant", 870, ANY, [[yes("CanFindEnergySpotToBuild"), cnt(MEX, ">=", 6)]], n=2, hi=2, sort="FromBuilder", place_rules=rules(), task=O("mine_task") or None),
    ]
    # metal
    eco += [
      item("Mine", "BasicMetalExtractor", 860, F1, [[yes("CanFindMetalSpotToBuildBasic")]], n=O("mine_n"), shared="hw-mine", sort=O("mine_sort"), place_rules=rules(), task=O("mine_task") or None),
      item("Mine Commander", "BasicMetalExtractor", 850, COM, [[yes("CanFindMetalSpotToBuildBasic"), cnt(MEX, "<", 8)]], n=1, sort="FromBuilder", place_rules=rules(), task=O("mine_task") or None),
      item("Mine Veteran", "BasicMetalExtractor", 700, F2, [[yes("CanFindMetalSpotToBuildBasic")]], n=1, shared="hw-mine", sort="FromBuilder", place_rules=rules(), task=O("mine_task") or None),
    ]
    DEEPR = {1: None, 2: rules(buf=0), 3: rules(threat=False)}.get(O("deep_rule"), rules())
    if O("t2mex"): eco += [item("Deep Mine", "AdvancedMetalExtractor", 900, F2, [[yes("CanFindMetalSpotToBuildAdvanced"), cnt(FAC2, ">=", 1)]] if O("deep") else [[yes("CanFindMetalSpotToBuildAdvanced"), cnt(FAC2, ">=", 2)], [yes("CanFindMetalSpotToBuildAdvanced"), val("MetalStorageFrac", ">", 0.5)]], n=O("deep_n"), hi=O("deep_hi"), sort="FromBuilder", place_rules=DEEPR, task="AreaBuild" if O("deep_rule") == 4 else O("mine_task") or None)]
    if O("deep_com"): eco += [item("Deep Mine Commander", "AdvancedMetalExtractor", 872, COM, [[yes("CanFindMetalSpotToBuildAdvanced"), cnt(MEX, ">=", O("deep_com")), cnt(FAC, ">=", O("dc_fac")), val("MetalStorageFrac", ">", O("dc_m"))]], n=1, hi=O("dc_hi"), sort="FromBuilder", place_rules=rules(), task="AreaBuild" if O("com_area") else None)]
    # factories: a works for every so many extractors, sooner when metal is banked
    room = rat(FAC, MEX, "<", O("fac_per_mex")); cap = cnt(FAC, "<", O("fac_max"))
    bank = [val("MetalStorageFrac", ">", O("bank")), val("EnergyStorageFrac", ">", 0.2)]
    eco += [
      factory("air", "Air Works", 830, ANY, [[cnt(AF, "<", 1), cnt(FAC, ">=", 1), cnt(MEX, ">=", 4)]], shared="hw-works"),
      factory(f2, "Second Works", 825, ANY, [[cnt(KIND[f2], "<", 1), land, cnt(MEX, ">=", 6)]], shared="hw-works"),
      factory("tank", "Tank Works", 868, ANY, [[room, cap, land, rat(BF, VF, ">", O("heavy"))]], shared="hw-works"),
      factory("bot", "Bot Works", 868, ANY, [[room, cap, land, rat(BF, VF, "<=", O("heavy"))]], shared="hw-works"),
      factory("tank", "Tank Works Bank", 869, ANY, [bank + [cap, land, rat(BF, VF, ">", O("heavy")), rat(FAC, MEX, "<", O("fac_hot"))]], n=O("bank_n"), shared="hw-works-bank"),
      factory("bot", "Bot Works Bank", 869, ANY, [bank + [cap, land, rat(BF, VF, "<=", O("heavy")), rat(FAC, MEX, "<", O("fac_hot"))]], n=O("bank_n"), shared="hw-works-bank"),
      factory("air", "Air Works More", 815, ANY, [[room, cap, land, rat(AF, FAC, "<", O("air_more"))], [room, cap, noland] + ([rat(AF, NF, "<", 1.0 / O("blue"))] if O("blue") else [])], shared="hw-works"),
      factory("sea", "Sea Works", 818, ["HwCommander", "HwFabs", "HwFabs2"], [[naval, noland, cnt(NF, "<", 4), room, cnt(AF, ">=", 1)], [naval, seen("Naval & Mobile"), cnt(NF, "<", 2)]], shared="hw-works"),
    ]
    if O("cramp"):
        full = [no("CanFindMetalSpotToBuildBasic"), cnt(MEX, ">=", 5), cap, land]
        eco += [factory("tank", "Cramped Tank Works", 868, ANY, [full + [rat(FAC, MEX, "<", O("cramp")), rat(BF, VF, ">", O("heavy"))], bank + full + [rat(FAC, MEX, "<", O("cramp_hot")), rat(BF, VF, ">", O("heavy"))]], shared="hw-works"),
          factory("bot", "Cramped Bot Works", 868, ANY, [full + [rat(FAC, MEX, "<", O("cramp")), rat(BF, VF, "<=", O("heavy"))], bank + full + [rat(FAC, MEX, "<", O("cramp_hot")), rat(BF, VF, "<=", O("heavy"))]], shared="hw-works")]
    if O("water"): eco += [
      factory("air", "Isle Air Works", 868, ANY, [[noland, room, cap, rat(AF, NF, "<", 1.0 / O("blue")) if O("blue") else rat(AF, NF, "<=", 1.5)], [noland, no("CanDeployNavalFromBase"), room, cap]], shared="hw-works"),
      factory("sea", "Isle Sea Works", 868, ["HwCommander", "HwFabs", "HwFabs2"], [[noland, naval, room, cap, cnt(AF, ">=", 1), rat(AF, NF, ">", 1.5)]], shared="hw-works"),
      factory("air", "Isle Air Works Bank", 869, ANY, [[noland] + bank + [cap, rat(FAC, MEX, "<", O("fac_hot")), rat(AF, NF, "<", 1.0 / O("blue")) if O("blue") else rat(AF, NF, "<=", 1.5)], [noland, no("CanDeployNavalFromBase")] + bank + [cap, rat(FAC, MEX, "<", O("fac_hot"))]], shared="hw-works-bank"),
      factory("sea", "Isle Sea Works Bank", 869, ["HwCommander", "HwFabs", "HwFabs2"], [[noland, naval] + bank + [cap, cnt(AF, ">=", 1), rat(FAC, MEX, "<", O("fac_hot")), rat(AF, NF, ">=", 1.0 / O("blue")) if O("blue") else rat(AF, NF, ">", 1.5)]], shared="hw-works-bank"),
    ]
    if O("late"):
        flood = [val("MetalStorageFrac", ">", O("late_m")), val("EnergyStorageFrac", ">", 0.4), cnt(MEX, ">=", O("late_mex")), cnt(FAC, "<", O("late_cap")) if O("late_cap") else cap, land]
        eco += [factory("tank", "Late Tank Works", 869, ANY, [flood + [rat(BF, VF, ">", O("heavy"))]], n=O("late"), shared="hw-works-late"),
          factory("bot", "Late Bot Works", 869, ANY, [flood + [rat(BF, VF, "<=", O("heavy"))]], n=O("late"), shared="hw-works-late")]
    seaneed = lambda v: t("PlanetHighestEnemyArmyThreatRatio", string0="Naval", string1="Naval", compare0=">", value0=v)
    if O("sea"): eco += [factory("sea", "Sea Answer", 870, ["HwCommander", "HwFabs", "HwFabs2"], [[naval, seen("Naval & Mobile"), seaneed(O("sea_r")), cnt(MEX, ">=", 7), cnt(NF, "<", O("sea_max")), rat(NF, FAC, "<", 0.45)]], n=O("sea_n"), shared="hw-works-sea")]
    if O("fall_late"):
        spill = [val("MetalStorageFrac", ">", O("late_m")), val("EnergyStorageFrac", ">", 0.4), cnt(MEX, ">=", 7), cap, cnt("Factory & Basic & (Bot | Tank) & Structure", "<", O("fall"))]
        eco += [factory("sea", "Late Sea Works", 867, ["HwCommander", "HwFabs", "HwFabs2"], [[naval] + spill + [rat(NF, AF, "<=", 0.7)]], shared="hw-works-late"),
          factory("air", "Late Air Works", 866, ANY, [spill], shared="hw-works-late")]
    # no land works can be placed (little dry ground): air and sea works take the turn that the land works pass up
    LANDW = "Factory & Basic & (Bot | Tank) & Structure"
    if O("fall"):
        hot = [cap, rat(FAC, MEX, "<", O("fac_hot"))]
        eco += [
          factory("sea", "Fall Sea Works", 867, SEAB, [[naval] + bank + hot + [cnt(LANDW, "<", O("fall")), rat(NF, AF, "<=", 1.0)]], shared="hw-works-bank"),
          factory("air", "Fall Air Works", 866, ANY, [bank + hot + [cnt(LANDW, "<", O("fall"))]], shared="hw-works-bank"),
        ]
    # metal that only fliers, ships and the Commander can reach: a builder that finds no spot asks for an air works
    if O("drown"): eco += [
      factory("air", "Diver Works", 985, ANY, [[cnt(FAC, ">=", 1), cnt(AF, "<", 1), cnt(MEX, "<", 3), no("CanFindMetalSpotToBuildBasic")], [cnt(FAC, ">=", 1), cnt(AF, "<", 1), yes("BaseHasEmptyMetalSpotForBasic"), no("CanFindMetalSpotToBuildBasic")]]),
    ]
    if O("isle"): eco += [factory("bot", "Isle Yard", 867, ANY, [[noland, cnt(MEX, ">=", 6), cnt(BF, "<", 1)]], shared="hw-works"),
      factory("tank", "Isle Tank Yard", 866, ANY, [[noland, cnt(MEX, ">=", 9), cnt(VF, "<", O("isle"))]], shared="hw-works")]
    MASTER = {"HwVehicleWorks2": ["HwTankFab", "HwTankFab2"], "HwBotWorks2": ["HwBotFab", "HwBotFab2"], "HwAirWorks2": ["HwAirFab", "HwAirFab2"], "HwNavalWorks2": ["HwShipFab"]}
    if O("com_fac"): eco += [factory(k, "Commander " + k + " Works", 875, COM, [[cap, land, cnt(FAC, ">=", 1), rat(FAC, MEX, "<", O("fac_hot")), val("MetalStorageFrac", ">", 0.15), rat(BF, VF, ">" if k == "tank" else "<=", O("heavy"))]], shared="hw-works-com") for k in ("tank", "bot")]
    ADVG = [[cnt(MEX, ">=", O("adv_mex"))] if O("adv_mex") else []] + ([[cnt(MEX, ">=", O("adv_bank_mex")), val("MetalStorageFrac", ">", O("adv_bank")), val("EnergyStorageFrac", ">", 0.3)]] if O("adv_bank") else [])
    if O("adv_lead"): ADVG.append([cnt(MEX, ">=", O("adv_bank_mex")), t("PlanetHighestEnemyArmyThreatRatio", string0="AntiSurface", string1="AntiSurface", compare0="<", value0=O("adv_lead")), cnt("(Tank | Bot) & Land & Offense & Mobile & Custom58 - AirDefense - Scout", ">=", O("adv_lead_army"), False)])
    if O("adv_full"): ADVG.append([cnt(MEX, ">=", O("adv_full")), yes("UnableToExpand")])
    def adv(key, name, pri, conds, n=1): return item(name, key, pri, MASTER[key], [c + g + [place(key)] for c in conds for g in ADVG], n=n, lo=O('adv_lo'), hi=8, shared="hw-works2", place_rules=rules("FromMainBaseCenter", 5))
    rich = yes("HaveEcoForAdvanced")
    VF2, AF2, NF2 = "Factory & Advanced & Tank & Structure", "Factory & Advanced & Air & Structure", "Factory & Advanced & Naval & Structure"
    eco += [
      adv("HwVehicleWorks2", "Heavy Works", 865, [[rich, land, cnt(VF2, "<", 1), cnt(VF, ">=", 1)]]),
      adv("HwVehicleWorks2", "Heavy Works More", 835, [[rich, land, cnt(VF2, "<", O("adv_fac")), cnt(VF2, ">=", 1, False), cnt(FAB2, ">=", 2), val("MetalStorageFrac", ">", O("adv_metal"))]] + ([[rich, land, cnt(VF2, "<", 2), cnt(VF2, ">=", 1, False), cnt(FAB2, ">=", 2), cnt(MEX, ">=", O("more_mex"))]] if O("more_mex") else [])),
      adv("HwAirWorks2", "High Works", 864, [[rich, noland, cnt(AF2, "<", 2), cnt(AF, ">=", 2)]] + ([[rich, cnt("Factory & Basic & (Bot | Tank) & Structure", "<", O("fall")), cnt(FAC2, "<", 1), cnt(AF, ">=", 2)]] if O("wet") else [])),
      adv("HwNavalWorks2", "Deep Works", 866 if O("sea") else 863, [[rich, noland, naval, cnt(NF2, "<", 1), cnt(NF, ">=", 1)]] + ([[rich, naval, seen("Naval & Mobile"), seaneed(O("sea_r")), cnt(NF2, "<", 2), cnt(NF, ">=", 1)]] if O("sea") else [])),
    ]
    # a flood of metal buys heavier works
    if O("sink"): eco += [adv("HwVehicleWorks2", "Sink Heavy Works", 903, [[rich, land, val("MetalStorageFrac", ">", O("sink_m")), val("EnergyStorageFrac", ">", 0.3), cnt(VF2, ">=", 1, False), cnt(VF2, "<", O("sink_adv"))]], n=O("sink"))]
    if O("sink"): eco[-1]["shared_instance_count"] = "hw-sink"
    # little dry ground: once the first works stand, ships before aircraft
    if O("shore"): eco += [factory("sea", "Shore Works", 871, SEAB, [[naval, land, cnt(NF, "<", 1), cnt(FAC, ">=", O("shore_fac")), cnt(MEX, ">=", O("shore"))]], shared="hw-works-shore")]
    if O("sea2"): eco += [factory("sea", "Wet Sea Works", 868, SEAB, [[naval, cnt("Factory & Basic & (Bot | Tank) & Structure", "<", 2), cnt(FAC, ">=", 1), room, cap, rat(NF, AF, "<", O("sea2_r"))]], n=O("sea2"), shared="hw-works-wet")]
    CANN = "Structure & Factory & Artillery & Advanced"
    HOME = "(Tank | Bot) & Land & Offense & Mobile & Custom58 - AirDefense - Scout"
    ruling = [val("PlanetCount", ">=", 2), t("PlanetHighestEnemyArmyThreatRatio", string0="AntiSurface", string1="AntiSurface", compare0="<", value0=O("won")), cnt(HOME, ">=", O("won_army"), False)]
    if O("won_cannon"): eco += [item("Cannon Won", "HwCannon", 901, F2, [ruling + [rich, cnt(CANN, "<", O("won_cannon")), place("HwCannon")]], n=1, lo=1, hi=6, place_rules=rules("FromMainBaseCenter", 4))]
    if O("won_silo"): eco += [item("Silo Won", "HwSilo", 902, F2, [ruling + [rich, cnt("Structure & Nuke", "<", O("won_silo")), place("HwSilo")]], n=2, lo=2, hi=8, place_rules=rules("FromMainBaseCenter", 4))]
    if O("won_shield"): eco += [item("Shield Won", "HwShield", 903, F2, [ruling + [rich, cnt("Structure & NukeDefense", "<", O("won_shield")), place("HwShield")]], n=1, lo=2, hi=8, place_rules=rules("FromMainBaseCenter", 3))]
    if O("cannon"): eco += [item("Cannon", "HwCannon", 901, F2, [[val("PlanetCount", ">=", 2), rich, no("EnemySurfacePresenceOnPlanet"), cnt(CANN, "<", O("cannon")), place("HwCannon")]], n=1, lo=1, hi=6, place_rules=rules("FromMainBaseCenter", 4))]
    # the land is won and the enemy still stands: it has gone to the water
    if O("swim"):
        SARMY = "(Tank | Bot) & Land & Offense & Mobile & Custom58 - AirDefense - Scout"
        afloat = [naval, yes("EnemySurfacePresenceOnPlanet"), t("PlanetHighestEnemyArmyThreatRatio", string0="AntiSurface", string1="AntiSurface", compare0="<", value0=O("swim_r")), cnt(SARMY, ">=", O("swim_army"), False)]
        eco += [factory("sea", "Swim Works", 871, SEAB if O("fall") else ANY, [afloat + [cnt(NF, "<", 2 + O("swim"))]], n=O("swim"), shared="hw-works-swim"),
          factory("air", "Swim Air Works", 870, ANY, [afloat + [cnt(AF, "<", 2 + O("swim"))]], shared="hw-works-swim-air"),
          adv("HwNavalWorks2", "Swim Deep Works", 872, [[rich] + afloat + [cnt(NF2, "<", 1), cnt(NF, ">=", 1)]])]
    # other planets: a pad, an orbital fabber that lands and raises a gate, then hands and hosts through the gates
    TELE = "Structure & Teleporter"; OFAB = "Orbital & Fabber & Mobile"; PAD = "Orbital & Factory & Basic & Structure"
    if O("space"):
        off, OF = yes("PlanetWithoutPresence"), ["HwOrbitalFab"]
        eco += [
          item("Pad", "OrbitalLauncher", 871, ANY, [
            [off, cnt(PAD, "<", 1), no("EnemySurfacePresenceOnPlanet"), cnt(MEX, ">=", 12), cnt(FAC, ">=", 4), place("OrbitalLauncher")],
            [off, cnt(PAD, "<", 1), cnt(MEX, ">=", O("pad_mex")), cnt(FAC, ">=", O("pad_fac")), place("OrbitalLauncher")]]
            + ([[off, cnt(PAD, "<", 1), cnt(MEX, ">=", 6), cnt(FAC, ">=", O("crowd_fac")), yes("UnableToExpand") if O("crowd") > 1 else no("CanFindMetalSpotToBuildBasic")] + ([t("PlanetHighestEnemyArmyThreatRatio", string0="AntiSurface", string1="AntiSurface", compare0="<", value0=O("crowd_safe"))] if O("crowd_safe") else []) + [place("OrbitalLauncher")]] if O("crowd") else []), hi=4, place_rules=rules("FromMainBaseCenter", 4)),
          item("Settle", None, 1010, OF, [[off, cnt(FAC, ">=", 1, False), t("UnitCountInCelestialTransit", unit_type_string0=OFAB, compare0="<", value0=O("settle_n"))], [off, cnt(TELE, ">=", 1, False), t("UnitCountInCelestialTransit", unit_type_string0=OFAB, compare0="<", value0=O("settle_n"))]], n=1, sort=None, task="OrbitalFabberMoveToPlanet"),
          item("Gate Away", "HwGate", 1005, OF, [[cnt(TELE, "<", 1), cnt(FAC, "<", 1), place("HwGate")]], place_rules=rules("FromMainBaseCenter", 4)),
          item("Gate", "HwGate", 872, ANY + OF, [[yes("PresenceOnOtherPlanet"), cnt(TELE, "<", 1), place("HwGate")], [t("UnitCountInCelestialTransit", unit_type_string0=OFAB, compare0=">=", value0=1), cnt(TELE, "<", 1), place("HwGate")]], hi=3, place_rules=rules("FromMainBaseCenter", 4)),
          item("Step Through", None, 995, F1, [[yes("PlanetWithoutFabberWithTeleporter"), cnt(TELE, ">=", 1, False), cnt(FAB, ">=", 4)]], n=2, sort=None, task="TeleportFabberToPlanet"),
          item("Mine Orbital", "BasicMetalExtractor", 700, OF, [[yes("CanFindMetalSpotToBuildBasic")]], n=1, shared="hw-mine", sort="FromBuilder", place_rules=rules()),
        ]
        GATES = t("UnitCount", unit_type_string0=TELE, compare0=">=", value0=2, boolean=False)
        # an orbital fabber parked beside a new gate counts as that planet's fabber, so the test above stays false: this one asks who holds the planet
        if O("step2"): eco += [item("Step Follow", None, 994, F1, [[off, GATES, cnt(TELE, ">=", 1, False), cnt(FAB, ">=", 4)]], n=O("step2"), sort=None, task="TeleportFabberToPlanet")]
        # the home gate above everything but the far one, as soon as any gate stands (2: raise it with the pad)
        if O("gate_any"):
            there = t("UnitCount", unit_type_string0=TELE, compare0=">=", value0=1, boolean=False)
            eco += [item("Gate Home", "HwGate", O("gate_pri"), ANY, [[there, cnt(TELE, "<", 1), place("HwGate")]] + ([[off, cnt(PAD, ">=", 1, False), cnt(TELE, "<", 1), place("HwGate")]] if O("gate_any") > 1 else []), n=1, hi=4, place_rules=rules("FromMainBaseCenter", 4))]
        if O("com_away"): eco += [item("Commander Away", None, 1020, COM, [[yes("WantCommanderOffPlanetByTeleporter"), GATES, cnt(TELE, ">=", 1, False)]], n=1, sort=None, task="TeleportFabberToPlanet")]
        # orbit is a front of its own: pads that come back when lost, a yard for the beams, and fighters to hold the sky
        AIRLESS = "Orbital & Mobile & Offense"; YARD = "Orbital & Factory & Advanced & Structure"; BEAM = "Orbital & LaserPlatform & Mobile"
        if O("pads"): eco += [item("Pad Field", "OrbitalLauncher", 873, ANY, [
            [val("PlanetCount", ">=", 2), seen(AIRLESS), cnt(PAD, "<", max(1, O("pads") // 2)), cnt(MEX, ">=", 8), place("OrbitalLauncher")],
            [val("PlanetCount", ">=", 2), cnt(PAD, ">=", 1, False), cnt(PAD, "<", O("pads")), cnt(MEX, ">=", O("pads_mex")), val("MetalStorageFrac", ">", 0.3), place("OrbitalLauncher")]], n=1, hi=4, place_rules=rules("FromMainBaseCenter", 4))]
        if O("won_sky"): eco += [item("Pad Won", "OrbitalLauncher", 904, ANY, [ruling + [cnt(PAD, "<", 3), place("OrbitalLauncher")]], n=1, hi=4, place_rules=rules("FromMainBaseCenter", 4))]
        if O("won_yard"): eco += [item("Orbit Yard Won", "HwOrbitYard", 1000, OF, [ruling + [cnt(YARD, "<", O("won_yard")), place("HwOrbitYard")]], n=1, hi=4, place_rules=rules("FromMainBaseCenter", 4, threat=False))]
        if O("yard"): eco += [item("Orbit Yard", "HwOrbitYard", O("yard_pri"), OF, [[cnt(YARD, "<", O("yard")), cnt(MEX, ">=", O("pads_mex")), val("MetalStorageFrac", ">", 0.2), place("HwOrbitYard")]], n=1, hi=2, place_rules=rules("FromMainBaseCenter", 4, threat=False))]
    # energy that follows storage and not the extractor count: advanced extractors pay three times a basic one
    if O("grid"): eco += [
      item("Grid Heavy", "HwPower2", 902, F2, [[cnt(FAC2, ">=", 1, False), val("EnergyStorageFrac", "<", O("grid_e")), val("MetalStorageFrac", ">", 0.05), place("HwPower2")]], n=O("grid"), lo=1, hi=8, shared="hw-grid2", place_rules=rules("FromMainBaseCenter")),
      item("Grid", "HwPower", 942, ANY, [[cnt(FAC2, ">=", 1, False), val("EnergyStorageFrac", "<", 0.6 * O("grid_e")), val("MetalStorageFrac", ">", 0.25), place("HwPower")]], n=1 + O("grid"), hi=2, shared="hw-grid", place_rules=rules("FromMainBaseCenter")),
    ]
    if O("umb"): eco += [item("Umbrella Field", "HwUmbrella", 846, ANY, [[seen("Orbital & Mobile & Offense"), rat("Structure & OrbitalDefense", FAC, "<", O("umb")), cnt("Structure & OrbitalDefense", "<", O("umb_max")), place("HwUmbrella")]], n=2, hi=2, shared="hw-umb", place_rules=rules("FromMainBaseCenter", 1, near=(FAC + " | Commander", 70), apart=("Structure & OrbitalDefense", 45)))]
    if O("anti2"): eco += [item("Shield Early", "HwShield", 899, F2, [[rich, val("PlanetCount", ">=", 2), cnt(MEX, ">=", O("anti2")), cnt("Structure & NukeDefense", "<", 1), place("HwShield")]], n=1, lo=2, hi=6, place_rules=rules("FromMainBaseCenter", 3))]
    if O("anti"): eco += [item("Shield", "HwShield", 899, F2, [[rich, seen("Structure & Nuke"), cnt("Structure & NukeDefense", "<", O("anti")), place("HwShield")], [rich, cnt(MEX, ">=", O("anti_mex")), no("EnemySurfacePresenceOnPlanet"), cnt("Structure & NukeDefense", "<", O("anti")), place("HwShield")]], n=1, lo=2, hi=6, place_rules=rules("FromMainBaseCenter", 3))]
    # eyes and towers
    eco += [
      item("Radar", "HwRadar", 800, FANY, [[cnt("Structure & Radar", "<", 1), cnt(MEX, ">=", 6), place("HwRadar")]], hi=1, place_rules=rules("FromMainBaseCenter", 2)),
      item("Radar Field", "HwRadar", 500, F1 + F2, [[cnt(MEX, ">=", O("radar_mex")), val("CurrentEnergyEfficiency", ">", 1), place("HwRadar")]], sort="FromBuilder", place_rules=rules("FromBaseCenter", 2, apart=("Structure & Radar", 190))),
      item("Flak First", "HwFlakTower", 845, ANY, [[seen(EAIR), cnt("Structure & AirDefense", "<", O("flak_n")), place("HwFlakTower")]], n=1, hi=1, shared="hw-flak", place_rules=rules("FromMainBaseCenter", 1, near=(FAC, 60), apart=("Structure & AirDefense", 45))),
      item("Flak Field", "HwFlakTower", 780, ANY, [[seen(EAIR), rat("Structure & AirDefense", MEX, "<", O("flak")), place("HwFlakTower")]], n=2, shared="hw-flak", sort="FromBuilder", place_rules=rules("FromBaseCenter", 1, near=("Structure & Economy", 40), apart=("Structure & AirDefense", 80))),
      item("Gun Field", "HwGunTower" if O("guntow") else "HwSmallTower", O("tow_pri"), F1, [[cnt(MEX, ">=", 6), rat("Structure & SurfaceDefense", MEX, "<", O("tower")), place("HwGunTower" if O("guntow") else "HwSmallTower")]], n=1, sort="FromBuilder", place_rules=rules("FromBasePerimeter", 1, near=(MEX, 40), apart=("Structure & SurfaceDefense", O("tower_gap")))),
      item("Umbrella", "HwUmbrella", 790, ANY, [[seen("Orbital & Mobile & Offense"), cnt("Structure & OrbitalDefense", "<", 4), place("HwUmbrella")]], hi=2, place_rules=rules("FromMainBaseCenter", 1, apart=("Structure & OrbitalDefense", 60))),
    ]
    # idle hands
    eco += [item("Lend a Hand", None, 5, ANY, [[val("EnergyStorageFrac", ">", 0.1)] + ([no("BaseThreatened")] if O("lend") else [])], n=-1, task="BuilderAssist")]

    # --- factories
    def make(name, key, pri, who, conds, n=-1, shared=None): return item(name, key, pri, who, conds, n=n, shared=shared, sort=None)
    B, V, A, S = ["BasicBotFactory"], ["BasicVehicleFactory"], ["BasicAirFactory"], ["BasicNavalFactory"]
    free = yes("BaseHasEmptyMetalSpotForBasic")
    more = lambda n: [cnt(FAB, "<", n)]
    LFAB = "Fabber & Basic & Mobile & Land"; AFAB = "Fabber & Basic & Mobile & Air"
    works = []
    afloat1 = [cnt("Naval & Mobile & Offense", ">=", O("sea_open"))] if O("sea_open") else []
    for w, k, nm in ((B, "HwBotFab", "Bot"), (V, "HwTankFab", "Tank")):
        few = [cnt("Fabber & Basic & Mobile & Bot", "<", O("bfab"))] if O("bfab") and nm == "Bot" else []
        works += [make(nm + " Hands Early", k, 500, w, [more(O("fab_free")) + few, more(O("fab_early")) + [no("UnableToExpand")] + few] if O("fab_free") else [more(O("fab_early")) + few]),
                  make(nm + " Hands", k, 440, w, [more(O("fab_max")) + [rat(FAB, MEX, "<", 0.6)] + ([no("UnableToExpand")] if O("fab_free") else []) + few], n=1)]
    if O("land_fab"): works += [make(nm + " Hands Kept", k, 442, w, [[land, cnt(LFAB, "<", O("land_fab"))]], n=1) for w, k, nm in ((B, "HwBotFab", "Bot"), (V, "HwTankFab", "Tank"))]
    if O("vfab"): works += [make("Tank Hands Master", "HwTankFab", 505, V, [[cnt("Fabber & Basic & Mobile & Tank", "<", O("vfab")), cnt(MEX, ">=", O("vfab_mex"))]], n=1)]
    split = (lambda gs: [x + g for g in gs for x in ([land], [no("CanDeployNavalFromBase")])] + [[noland, naval, cnt(AFAB, "<", O("blue_fab"))]]) if O("blue") else (lambda gs: gs)
    works += [make("Air Hands", "HwAirFab", 500, A, split([[cnt(AFAB, "<", O("air_fab"))]] + ([[cnt("Factory & Basic & (Bot | Tank) & Structure", "<", 1), cnt(AFAB, "<", O("wet_fab")), cnt(MEX, ">=", 6)]] if O("wet") else [])), n=1), ] + ([make("Air Divers", "HwAirFab", 499, A, split([[cnt(AFAB, "<", O("dive")), yes("BaseHasEmptyMetalSpotForBasic"), rat(AFAB, MEX, "<", 0.6)] + ([cnt("Mobile & Offense - Commander", ">=", O("dive_open"))] if O("dive_open") else []), [cnt(MEX, "<", 3), cnt(AFAB, "<", 6)]]), n=2)] if O("drown") else []) + [make("Sea Hands", "HwShipFab", 500, S, ([[cnt("Fabber & Naval & Mobile", "<", 1)], [cnt("Fabber & Naval & Mobile", "<", 2)] + afloat1] if O("sea_open") else [[cnt("Fabber & Naval & Mobile", "<", 2)]]) + ([[cnt("Factory & Basic & (Bot | Tank) & Structure", "<", 2), cnt("Fabber & Naval & Mobile", "<", O("sea_fab"))] + afloat1] if O("sea_fab") > 2 else []) + ([[noland, cnt("Fabber & Naval & Mobile", "<", 4)] + afloat1] if O("water") else []), n=1)]
    airneed = lambda v: t("PlanetHighestEnemyArmyThreatRatio", string0="Air", string1="AntiAir", compare0=">", value0=v)
    TANKS = "Tank & Mobile & Offense & Land - AirDefense - Scout"; BOTS = "Bot & Mobile & Offense & Land - AirDefense"
    AAW = "Mobile & Land & AirDefense"; ARMY = "Mobile & Land & Offense"
    works += [
      make("Skitter", "HwSkitter", 460, V, [[cnt("Scout & Land & Mobile", "<", O("eyes_land"))]], n=1),
      make("Firefly", "HwFirefly", 510, A, [[cnt("Scout & Air & Mobile", "<", O("eyes"))]], n=1),
    ] + ([
      make("Hummingbird Sky", "HwHummingbird", 505, A, [[airneed(O("aa_ratio"))]]),
      make("Spinner Sky", "HwSpinner", 435, V, [[airneed(O("aa_ratio")), rat(AAW, ARMY, "<", 0.25)], [airneed(O("aa_panic")), rat(AAW, ARMY, "<", 0.5)]], n=3, shared="hw-aa"),
      make("Stinger Sky", "HwStinger", 435, B, [[airneed(O("aa_panic")), rat(AAW, ARMY, "<", 0.3)]], n=2, shared="hw-aa"),
    ] if O("aa") else []) + [
      make("Spinner", "HwSpinner", 430, V, [[seen(EAIR), rat(AAW, ARMY, "<", 0.12)]], n=2, shared="hw-aa"),
      make("Stinger", "HwStinger", 430, B, [[seen(EAIR), rat(AAW, ARMY, "<", 0.08)]], n=2, shared="hw-aa"),
      make("Inferno", "HwInferno", 400, V, [[rat("Tank & Heavy & Basic & Mobile", TANKS, "<", O("inferno"))]]),
    ] + ([make("Stryker", "HwStryker", 401, V, [[rat("Vehicle & Tank & Offense & Mobile - Scout - AirDefense", TANKS, "<", O("stryker"))]])] if O("stryker") else []) + ([make("Boom", "HwBoom", 403, B, [[rat("Bot & SelfDestruct & Mobile", BOTS, "<", O("boom"))]])] if O("boom") else []) + [
      make("Ant", "HwAnt", 390, V, [[cnt("Commander", ">=", 0)]]),
      make("Grenadier", "HwGrenadier", 402, B, [[rat("Bot & Artillery & Basic & Mobile", BOTS, "<", O("gren"))]]),
      make("Spark", "HwSpark", 400, B, [[rat("Bot & Heavy & Basic & Mobile", BOTS, "<", O("spark"))]]),
    ] + ([make("Dox Reiver", "HwDox", 405, B, [[cnt("Bot & Land & Offense & Basic & Mobile - AirDefense - Heavy - Artillery - SelfDestruct", "<", O("raid"))]])] if O("raid") else []) + [
      make("Dox", "HwDox", 390, B, [[cnt("Commander", ">=", 0)]]),
      make("Hummingbird", "HwHummingbird", 420, A, [[seen(EAIR), cnt("Fighter & Air & Mobile", "<", 8)], [cnt("Fighter & Air & Mobile", "<", 2)], [seen(EAIR), rat("Fighter & Air & Mobile", "Bomber & Air & Mobile", "<", 1.0)]]),
    ]
    if O("isle"): works += [make("Drifter", "HwDrifter", 406, V, [[noland]])]
    if O("bombers"): works += [make("Bumblebee", "HwBumblebee", 400, A, [[cnt("Commander", ">=", 0)]])]
    works += [
      make("Narwhal", "HwNarwhal", 400, S, [[rat("Naval & AirDefense & Mobile & Basic", "Naval & Mobile & Offense", "<", O("frig"))]]),
      make("Barracuda", "HwBarracuda", 395, S, [[rat("Sub & Naval & Mobile", "Naval & Mobile & Offense", "<", O("subs"))]]),
      make("Orca", "HwOrca", 390, S, [[cnt("Commander", ">=", 0)]]),
    ]
    V2, A2, S2 = ["HwVehicleWorks2"], ["HwAirWorks2"], ["HwNavalWorks2"]
    T2 = "Tank & Advanced & Mobile & Offense & Land"
    works += [
      make("Heavy Hands", "HwTankFab2", 500, V2, [[cnt(FAB2, "<", O("hands2"))], [cnt(FAB2, "<", 2 * O("hands2")), rat(FAB2, FAC2, "<", 1.5)]], n=1),
      make("High Hands", "HwAirFab2", 500, A2, [[cnt(FAB2, "<", 2)]], n=1),
    ] + ([make("Deep Hands", "HwShipFab2", 500, S2, [[cnt(FAB2, "<", 2)]], n=1)] if O("wet") else []) + [
      make("Storm", "HwStorm", 430, V2, [[seen(EAIR), rat("Tank & Advanced & AirDefense & Mobile", T2, "<", 0.1)]], n=1),
      make("Vanguard", "HwVanguard", 410, V2, [[rat("Tank & Heavy & Advanced & Mobile", T2, "<", O("van"))]]),
      make("Leveler", "HwLeveler", 400, V2, [[cnt("Commander", ">=", 0)]]),
      make("Phoenix", "HwPhoenix", 410, A2, [[rat("Fighter & Advanced & Mobile", "Gunship & Mobile", "<", 0.5)]]),
      make("Kestrel", "HwKestrel", 400, A2, [[cnt("Commander", ">=", 0)]]),
      make("Leviathan", "HwLeviathan", 400, S2, [[cnt("Commander", ">=", 0)]]),
    ]

    if O("space"): works += [make("Orbital Hands", "HwOrbitalFab", 500, ["OrbitalLauncher"], [[yes("PlanetWithoutPresence"), t("UnitCount", unit_type_string0=OFAB, compare0="<", value0=1 + O("settle_n"), boolean=True)]], n=1)]

    if O("anti") or O("won_shield"): works += [make("Shield Rocket", "HwShieldRocket", 500, ["HwShield"], [[yes("FactoryHasOpenSlot", string0="harrow-shield")]])]
    if O("sky"): works += [make("Avenger", "HwAvenger", 450, ["OrbitalLauncher"], [[yes("EnemyOrbitalPresenceOnPlanet"), cnt("Orbital & Fighter & Mobile", "<", O("sky"))]])]
    if O("pads"): works += [make("Avenger Fleet", "HwAvenger", 440, ["OrbitalLauncher"], [[t("UnitCount", unit_type_string0="Orbital & Fighter & Basic & Mobile", compare0="<", value0=O("fleet_sky"), boolean=True), val("MetalStorageFrac", ">", 0.15)]])]
    if O("won_sky"): works += [make("Avenger Won", "HwAvenger", 445, ["OrbitalLauncher"], [ruling + [t("UnitCount", unit_type_string0="Orbital & Fighter & Basic & Mobile", compare0="<", value0=O("won_sky"), boolean=True)]])]
    if O("won_yard"): works += [make("Beam Won", "HwBeam", 520, ["HwOrbitYard"], [[t("UnitCount", unit_type_string0="Orbital & LaserPlatform & Mobile", compare0="<", value0=O("lasers"), boolean=True)]], n=4),
      make("Orbital Hands Won", "HwOrbitalFab", 501, ["OrbitalLauncher"], [ruling + [cnt("Orbital & Factory & Advanced & Structure", "<", O("won_yard")), cnt("Orbital & Fabber & Mobile", "<", 1)]], n=1)]
    if O("yard"): works += [make("Beam", "HwBeam", 520, ["HwOrbitYard"], [[t("UnitCount", unit_type_string0="Orbital & LaserPlatform & Mobile", compare0="<", value0=O("lasers"), boolean=True)]], n=2), make("Avenger Yard", "HwAvenger", 450, ["HwOrbitYard"], [[t("UnitCount", unit_type_string0="Orbital & Fighter & Basic & Mobile", compare0="<", value0=O("fleet_sky"), boolean=True)]]),
      make("Orbital Hands Yard", "HwOrbitalFab", 501, ["OrbitalLauncher"], [[cnt("Orbital & Factory & Advanced & Structure", "<", O("yard")), cnt(MEX, ">=", O("pads_mex")), cnt("Orbital & Fabber & Mobile", "<", 1)]], n=1)]
    if O("cannon") or O("won_cannon"): works += [make("Volley Slammer", "HwSlammer", 520, ["HwCannon"], [[cnt("Commander", ">=", 0)]]), make("Volley Inferno", "HwInferno", 500, ["HwCannon"], [[cnt("Commander", ">=", 0)]])]
    if O("recon"): works += [make("Arkyd", "HwArkyd", 470, ["OrbitalLauncher"], [[val("PlanetCount", ">=", 2), t("UnitCount", unit_type_string0="Orbital & Recon & Mobile", compare0="<", value0=O("recon"), boolean=True)]], n=1)]
    # --- parity: with a land army over the floor and well ahead of the enemy's known one, hold basic land production and grow
    if O("par"):
        LARMY = "(Tank | Bot) & Land & Offense & Mobile & Custom58 - AirDefense - Scout"
        lead = lambda op: t("PlanetHighestEnemyArmyThreatRatio", string0="AntiSurface", string1="AntiSurface", compare0=op, value0=O("par"))
        calm = [lead("<"), cnt(LARMY, ">=", O("par_floor"), False)]
        busy = [[lead(">=")], [cnt(LARMY, "<", O("par_floor"), False)], [val("MetalStorageFrac", ">", O("par_spill"))]]
        HOLD = {"Ant", "Inferno", "Stryker", "Grenadier", "Spark", "Dox", "Dox Reiver", "Boom"}; HOLDW = {"Tank Works Bank", "Bot Works Bank", "Late Tank Works", "Late Bot Works"}
        for it in works + eco:
            nm = it["name"][7:]
            if nm in HOLD or nm in HOLDW: it["build_conditions"] = [g + b for g in it["build_conditions"] for b in busy]
            if nm == "Heavy Hands": it["build_conditions"].append(calm + [cnt(FAB2, "<", O("par_hands"))])
        eco += [adv("HwVehicleWorks2", "Calm Heavy Works", 866, [calm + [rich, land, cnt(VF2, ">=", 1, False), cnt(VF2, "<", 1 + O("par_works"))]]),
          item("Calm Deep Mine", "AdvancedMetalExtractor", 899, F2, [calm + [yes("CanFindMetalSpotToBuildAdvanced")]], n=O("par_deep"), hi=2, sort="FromBuilder", place_rules=rules(), task="AreaBuild" if O("calm_area") else None)]
        if O("par_fab"):
            for w, k, nm in ((B, "HwBotFab", "Bot"), (V, "HwTankFab", "Tank")): works += [make(nm + " Hands Calm", k, 441, w, [calm + more(O("par_fab")) + [rat(FAB, MEX, "<", 0.8)]], n=1)]

    if O("won_hold"):
        HOLD = {"Ant", "Inferno", "Stryker", "Grenadier", "Spark", "Dox", "Dox Reiver", "Boom"}; HOLDW = {"Tank Works Bank", "Bot Works Bank", "Late Tank Works", "Late Bot Works", "Sink Heavy Works"}
        busy = [[val("PlanetCount", "<", 2)], [t("PlanetHighestEnemyArmyThreatRatio", string0="AntiSurface", string1="AntiSurface", compare0=">=", value0=O("won"))], [cnt(HOME, "<", O("won_army") + O("won_hold"), False)], [val("MetalStorageFrac", ">", 0.85)]]
        for it in works + eco:
            if it["name"][7:] in HOLD | HOLDW: it["build_conditions"] = [g + b for g in it["build_conditions"] for b in busy]
    # --- a silo: ends a game that the land army cannot finish
    if O("float_silo"):
        rich_now = [rich, cnt(FAB2, ">=", 1, False), val("MetalStorageFrac", ">", O("sink_m")), val("EnergyStorageFrac", ">", 0.3), cnt("Structure & Nuke", "<", O("float_silo")), place("HwSilo")]
        eco += [item("Silo Float", "HwSilo", 904, F2, [rich_now], n=1, lo=1, hi=6, place_rules=rules("FromMainBaseCenter", 4))]
        if not O("silo") and not O("won_silo"): works += [make("Rocket", "HwRocket", 500, ["HwSilo"], [[yes("FactoryHasOpenSlot", string0="harrow-silo")]])]
    if O("won_silo"): works += [make("Rocket", "HwRocket", 500, ["HwSilo"], [[yes("FactoryHasOpenSlot", string0="harrow-silo")]])]
    if O("silo"):
        ready = [rich, cnt(FAB2, ">=", O("silo_fab"), False), cnt("Structure & Nuke", "<", O("silo")), cnt(MEX, ">=", O("silo_mex")), place("HwSilo")]
        ARMED = "(Tank | Bot) & Land & Offense & Mobile & Custom58 - AirDefense - Scout"
        safe = t("PlanetHighestEnemyArmyThreatRatio", string0="AntiSurface", string1="AntiSurface", compare0="<", value0=0.7)
        eco += [item("Silo", "HwSilo", O("silo_pri"), F2, [ready + ([safe, cnt(ARMED, ">=", O("silo_army"), False)] if O("silo_calm") else [])], n=1, lo=2, hi=6, place_rules=rules("FromMainBaseCenter", 4))]
        works += [make("Rocket", "HwRocket", 500, ["HwSilo"], [[yes("FactoryHasOpenSlot", string0="harrow-silo")]])]

    # --- platoons
    M = " & Mobile" if O("races") else " & Mobile & Custom58"   # every faction's units have the same roles
    row = lambda e, lo, hi, sq: dict(unit_types=e, min_count=lo, max_count=hi, squad=sq)
    line = "(Tank | Bot) & Land & Offense" + M + " - AirDefense - Scout - Heavy - Artillery - SelfDestruct"
    slow = "(Tank | Bot) & Land & Offense & Heavy" + M; guns = "(Tank | Bot) & Land & Offense & Artillery" + M; flak = "Land & AirDefense" + M
    def army(n, top): return dict(units=[row(line, 0, top, "General"), row(slow, 0, top, O("close")), row(guns, 0, top // 2, "Artillery"), row(flak, 0, max(2, top // 8), "Escort"), row("Bot & SelfDestruct" + M, 0, top, "Suicide")])
    fighters, bombers, guns_air = "Fighter & Air" + M, "Bomber & Air" + M, "Gunship & Air" + M
    tpl = {
      "HarrowBand": army(O("att_min"), 30), "HarrowHost": army(O("att_mid"), 70), "HarrowHorde": army(O("att_big"), 160),
      "HarrowReivers": dict(units=[row("Bot & Land & Offense & Basic" + M + " - AirDefense - Heavy - Artillery - SelfDestruct", O("raid_n"), O("raid_n") + 3, "Fast")]),
      "HarrowSortie": dict(units=[row("(Tank | Bot) & Land & Offense" + M + " - AirDefense - Scout - Artillery - SelfDestruct", O("sort_n"), O("sort_x"), "General"), row(flak, 0, 1, "Escort")]),
      "HarrowGuard": dict(units=[row(line, O("guard_n") - 1, O("guard_n") + 1, "General")]),
      "HarrowEyeLand": dict(units=[row("Scout & Land" + M, 1, 1, "General")]), "HarrowEyeAir": dict(units=[row("Scout & Air" + M, 1, 1, "General")]),
      "HarrowKites": dict(units=[row(fighters, 4, 60, "General")]), "HarrowWatch": dict(units=[row(fighters, 2, 4, "General")]),
      "HarrowRain": dict(units=[row(bombers, 6, 60, "General")]), "HarrowHail": dict(units=[row(guns_air, 4, 60, "General")]),
      "HarrowFleet": dict(units=[row("Naval & Offense" + M, O("fleet_min"), 60, "General")]),
      "HarrowCrossing": dict(units=[row("(Tank | Bot) & Land & Offense" + M + " - Scout - Titan", 6, 60, "General"), row(flak, 0, 6, "Escort")]),
      "HarrowSky": dict(units=[row("Orbital & Fighter" + M, 3, 40, "General")]),
    }
    if O("silo") or O("float_silo") or O("won_silo"): tpl["HarrowStrike"] = dict(units=[row("Structure & Nuke", O("strike_n"), max(O("strike_n"), O("strike_max")), "General")])
    ALLWAR = "(Tank | Bot) & Land & Offense" + M + " - AirDefense - Scout"
    foe = yes("EnemySurfacePresenceOnPlanet") if O("foe_need") else cnt("Commander", ">=", 0)
    go = t("CanAttackWithPoolUnitsLand", string0="WL_AnySurface", string1="WL_AnySurface")
    behind = lambda op, v: t("PlanetHighestEnemyArmyThreatRatio", string0="AntiSurface", string1="AntiSurface", compare0=op, value0=v)
    def form(name, to, pri, task, conds, n=-1, layers=None):
        d = dict(name="Harrow " + name, to_build=to, instance_count=n, priority=pri, task_type=task, build_conditions=conds)
        if layers: d["target_layers"] = layers
        return d
    small = lambda n: [cnt(ALLWAR, "<", n, False)] if n else []
    plat = [
      form("Horde", "HarrowHorde", 300, "LandAttack", [[foe, pool(ALLWAR, ">=", O("att_big")), go]], layers=["WL_AnySurface"]),
      form("Host", "HarrowHost", 290, "LandAttack", [[foe, pool(ALLWAR, ">=", O("att_mid"))] + small(O("hold2")) + [behind("<", O("beh_host")), go]], layers=["WL_AnySurface"]),
      form("Band", "HarrowBand", 280, "LandAttack", [[foe, pool(ALLWAR, ">=", O("att_min"))] + small(O("hold1")) + [behind("<", O("beh_band")), go]], layers=["WL_AnySurface"]),
    ] + ([form("Reivers", "HarrowReivers", 295, "LandAttack", [[foe, pool("Bot & Land & Offense & Basic" + M + " - AirDefense - Heavy - Artillery - SelfDestruct", ">=", O("raid_n")), go]], n=O("raid_max"), layers=["WL_AnySurface"])] if O("raid") else []) + [
      form("Eye Land", "HarrowEyeLand", 200, "Scout", [[pool("Scout & Land" + M, ">=", 1)]]),
      form("Eye Air", "HarrowEyeAir", 200, "Scout", [[pool("Scout & Air" + M, ">=", 1)]]),
      form("Kites", "HarrowKites", 260, "FighterAttack", [[pool(fighters, ">=", 6), t("CanAttackWithPoolUnitsFighter", string0="WL_Air", string1="WL_Air")]]),
      form("Kites Support", "HarrowKites", 261, "FighterAttack", [[pool(fighters, ">=", 4), t("CanProvideAirSupportWithPoolUnits", string0="fighter_attack", string1="WL_Air", string2="WL_Air", unit_type_string0="Mobile | Structure")]]),
      form("Watch", "HarrowWatch", 262, "Patrol", [[pool(fighters, ">=", 2)]], n=2),
      form("Rain", "HarrowRain", 250, "BomberAttack", [[pool(bombers, ">=", O("rain")), t("CanAttackWithPoolUnitsBomber", string0="WL_AnySurface", string1="WL_Air")]]),
      form("Hail", "HarrowHail", 251, "BomberAttack", [[pool(guns_air, ">=", 5), t("CanAttackWithPoolUnitsBomber", string0="WL_AnySurface", string1="WL_Air")]]),
      form("Fleet", "HarrowFleet", 240, "NavalAttack", [[pool("Naval & Offense" + M, ">=", O("fleet_pool")), t("CanAttackWithPoolUnits", string0="WL_AnySurface", boolean=True)]]),
      form("Sky", "HarrowSky", 230, "OrbitalFighterAttack", [[pool("Orbital & Fighter" + M, ">=", 4), t("CanAttackWithPoolUnits", string0="WL_Orbital", boolean=False)]]),
    ]
    if O("silo") or O("float_silo") or O("won_silo"): plat += [form("Strike", "HarrowStrike", 400, "Nuke", [[pool("Structure & Nuke", ">=", O("strike_n"))]])]
    if O("sortie"): plat += [form("Sortie", "HarrowSortie", 305, "LandAttack", [[foe, cnt(MEX, ">=", O("sort_mex")), pool("(Tank | Bot) & Land & Offense" + M + " - AirDefense - Scout - Artillery - SelfDestruct", ">=", O("sort_n")), go]], n=O("sortie"), layers=["WL_AnySurface"])]
    if O("guard"): plat += [form("Guard", "HarrowGuard", 296, "Patrol", [[pool(line, ">=", O("guard_n"))]], n=O("guard"))]
    if O("pads") or O("won_sky"):
        SKYF = "Orbital & Fighter" + M; tpl["HarrowSkyFleet"] = dict(units=[row(SKYF, 6, 60, "General")])
        plat += [form("Sky Move", "HarrowSkyFleet", 235, "TransferOrbitalToPlanet", [[yes("OtherPlanetNeedsOrbitalUnitAssistance"), no("EnemyOrbitalPresenceOnPlanet"), pool(SKYF, ">=", 10)], [yes("OtherPlanetNeedsOrbitalUnitAssistance"), pool(SKYF, ">=", 24)]])]
    if O("yard") or O("won_yard"):
        BM = "Orbital & LaserPlatform" + M; tpl["HarrowBeams"] = dict(units=[row(BM, O("laser_n"), 20, "General")])
        plat += [form("Beams", "HarrowBeams", 340, "OrbitalLaserAttack", [[pool(BM, ">=", O("laser_n")), t("CanAttackWithPoolUnits", string0="WL_AnySurface", boolean=False)]]),
          form("Beams Move", "HarrowBeams", 335, "TransferOrbitalToPlanet", [[yes("OtherPlanetNeedsOrbitalUnitAssistance"), pool(BM, ">=", O("laser_n"))]])]
    if O("cannon") or O("won_cannon"):
        tpl["HarrowVolley"] = dict(units=[row(CANN, 1, 1, "General")]); plat += [form("Volley", "HarrowVolley", 320, "UnitCannon", [[pool(CANN, ">=", 1)]])]
    if O("recon"):
        AR = "Orbital & Recon" + M; tpl["HarrowArkyd"] = dict(units=[row(AR, 1, 1, "General")])
        plat += [form("Far Eye", "HarrowArkyd", 330, "TransferReconToPlanet", [[yes("OtherPlanetNeedsReconAssistance"), pool(AR, ">=", 1)]], n=1), form("Sky Eye", "HarrowArkyd", 205, "OrbitalRecon", [[pool(AR, ">=", 1), yes("ThisPlanetNeedsReconAssistance")], [pool(AR, ">=", 1), cnt("Commander", "<", 1)]])]
    if O("away"): plat += [form("Away Host", "HarrowHost", 285, "LandAttack", [[cnt("Commander", "<", 1), pool(ALLWAR, ">=", O("att_mid")), go]], layers=["WL_AnySurface"]), form("Away Band", "HarrowBand", 284, "LandAttack", [[cnt("Commander", "<", 1), no("EnemySurfacePresenceOnPlanet"), pool(ALLWAR, ">=", O("away_n")), go]], n=3, layers=["WL_AnySurface"])]
    if O("cross2"): plat += [form("Crossing Free", "HarrowCrossing", 309, "TeleportLandToPlanet", [[yes("PresenceOnOtherPlanet"), cnt("Commander", ">=", 1), cnt(TELE, ">=", 1, False), no("EnemySurfacePresenceOnPlanet"), pool(ALLWAR, ">=", O("cross2_n"))]], n=O("cross2"))]
    if O("expd"):
        GATES = t("UnitCount", unit_type_string0="Structure & Teleporter", compare0=">=", value0=2, boolean=False)
        plat += [form("Expedition", "HarrowCrossing", 311, "TeleportLandToPlanet", [[yes("OtherPlanetCanReceiveLandUnitAssistance"), GATES, cnt(TELE, ">=", 1, False), pool(ALLWAR, ">=", O("expd")), cnt(ALLWAR, ">=", O("expd_home"), False)],
          [yes("PresenceOnOtherPlanet"), GATES, cnt(TELE, ">=", 1, False), cnt("Commander", ">=", 1), behind("<", 0.6), pool(ALLWAR, ">=", O("expd")), cnt(ALLWAR, ">=", 2 * O("expd_home"), False)]], n=2)]
    # a planet with a request of its own is not offered another's, so a won planet sends its army without waiting for one
    if O("won_cross"): plat += [form("Crossing Won", "HarrowCrossing", 308, "TeleportLandToPlanet", [[yes("PresenceOnOtherPlanet"), cnt(TELE, ">=", 1, False), pool(ALLWAR, ">=", O("cross2_n"))] + ruling], n=O("won_cross"))]
    if O("space"): plat += [form("Crossing", "HarrowCrossing", 310, "TeleportLandToPlanet", [
        [yes("OtherPlanetCanReceiveLandUnitAssistance"), cnt(TELE, ">=", 1, False), no("EnemySurfacePresenceOnPlanet"), pool(ALLWAR, ">=", O("cross"))],
        [yes("OtherPlanetCanReceiveLandUnitAssistance"), cnt(TELE, ">=", 1, False), pool(ALLWAR, ">=", 2 * O("cross")), cnt(ALLWAR, ">=", O("cross_home"), False)]])]
    if O("probe"):
        PR = [("M25", val("MetalStorageFrac", ">", 0.2501)), ("M75", val("MetalStorageFrac", ">", 0.7501)), ("E10", val("EnergyStorageFrac", ">", 0.1001)), ("THR", yes("BaseThreatened", value0=9001))]
        PR += [("P%d" % n, pool(ALLWAR, ">=", n + 0.01)) for n in (10, 20, 40, 70)] + [("R%d" % (100 * v), behind("<", v + 0.0001)) for v in (0.4, 0.6, 0.8, 1.3)]
        PR += [("GO", go), ("N10", cnt(ALLWAR, ">=", 10.01, False)), ("N40", cnt(ALLWAR, ">=", 40.01, False)), ("N80", cnt(ALLWAR, ">=", 80.01, False)), ("N120", cnt(ALLWAR, ">=", 120.01, False))]
        PR += [("FOE", yes("EnemySurfacePresenceOnPlanet")), ("ALONE", yes("AloneOnPlanet")), ("COM", cnt("Commander", ">=", 0.99, False)), ("TELE", cnt("Structure & Teleporter", ">=", 0.99, False)), ("NEED", yes("ThisPlanetNeedsLandUnitAssistance")), ("RECV", yes("OtherPlanetCanReceiveLandUnitAssistance")), ("HOLD", no("PlanetWithoutPresence")), ("INTEL", yes("HaveFullPlanetIntel")), ("FAB", cnt("Fabber & Mobile", ">=", 0.99, False))]
        if O("probe") > 1:   # what this AI has on each planet: planets.py reads it
            lad = lambda tag, e, ns: [("%s%d" % (tag, n), cnt(e, ">=", n - 0.01, False)) for n in ns]
            PR = lad("X", MEX, (1, 4, 8, 12, 16, 24, 32)) + lad("F", FAB, (1, 2, 4, 8)) + lad("W", FAC, (1, 2, 4, 8, 16)) + lad("N", ALLWAR, (1, 10, 40, 100)) + lad("T", "Structure & Teleporter", (1,)) + lad("O", "Orbital & Fabber & Mobile", (1,))
            PR += lad("P", "Orbital & Factory & Basic & Structure", (1,)) + lad("S", "Orbital & Fighter & Mobile", (1, 10, 30)) + lad("C", "Commander", (1,)) + [("E1", yes("EnemySurfacePresenceOnPlanet", value0=9001)), ("A1", yes("EnemyOrbitalPresenceOnPlanet", value0=9001)), ("B1", yes("PresenceOnOtherPlanet", value0=9001)), ("H1", yes("PlanetWithoutPresence", value0=9001)), ("Q1", yes("PlanetWithoutFabberWithTeleporter", value0=9001)), ("R1", yes("OtherPlanetCanReceiveLandUnitAssistance", value0=9001)), ("D1", yes("ThisPlanetNeedsLandUnitAssistance", value0=9001)),
                   ("G1", t("UnitCount", unit_type_string0="Structure & Teleporter", compare0=">=", value0=0.98, boolean=False)), ("I1", t("UnitCountInCelestialTransit", unit_type_string0="Orbital & Fabber & Mobile", compare0=">=", value0=0.98))]
        for n, c in PR:   # a probe identical to a real condition prints nothing, so each has a value no real one has
            d = form("Probe " + n, "HarrowHorde", 10000, "LandAttack", [[dict(c, debug=True), val("PlanetCount", ">=", 50000)]]); d["debug"] = True; plat.append(d)
    return um, eco, works, plat, tpl

def main(out, over):
    mine = {}
    for k, v in over.items():
        race, _, key = k.rpartition(".")
        if key not in P: sys.exit("unknown param " + k)
        w = type(P[key])(float(v)) if isinstance(P[key], (int, float)) else v
        if race: mine.setdefault(race, {})[key] = w
        else: P[key] = w
    O = lambda k: P[k]
    um, eco, works, plat, tpl = lists(P)
    if O("races"):
        from races import RACES, add
        for r in O("races").split("+"): add(r, lists(dict(P, **dict(RACES[r]["params"], **mine.get(r, {})))), um, eco, works)
    pers = dict(name=O("name"), display_name=O("name"), ai_path=O("path"), percent_vehicle=0.55, percent_bot=0.25, percent_air=0.2, percent_naval=0.0, percent_orbital=0.1, percent_land=0.8,
      metal_drain_check=O("mdrain"), energy_drain_check=O("edrain"), metal_demand_check=O("mdem"), energy_demand_check=O("edem"),
      micro_type=O("micro"), go_for_the_kill=True, priority_scout_metal_spots=True, enable_commander_danger_responses=True, neural_data_mod=O("neural"),
      adv_eco_mod=O("adv_mod"), adv_eco_mod_alone=O("adv_alone"), factory_build_delay_min=0, factory_build_delay_max=0, unable_to_expand_delay=O("unable"), per_expansion_delay=O("exp_delay"),
      fabber_to_factory_ratio_basic=2.0, fabber_to_factory_ratio_advanced=1.5, fabber_alone_on_planet_mod=1.5, factory_alone_on_planet_mod=0.5, basic_to_advanced_factory_ratio=1.0,
      min_basic_fabbers=6, max_basic_fabbers=20, min_advanced_fabbers=2, max_advanced_fabbers=6, starting_location_evaluation_radius=350, personality_tags=["Harrow"])
    root = os.path.join(out, O("path").strip("/").replace("/", os.sep))
    shutil.rmtree(os.path.join(out, "pa"), ignore_errors=True)
    def put(rel, o):
        f = os.path.join(root, *rel.split("/")); os.makedirs(os.path.dirname(f), exist_ok=True)
        open(f, "w", newline="\n").write(json.dumps(o, indent=2) + "\n")
    put("ai_config.json", {"unit_cap": 4000}); put("unit_maps/harrow_units.json", {"unit_map": um}); put("platoon_templates/harrow_hosts.json", {"platoon_templates": tpl})
    for it in eco + works + plat:
        if O("dbg") and re.search(O("dbg"), it["name"]):
            it["debug"] = True
            for g in it["build_conditions"]:
                for q in g: q["debug"] = True
    put("fabber_builds/harrow_hands.json", {"build_list": eco}); put("factory_builds/harrow_works.json", {"build_list": works}); put("platoon_builds/harrow_hosts.json", {"build_list": plat})
    json.dump(pers, open(os.path.join(out, "personality.json"), "w", newline="\n"), indent=2)

if __name__ == "__main__":
    main(sys.argv[1], dict(a.split("=", 1) for a in sys.argv[2:]))
