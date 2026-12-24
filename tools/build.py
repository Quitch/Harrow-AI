"""Harrow generator. python build.py <out folder> [parameter=value ...]   writes personality.json and pa/ai_harrow/**
Every number here is Harrow's own: chosen from unit specs and tuned in the rig's games. The defaults are version m1.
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
    "first": "bot", "fly": 0, "open_mex": 3, "open_pw": 3, "fab_early": 6, "fab_free": 5, "fab_max": 10, "fab_safe": 0.0, "air_fab": 4, "wet_fab": 7, "sea_fab": 2, "dive": 9,
    "vfab": 2, "vfab_mex": 6, "mine_n": 10, "com_mine": 8, "mine_sort": "FromBuilder", "mine_buf": 1, "mine_area": 0, "calm": 0, "calm_n": 1,
    # basic factories: how many for each extractor, and what banked metal adds
    "fac_per_mex": 0.45, "fac_alone": 0.0, "fac_hot": 0.9, "fac_max": 26, "bank": 0.3, "bank_n": 1, "heavy": 0.35, "air_more": 0.33, "fall": 2, "sea_buf": 5,
    "late": 4, "late_mex": 12, "late_m": 0.6, "late_cap": 45, "cramp": 0.0, "cramp_hot": 1.0,
    "sea_r": 1.0, "sea_max": 5, "sea_n": 2, "shore": 6, "shore_fac": 2, "swim": 2, "swim_r": 0.6, "swim_army": 30, "blue": 0, "blue_fab": 2,
    # power
    "pw_pri": 862, "pw_mex": 0.55, "pw_cap": 0.9, "pw_em_eff": 0.9, "pw_em_st": 0.35, "pw_em_n": 2, "pw_work": 0.0, "com_pow": 0.0, "com_near": 0, "bal_m": 0.25, "bal_e": 0.5, "bal_cap": 1.0, "bal_n": 3, "lend": 0.1, "lend_com": 0.0,
    "grid": 2, "grid_e": 0.5,
    # advanced factories and extractors
    "adv_mex": 28, "age": 0, "deep_mex": 0, "adv_lo": 2, "adv_fac": 4, "adv_metal": 0.25, "hands2": 2, "sink": 2, "sink_m": 0.65, "sink_adv": 10,
    "hold2": 0, "deep_n": 3, "deep_hi": 2, "deep_area": 1, "deep_com": 9, "dc_fac": 4, "dc_m": 0.2, "dc_hi": 3, "dc_near": 0,
    # towers, radar, and scouts
    "tower": 0.05, "tower_gap": 70, "tow_pri": 740, "flak": 0.1, "flak_n": 1, "umb": 0.8, "umb_max": 16, "umb_com": 0, "umb_late": 0, "anti": 1, "anti_mex": 20, "radar_mex": 14,
    "eyes": 2, "eyes_land": 1, "recon": 1, "eyes_stay": 0,
    # the mix of units
    "swift": 0, "swift_n": 2, "inferno": 0.2, "spark": 0.6, "gren": 0.15, "van": 0.3, "frig": 0.4, "subs": 0.3, "aa_ratio": 4.0, "aa_panic": 10.0,
    # attacks
    "att_min": 12, "att_mid": 28, "att_big": 55, "beh_band": 0.8, "beh_host": 1.3, "close": "Close", "dash": 0, "stand": 0, "flak_in": "Escort",
    "rain": 20, "fleet_min": 2, "fleet_pool": 3,
    "away_n": 12, "away_dox": 0, "cross": 8, "cross_home": 60, "cross_go": 0, "cross_keep": 0.0, "cross_r": 1.0, "cross_min": 6, "muster": 0.0, "cross2": 0, "cross2_n": 20,
    "kill": 0.0, "kill_n": 3, "kill_army": 40, "grab": 0.0, "grab_n": 8, "grab_army": 30, "wave": 0.0, "picket": 0, "picket_n": 3, "lake": 0.0, "lake_r": 0.3,
    # other planets and orbit
    "ferry": 0, "ferry_fab": 3, "ferry_tank": 0, "pad_soon": 0, "pad_sf": 2,
    "pad_mex": 20, "pad_fac": 4, "crowd": 1, "crowd_fac": 3, "crowd_safe": 0.0, "settle_n": 1, "orb_fab": 1, "step2": 1, "gate_any": 2, "gate_mex": 0, "gate_first": 0, "gate_pri": 985,
    "sky": 24, "pads": 0, "pads_mex": 14, "fleet_sky": 60, "yard": 0, "yard_pri": 1000, "yard_mex": 14, "yard_m": 0.2, "yard_army": 0, "yard_r": 0.0, "yard_sky": 60, "lasers": 8, "laser_n": 3, "beam_go": 0, "yard_max": 0, "rest": 0.0, "rest_army": 40,
    # ending a won game
    "won": 0.35, "won_army": 40, "won_cannon": 2, "won_silo": 0, "float_silo": 0, "silo": 0, "silo_mex": 20, "silo_fab": 2, "silo_calm": 1,
    "silo_army": 25, "silo_pri": 898, "strike_n": 1, "strike_max": 1,
    # the personality
    "mdrain": 0.6, "edrain": 0.75, "mdem": 0.6, "edem": 0.75, "micro": 2, "neural": 1.0, "adv_mod": 0.8, "adv_alone": 0.6, "unable": 0, "exp_delay": 0,
}
FOR_THE_TREE = {"name", "path", "races", "dbg", "mdrain", "edrain", "mdem", "edem", "micro", "neural", "adv_mod", "adv_alone", "unable", "exp_delay"}


def lists(params):
    """The unit map, the fabber, factory, and platoon entries, and the platoon templates, for one set of parameters"""
    groups = Platoons(params)
    return unit_map(bool(params["races"])), Fabbers(params).entries(), Factories(params).entries(), groups.entries(), groups.templates()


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
        if race:
            factions.setdefault(race, {})[key] = found
        else:
            params[key] = found
    return params, factions


def personality(p):
    return {
        "name": p["name"], "display_name": p["name"], "ai_path": p["path"], "percent_vehicle": 0.55, "percent_bot": 0.25, "percent_air": 0.2,
        "percent_naval": 0.0, "percent_orbital": 0.1, "percent_land": 0.8, "metal_drain_check": p["mdrain"], "energy_drain_check": p["edrain"],
        "metal_demand_check": p["mdem"], "energy_demand_check": p["edem"], "micro_type": p["micro"], "go_for_the_kill": True,
        "priority_scout_metal_spots": True, "enable_commander_danger_responses": True, "neural_data_mod": p["neural"], "adv_eco_mod": p["adv_mod"],
        "adv_eco_mod_alone": p["adv_alone"], "factory_build_delay_min": 0, "factory_build_delay_max": 0, "unable_to_expand_delay": p["unable"],
        "per_expansion_delay": p["exp_delay"], "fabber_to_factory_ratio_basic": 2.0, "fabber_to_factory_ratio_advanced": 1.5,
        "fabber_alone_on_planet_mod": 1.5, "factory_alone_on_planet_mod": 0.5, "basic_to_advanced_factory_ratio": 1.0, "min_basic_fabbers": 6,
        "max_basic_fabbers": 20, "min_advanced_fabbers": 2, "max_advanced_fabbers": 6, "starting_location_evaluation_radius": 350,
        "personality_tags": ["Harrow"]}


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
