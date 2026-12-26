"""Harrow generator. python build.py <out folder> [parameter=value ...]   writes personality.json and pa/ai_harrow/**
Every number here is Harrow's own: chosen from unit specs and tuned in the rig's games. The defaults are version m2c.
A parameter can start with a faction's name (bugs.first=tank), when races=legion+bugs+exiles or some of them. Such a parameter reaches the faction's
fabbers and factories only: the platoons are the same for every faction."""
import copy
import json
import os
import re
import shutil
import sys

from fabbers import Fabbers
from factories import Factories
from platoons import Platoons
from races import RACES, add
from unit_names import unit_map

PARAMS = {
    "name": "Harrow", "path": "/pa/ai_harrow", "races": "", "dbg": "", "probe": 0,
    # the opening and basic fabbers
    "first": "tank", "open_near": 0, "open_alt": 0, "open_mex": 3, "open_pw": 3, "fab_early": 4, "fab_free": 4, "fab_max": 8, "air_fab": 3, "wet_fab": 7, "sea_fab": 3, "dive": 5,
    "vfab": 2, "vfab_mex": 6, "mine_n": 10, "com_mine": 20, "mine_sort": "FromBuilder", "mine_buf": 0, "mine_area": 1, "mine_tank": 0, "calm": 250, "calm_n": 1,
    # basic factories: how many for each extractor, and what banked metal adds
    "fac_per_mex": 0.3, "fac_alone": 0.45, "fac_hot": 0.6, "fac_max": 26, "bank": 0.3, "bank_n": 1, "heavy": 0.35, "air_more": 0.33, "fall": 2, "sea_buf": 5,
    "late": 4, "late_mex": 8, "late_m": 0.4, "late_cap": 45, "late_one": 16,
    "sea_r": 1.0, "sea_max": 5, "sea_share": 0.45, "dry": 0.0, "sea_n": 2, "shore": 6, "shore_fac": 2, "swim": 2, "swim_r": 0.6, "swim_army": 30, "blue": 3, "blue_fab": 2,
    # power
    "pw_pri": 862, "pw_mex": 0.55, "pw_cap": 0.9, "pw_em_eff": 0.9, "pw_em_st": 0.35, "pw_em_n": 2, "com_near": 45,
    "bal_m": 0.25, "bal_e": 0.5, "bal_cap": 1.0, "bal_n": 3, "lend": 0.5, "lend_com": 0.1, "grid": 2, "grid_e": 0.5, "grid_any": 0,
    # advanced factories and extractors
    "adv_mex": 28, "adv_one": 40, "adv_all": 0, "age": 0, "adv_lo": 2, "adv_fac": 4, "adv_metal": 0.25, "hands2": 4, "sink": 2, "sink_m": 0.65, "sink_adv": 10, "hold2": 5, "deep_n": 5, "deep_hi": 2,
    "deep_first": 0, "deep_first_n": 8, "deep_first_hi": 4, "guns_deep": 0, "quiet_hands2": 0, "quiet_hands2_n": 2,
    "quiet_heavy": 0, "quiet_heavy_pri": 925,
    "poor": 0, "poor_fac": 6, "deep_com": 0, "dc_fac": 10, "dc_m": 0.0, "dc_hi": 3,
    # towers, radar, and scouts
    "tower": 0.05, "tower_gap": 70, "tow_pri": 740, "flak": 0.1, "flak_n": 1, "umb": 0.25, "umb_max": 4, "umb_com": 0, "umb_sky": 0, "umb_pre": 0, "umb_wall": 0, "umb_wall_r": 0.4, "umb_net": 0, "umb_net_mex": 10, "umb_gap": 220, "umb_net_n": 2, "umb_net_pri": 903, "fort": 0, "fort_mex": 25, "fort_pri": 904, "anti": 1, "anti_mex": 20, "anti_all": 0, "anti_n": 1, "anti_wide": 0, "anti_pri": 904, "radar_mex": 14,
    "eyes": 1, "eyes_land": 0, "recon": 1,
    # the mix of units
    "inferno": 0.2, "spark": 0.6, "gren": 0.15, "van": 0.3, "frig": 0.4, "subs": 0.3, "aa_ratio": 4.0, "aa_panic": 10.0,
    # attacks
    "att_min": 3, "att_mid": 28, "att_big": 55, "mass": 0, "beh_band": 1.2, "beh_host": 2.0, "close": "Close", "stand": 1, "flak_in": "Escort",
    "rain": 20, "fleet_min": 2, "fleet_pool": 3, "lake": 0.1, "lake_r": 0.3,
    # crossing to other planets
    "away_n": 12, "cross": 8, "cross_home": 60, "cross_go": 20, "cross_keep": 1.5, "cross_r": 1.0, "cross_min": 3, "cross_calm": 0, "cross_n": -1, "cross_pool": 0,
    # other planets and orbit
    "ferry": 2, "ferry_safe": 0, "ferry_tank": 0, "ferry_fab": 3, "ferry_2": 0, "pad_soon": 6, "pad_pri": 871, "pad_sf": 2, "pad_mex": 20, "pad_fac": 4, "pad_back": 1, "crowd": 1, "crowd_fac": 3,
    "raid": 0, "raid_mex": 16, "raid_army": 0, "gas": 8, "gas_any": 0, "gas_mex": 24, "gas_fac": 8, "gas_guard": 0.0, "gate_any": 1, "gate_mex": 8, "gate_first": 1, "gate_pri": 985, "gate_two": 0, "gate_help": 4, "orb_lead": 0, "orb_free": 40, "sky": 48, "sky_free": 0,
    # a quiet home, where the enemy lives on another planet: what the army leaves goes into orbit. Off while quiet is 0
    "quiet": 0.0, "quiet_army": 8, "quiet_mex": 8, "rest_army": 0, "rest_fac": 0, "rest_air": 0, "quiet_adv": 0, "quiet_fab": 0,
    "rest_mex": 0.0, "rest_bank": 0.0, "lend_n": 0, "mine_up": 0, "rest_top": 800, "umb_rich": 0, "sky_rich": 0, "cannon_rich": 0, "cannon_crews": 0, "rich_mex": 0, "umb_mex": 0, "pads_mex": 0, "quiet_fab_r": 0.8, "sky_mex": 0, "sky_lo": 4, "quiet_bombs": 0, "rain_home": 6, "quiet_hands": 1, "quiet_com": 0, "quiet_com_hi": 0, "quiet_mine": 0, "far_mine": 0,
    "yard": 0, "yard_mex": 12, "yard_fab": 2, "lasers": 8, "laser_go": 4, "laser_home": 0.0, "escort": 2.0,
    "yard_max": 0, "yard_bank": 0.25, "fleet": 0, "pads": 0, "onward": 0,
    # unit cannons at a quiet home, and what they fire: slam, spark, or dox
    "quiet_cannon": 0, "cannon_all": 30, "cannon_pri": 906, "volley": "slam", "volley_n": 1, "volley_fab": 0, "volley_eye": 0, "volley_help": 0, "volley_min": 0, "beam_help": 0, "rocket_help": 0,
    # planet engines, from so many extractors on: halley_crew advanced fabbers build them where neither Commander is.
    # halley_home: at home too, once two gates stand, and the Commander leaves through one when they are done.
    # halley_basic: so many basic fabbers there, which build more for their metal than advanced ones.
    # halley_works: the first advanced factory from so many extractors on, where home can be moved. halley_save: nothing else takes the metal meanwhile
    # cata: Catalysts on a metal planet, the same way
    "halley": 0, "halley_crew": 8, "halley_pri": 1004, "halley_n": 1, "halley_see": 0, "halley_send": 0, "halley_home": 0, "halley_save": 0, "halley_works": 0, "halley_basic": 0, "cata": 0,
    # nuclear launchers at a quiet home, that hold their fire until nuke_need missiles are ready
    "nuke": 0, "nuke_need": 2, "nuke_mex": 40, "nuke_pri": 905, "nuke_hands": 2, "nuke_bank": 0.0,
    # ending a won game
    "com_away": 1.2, "won": 0.35, "won_army": 40, "won_cannon": 2,
    # the personality
    "mdrain": 0.6, "edrain": 0.75, "mdem": 0.6, "edem": 0.75, "micro": 2, "neural": 1.0, "adv_mod": 0.8, "adv_alone": 0.6, "unable": 0, "exp_delay": 0,
}
FOR_THE_TREE = {"name", "path", "races", "dbg", "mdrain", "edrain", "mdem", "edem", "micro", "neural", "adv_mod", "adv_alone", "unable", "exp_delay"}


def lists(params):
    """The unit map, the fabber, factory, and platoon entries, and the platoon templates, for one set of parameters"""
    groups = Platoons(params)
    if params["yard"] and not params["quiet"]:
        sys.exit("yard needs quiet: nothing else says when home can spare the metal")
    return unit_map(bool(params["races"]), bool(params["yard"]), bool(params["halley"] or params["cata"] or params["halley_home"])), Fabbers(params).entries(), Factories(params).entries(), groups.entries(), groups.templates()


def refuse_mistakes(given):
    """Stops on an argument that would change nothing"""
    races = given["races"].split("+") if given.get("races") else []
    if len(set(races)) < len(races) or not set(races) <= set(RACES):
        sys.exit("races: some of %s, each once, with + between them" % ", ".join(RACES))
    for name in given:
        race, _, key = name.rpartition(".")
        if key not in PARAMS:
            sys.exit("unknown parameter " + name)
        if race and race not in races:
            sys.exit(name + ": not one of the factions in races")
        if race and key in FOR_THE_TREE:
            sys.exit(name + ": the same for every faction, so give it without the faction")


def settle(given):
    """Splits text arguments into the base game's parameters and each faction's own, as numbers where the default is one"""
    refuse_mistakes(given)
    params, factions = dict(PARAMS), {}
    for name, text in given.items():
        race, _, key = name.rpartition(".")
        kind = type(PARAMS[key])
        found = kind(float(text)) if kind in (int, float) else text
        if kind is int and found != float(text):
            sys.exit("%s takes whole numbers, and got %s" % (name, text))
        if race:
            factions.setdefault(race, {})[key] = found
        else:
            params[key] = found
    return params, factions


def personality(p):
    """Without the fields that only the Need* and MetMin* tests read (percent_*, the fabber and factory ratios): Harrow has none of those tests"""
    return {
        "name": p["name"], "display_name": p["name"], "ai_path": p["path"], "metal_drain_check": p["mdrain"], "energy_drain_check": p["edrain"],
        "metal_demand_check": p["mdem"], "energy_demand_check": p["edem"], "micro_type": p["micro"], "go_for_the_kill": True,
        "priority_scout_metal_spots": True, "enable_commander_danger_responses": True, "neural_data_mod": p["neural"], "adv_eco_mod": p["adv_mod"],
        "adv_eco_mod_alone": p["adv_alone"], "factory_build_delay_min": 0, "factory_build_delay_max": 0, "unable_to_expand_delay": p["unable"],
        "per_expansion_delay": p["exp_delay"], "starting_location_evaluation_radius": 350, "personality_tags": ["Harrow"]}


def mark_debug(entries, pattern):
    """The server logs every check of an entry that has debug on"""
    for item in entries:
        if re.search(pattern, item["name"]):
            item["debug"] = True
            item["build_conditions"] = copy.deepcopy(item["build_conditions"])   # entries share their conditions
            for test in (test for group in item["build_conditions"] for test in group):
                test["debug"] = True


def write_json(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="\n", encoding="utf8") as f:
        f.write(json.dumps(content, indent=2) + "\n")


def main(out, given):
    params, factions = settle(given)
    units, fabbers, factories, platoons, templates = lists(params)
    for race in params["races"].split("+") if params["races"] else ():
        parts = lists({**params, **RACES[race]["params"], **factions.get(race, {})})
        if parts[3:] != (platoons, templates):
            sys.exit("a setting for %s changes the platoons, and all factions share those" % race)
        add(race, parts, units, fabbers, factories)
    if params["dbg"]:
        mark_debug(fabbers + factories + platoons, params["dbg"])
    shutil.rmtree(os.path.join(out, "pa"), ignore_errors=True)
    root = os.path.join(out, *params["path"].strip("/").split("/"))
    files = {
        "ai_config": {"unit_cap": 4000}, "unit_maps/harrow_units": {"unit_map": units}, "platoon_templates/harrow_hosts": {"platoon_templates": templates},
        "fabber_builds/harrow_hands": {"build_list": fabbers}, "factory_builds/harrow_works": {"build_list": factories},
        "platoon_builds/harrow_hosts": {"build_list": platoons}}
    for name, content in files.items():
        write_json(os.path.join(root, *(name + ".json").split("/")), content)
    write_json(os.path.join(out, "personality.json"), personality(params))


if __name__ == "__main__":
    main(sys.argv[1], dict(a.split("=", 1) for a in sys.argv[2:]))
