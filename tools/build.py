"""Harrow generator. python build.py <out folder> [parameter=value ...]   writes personality.json and pa/ai_harrow/**
Every number here is Harrow's own: chosen from unit specs and tuned in the rig's games. The defaults are version m2d.
A parameter can start with a faction's name (bugs.first=tank), when races=legion+bugs+exiles or some of them. Such a parameter reaches the faction's
fabbers and factories only: the platoons are the same for every faction. With near after the name (legion.near.lasers=40) it counts only where the enemy
starts on the same planet, from the moment that the mark of flag_mark stands. With v_ and a faction (legion.v_exiles.spark=0.3, or mla.v_bugs.spark=0.3
for the base game's own entries) it counts on a planet where the army has seen a unit of that enemy."""
import copy
import json
import os
import re
import shutil
import sys

from conditions import MARKS, count_all, no, seen
from fabbers import HEAVY_LAND, Fabbers
from factories import Factories, fighter_room, support
from nets import networks
from platoons import Platoons
from races import RACES, add, without_hover
from unit_names import unit_map

PARAMS = {
    "name": "Harrow", "path": "/pa/ai_harrow", "races": "", "dbg": "", "probe": 0,
    # the opening and basic fabbers
    "first": "tank", "open_mex": 3, "open_pw": 3, "fab_early": 4, "fab_free": 4, "fab_max": 8, "air_fab": 3, "wet_fab": 7, "sea_fab": 3, "dive": 5,
    "vfab": 2, "vfab_mex": 6, "mine_n": 10, "mine_pri": 860, "com_mine": 20, "com_pri": 850, "mine_sort": "FromBuilder", "mine_area": 1, "mine_safe": 0, "calm": 250, "calm_n": 1,
    # basic factories: how many for each extractor, and what banked metal adds
    "air_mex": 4, "air_pri": 830, "fac_per_mex": 0.3, "fac_alone": 0.45, "fac_hot": 0.6, "fac_max": 26, "bank": 0.3, "bank_n": 1, "heavy": 0.35, "air_more": 0.33, "air_more_pri": 815, "air_bank": 0, "air_answer": 0, "air_answer_r": 0.8, "fall": 2, "sea_buf": 5,
    "late": 4, "late_mex": 8, "late_m": 0.4, "late_cap": 45, "late_one": 16,
    # flood: the share of the metal store from which the income is more than Harrow uses. flood_eff: also only while the income is so many times what every factory
    # and fabber could use at once. Then factories come, flood_n at a time up to flood_top, however few extractors there are. flood_adv: with so many basic ones,
    # the first advanced factory comes too. flood_fab: land fabbers up to so many
    "flood": 0.0, "flood_eff": 0.0, "flood_top": 45, "flood_n": 3, "flood_adv": 0, "flood_fab": 0,
    # surge: how many times our naval threat the enemy's has to be for more naval factories, up to surge_max. Without a ship of ours the engine's ratio is 2, so stay below that
    "surge": 0.0, "surge_max": 5,
    "sea_r": 1.0, "sea_max": 5, "sea_share": 0.45, "sea_n": 2, "shore": 6, "shore_fac": 2, "swim": 2, "swim_r": 0.6, "swim_army": 30, "blue": 3, "blue_fab": 2,
    # power
    "pw_pri": 862, "pw_mex": 0.55, "pw_cap": 0.9, "pw_em_eff": 0.9, "pw_em_st": 0.35, "pw_em_n": 2, "com_near": 45,
    # pw_first: from so many extractors in all on, advanced power goes before anything else that the advanced fabbers build, while less than pw_first_e of the energy
    # store is full. pw_first_n: so many at once
    "pw_first": 0, "pw_first_e": 0.5, "pw_first_n": 2,
    "bal_m": 0.25, "bal_e": 0.5, "bal_cap": 1.0, "bal_n": 3, "lend": 0.5, "lend_rich": 0.0, "tank_hands": 0, "lend_com": 0.1, "com_fac": 0, "com_pw": 0.0, "grid": 2, "grid_e": 0.5,
    # pw2=0: no advanced power plants. The Exiles' one gives no more for its metal than the basic one, and takes the advanced fabbers' time.
    "pw2": 1,
    # advanced factories and extractors
    "adv_mex": 28, "adv_one": 40, "adv_all": 0, "adv_works": 0, "adv_hold": 0, "adv_up": 0, "com_adv": 0, "adv_lo": 2, "any_fab": 0, "adv_fac": 4, "adv_metal": 0.25, "works2": "tank", "hands2": 4, "guns2": 0, "adv_per": 0.0, "adv_top": 12, "sink": 2, "sink_m": 0.65, "sink_adv": 10, "hold2": 5, "deep_n": 5, "deep_hi": 2,
    # deep_first: so many advanced extractors before advanced power and anti-nukes. adv_per: advanced factories for each advanced extractor, up to adv_top
    # deep_first_n: so many of them at once
    "deep_first": 0, "deep_first_n": 2,
    # adv_push: until the first advanced factory stands, so many fabbers help with it, whatever the energy store holds. With fewer, the others on the planet begin nothing below it
    "adv_push": 0,
    # deep_hands: where the enemy lives elsewhere or the land is won, advanced fabbers up to so many on a planet, from deep_hands_mex extractors there on, while less
    # than the share deep_hands_r of its extractors are advanced ones. One of the Exiles' stands on the basic one and both count, so there the share ends at a half
    "deep_hands": 0, "deep_hands_mex": 30, "deep_hands_r": 0.45,
    # spot_ways: 1 = fabbers that walk, hover, fly, and swim each ask for a free metal or energy spot with an entry of their own, so a bot can't answer for an aircraft
    "spot_ways": 0,
    # help_min: 0 = a build that only advanced fabbers can begin sets no fewest number of helpers. While one lacks helpers, the other fabbers on the planet begin
    # nothing of its priority or below, and the Exiles' basic fabbers can only help with what they can build themselves
    "help_min": 1,
    # orb_plant: so many orbital fabbers on each planet with a free energy spot, for geothermal plants. The Exiles' launcher makes the base game's orbital fabber, and none
    # of their own fabbers can build the plant. As soon as they could build a launcher, the engine counts energy spots for them too, and one free spot in a small base stops all new bases
    "orb_plant": 0, "orb_plant_lo": 0,   # orb_plant_lo: the fewest helpers. Below it, fabbers that can't help begin nothing of a lower priority. Only orbital fabbers can
    # geo_open: the priority of a geothermal plant where the base has no free metal spot, from geo_open_mex extractors on (0 = no such entry). A base with a free energy
    # spot and at most as many spots taken keeps the AI from founding its next base. Only the base game's fabbers can build the plant
    "geo_open": 0, "geo_open_mex": 3, "geo_open_hi": 3,
    # geo_stuck, pad_stuck: a plant, or the launcher for the orbital fabber that can build one, already from so many extractors on when metal piles up (0 = no).
    # A start with few metal spots beside an energy spot stands still for the whole game without it
    "geo_stuck": 0, "pad_stuck": 0,
    # towers, radar, and scouts
    "tower": 0.05, "tower_gap": 70, "tow_pri": 740, "flak": 0.1, "flak_n": 1, "flak_com": 0, "umb": 0.25, "umb_max": 4, "umb_com": 4, "umb_sky": 1, "anti": 1, "anti_mex": 20, "anti_all": 45, "anti_n": 2, "anti_step": 0, "anti_wide": 1, "anti_pri": 904, "radar_mex": 14,
    # flak_com: so many anti-air towers on the Commander's planet, those round it first, once enemy bombers were seen. A mass of these kills it in one pass
    # eyes_land: so many land scouts, from eyes_land_mex extractors on. They die and are built again, before the fighters of the same factory
    # eyes_late: the priority for air scouts after the first one. eye_wing: fighters that scout where there is no scout
    "eyes": 1, "eyes_late": 0, "eyes_land": 0, "eyes_land_mex": 0, "eye_wing": 2, "recon": 1,
    # hover tanks: how many to keep where there is water, and how many go raiding together
    "rovers": 0, "rover_n": 1, "rovers_of": "",
    # lone: attacks from one unit on. rovers_of and lone_of are worked out: the factions that have such an option for themselves
    # seers: units that see mines go with the attack groups, and never alone
    "lone": 0, "lone_of": "", "seers": 0,
    # mine_eyes: against a faction with units that only mine vision sees, land scouts up to this share of the land army. They go with the attack groups, and
    # mine_eyes_out of them scout alone. At least two more than that are kept. mine_eyes_mex: from so many extractors on
    "mine_eyes": 0.0, "mine_eyes_mex": 14, "mine_eyes_out": 2, "mine_eyes_of": "",
    # air_more: the share of the factories that air factories may have. On land they only come when nothing wants a land factory, unless air_more_pri is above 868
    # air_answer: up to so many air factories while the enemy's air threat is more than air_answer_r times the anti-air here. One factory can't make enough fighters.
    # That ratio is health over damage a second: ten bombers against six Spinners and six fighters are about 1
    # air_bank: 1 = banked metal may buy them too. It nearly always does the buying: with it there are soon more factories than fac_per_mex asks for
    # sting: that many early bombers. From then on every bomber raids in a group of sting_n to sting_n + 2, so there are hardly ever enough for rain
    # spy: land scouts right after the first spy_fab fabbers. The army has no target before a scout has been at the enemy's
    "spy": 0, "spy_fab": 3, "spy_n": 2, "spy_of": "",
    "sting": 0, "sting_n": 2, "sting_pri": 501, "sting_of": "",
    # core: the share of the basic land army that its hover tanks, artillery, radar tanks, and flak may have together. A small group with more of them loses to plain fighters
    "core": 0.0,
    # the mix of units. more: shares for the units that only a faction has, for example "Belcher:0.4/Stalker:0.2"
    "more": "", "inferno": 0.2, "spark": 0.6, "gren": 0.15, "van": 0.3, "frig": 0.4, "subs": 0.3, "aa_ratio": 4.0, "aa_panic": 10.0,
    "sky_sea": 0, "wing": 0,   # fighters to have before more air fabbers: where only aircraft and ships can expand, and anywhere
    "duel_n": 8, "duel": 1.0,   # against enemy aircraft: fighters to have first, and then for each bomber
    # attacks
    # keep: a small group forms only when so many more fighters than att_min are in the pool, and takes up to band_max of them. Only units in the pool answer a threat at home
    # rout: where the enemy's Commander doesn't live, the middle group leaves with so many, before the enemy's first teleporter there brings an army (flag)
    "rout": 0, "keep": 0, "band_max": 30, "prowl": 0, "prowl_n": 2, "raid": 0, "raid_n": 2, "att_min": 3, "att_mid": 28, "att_big": 55, "beh_band": 1.2, "beh_host": 2.0, "close": "Close", "stand": 1, "flak_in": "Escort",
    # sizes_of is worked out: the group sizes (see SIZES) of the factions that have others than the base game's
    "sizes_of": {}, "rain": 20, "fleet_min": 2, "fleet_pool": 3, "lake": 0.1, "lake_r": 0.3,
    # crossing to other planets
    "away_n": 12, "cross": 8, "cross_home": 60, "cross_go": 20, "cross_keep": 1.5, "cross_r": 1.0, "cross_min": 3, "cross_n": -1,
    # cross_in: units go only to a planet that matters more, and one with an enemy on it sends some only below the threat ratio cross_safe. Without it two
    # planets send each other the same units for ever. Their gates stay linked, and an army that stands idle on a third planet can't come through
    # cross_rest: a planet that still has a weaker enemy on it attacks first, and sends what the attack groups leave, at least so many. Without it, every unit that comes free leaves
    # cross_off: with flag, groups of so many leave the home planet as soon as they stand in the pool, unless an enemy army is near the base. One number for all factions with flag
    "cross_in": 0, "cross_safe": 0.5, "cross_rest": 0, "cross_in_of": "", "cross_rest_of": "", "cross_rest_n": 0, "cross_off": 0, "cross_off_n": 0,
    # other planets and orbit. ferry_air: transports carry air fabbers (1), these and the land fabbers (2), or land fabbers only where the enemy was seen on the home planet (3). One with a land fabber aboard never unloads over water, and then no other
    # goes to that planet. An enemy fabber that has landed here passes for the enemy, so with 4 land fabbers wait for the storage that marks a shared home. ferry_land: with ferry_air=3 or 4, land fabbers may board anywhere up to so many extractors in all, as they are ready first
    "ferry": 4, "ferry_land": 0, "ferry_safe": 80, "ferry_tank": 1, "ferry_types": "Tank", "ferry_air": 0, "ferry_fab": 3, "pad_soon": 6, "pad_pri": 871, "pad_sf": 2, "pad_mex": 20, "pad_fac": 4, "pad_help": 0, "pad_back": 1, "crowd": 1, "crowd_fac": 3,
    # pad_help: until so many fabbers help with the launcher, the others begin nothing of the same or a lower priority (pad_pri)
    # sky_go: orbital fighters go in groups of so many to a planet that asks for them, while as many stay
    "sky_go": 0,
    "gas": 8, "gas_mex": 24, "gas_fac": 8, "gate_any": 2, "gate_mex": 8, "gate_first": 1, "gate_pri": 985, "gate_help": 4, "sky": 48,
    # gate_ahead: where neither the Commander nor a teleporter of ours is, basic factories (1), or these and power (2), wait for the teleporter. gate_crew: so many orbital fabbers, from gate_crew_mex extractors
    # on, that go one at a time to a planet without a base of ours, the enemy's own too, and raise a teleporter there. The transports for such a planet let them go first
    # gate_homes: so many teleporters on a home planet without the enemy, from gate_homes_mex extractors on, one in each base with land factories and 200 from the next
    # ferry_adv: with ferry_air=3 or 4, transports for such a planet take only an advanced fabber as soon as so many of them stand at home
    # ferry_adv_mex: from so many extractors on, or from ferry_safe on
    "ferry_adv": 0, "ferry_adv_mex": 0, "gate_ahead": 0, "gate_crew": 0, "gate_crew_mex": 0, "gate_homes": 0, "gate_homes_mex": 40,
    # gate_camp: a teleporter where half as many land fighters stand together, once so many are on a home planet without the enemy. gate_camps: how many of them, as the army's place moves
    # gate_flak: so many anti-air towers beside a teleporter where neither side lives, and the first of them before the teleporter where enemy aircraft are known
    # gate_near: the first teleporter goes up in the base where the fabber stands, not in the first base of the planet with room
    # gate_fits: so many more clearances for the first teleporter, for planets where a place for the usual one is missing
    # gate_eye: a radar beside the first teleporter there. gate_guns: so many small gun towers beside it
    "gate_fits": 0, "gate_camp": 0, "gate_camps": 2, "gate_flak": 0, "gate_eye": 0, "gate_guns": 0, "gate_near": 0,
    # orb_lead: an orbital fabber settles other planets, orb_n of them at a time, ahead of the transports (1), or after the first one (2). With ferry=0 there are
    # no transports. orb_mine: it builds basic extractors there up to that number before it goes on
    "orb_lead": 0, "orb_n": 1, "orb_free": 40, "orb_mine": 0,
    # sky_titan: so many orbital titans at once, from titan_mex extractors in all on, built by titan_crew orbital fabbers from titan_pads launch pads. One more goes ahead
    # and builds titan_mines extractors where the enemy Commander lives, as an orbital attack needs a thing of ours on the ground there. The titan leaves with titan_escort
    # orbital fighters at least, in one group. From titan_big extractors on, two crews build. titan_wing: fighters in each group that guards the home from titan_mex extractors on, where the rest wait for the titan.
    # ferry_until: with so many extractors no more transports leave a planet without the enemy Commander. One that hangs over the enemy's planet holds it, and the trip needs a free one.
    # titan_pair: so many titans leave without fighters too. flag: walls that say that the enemy lives on another planet
    # flag_mex: they're built from so many extractors here on too, where the AI knows of no enemy Commander and no extractor, power plant, or factory of the enemy's on this planet
    # flag_mark: the AI forgets these within minutes, so while the walls don't stand a storage remembers that an enemy economy worth so much was known here, or a Commander,
    # and then flag_mex builds no walls. mark_mex: it waits for so many extractors, as it costs as much as two tanks. flag_won: with so many extractors in all, and no enemy army here that is a match for ours, it builds them all the same: both started here, and the enemy was driven off
    # titan_roam: the attack from orbit hovers without a thing of ours on the ground, so the titan flies about as a scout while there is none (1), or always (2)
    "sky_titan": 0, "titan_mex": 30, "titan_crew": 6, "titan_pads": 2, "titan_mines": 3, "titan_escort": 16, "titan_big": 90, "titan_wing": 0, "ferry_until": 0, "titan_pair": 0, "titan_roam": 0, "flag": 0, "flag_mex": 0, "flag_mark": 0, "mark_mex": 0, "flag_won": 0,
    # titan_fleet: from titan_big extractors on, titans leave only so many at a time, with titan_escort fighters each
    # flag_top: with flag, no more land fighters than that on a planet where the enemy doesn't live
    "titan_fleet": 0, "flag_top": 0,
    # with flag, for the base that has the walls: com_stay: the Commander works only there (1), and helps nobody either (2), as that has no base. com_power: with nothing else to do it builds power plants there, up to so many. fort_umb, fort_gun, fort_anti: so many Umbrellas, towers, and anti-nukes there,
    # from fort_mex extractors in all on, all the Umbrellas from twice as many. The anti-nukes go by guard_all and anti_step.
    # fort_match: as many anti-nukes there as the enemy has launchers that the AI knows of, this many at most, as its missiles come together
    # fort_umb_early: only so many Umbrellas there until the first advanced factory stands
    "com_stay": 0, "com_power": 0, "fort_umb": 0, "fort_umb_early": 0, "fort_gun": 0, "fort_anti": 0, "fort_match": 0, "fort_mex": 16,
    # anti_field: so many more anti-nukes over the other bases of a planet where the enemy doesn't live, each 200 from the next, by guard_all and anti_step
    "anti_field": 0,
    # umb_wide: Umbrellas over a home planet without the enemy, one in each base and 200 from the next, from umb_wide_mex extractors on, up to so many of all kinds there
    # umb_moon: so many on a planet where neither side lives, once a teleporter stands there
    # moon_bombs: so many bombers there, and an air factory for them, from moon_bombs_mex extractors in all on
    # quiet_kites: so many fighters at a home without the enemy, from 6 extractors on. A lone air fabber of the enemy raises one teleporter after the other there
    "umb_wide": 0, "umb_wide_mex": 30, "umb_moon": 0, "moon_bombs": 0, "moon_bombs_mex": 20, "quiet_kites": 0,
    # hold_bombs: bombers to keep where no enemy Commander is known, without a quiet home. hold_eyes: scout satellites that stay over such a home
    "hold_bombs": 0, "hold_eyes": 0,
    # a quiet home, where the enemy lives on another planet: what the army leaves goes into orbit. Off while quiet is 0
    "quiet": 0.15, "quiet_army": 6, "quiet_mex": 6, "rest_army": 15, "rest_fac": 5, "rest_air": 1, "quiet_adv": 12, "quiet_fab": 36,
    # rich_hands: advanced fabbers up to so many on a planet while metal lies unused, where the enemy lives elsewhere or the land is won
    "rest_mex": 0.6, "rest_bank": 0.4, "mine_up": 60, "rest_top": 800, "umb_rich": 16, "rich_hands": 0, "sky_rich": 120, "cannon_rich": 40, "cannon_crews": 3, "rich_mex": 40, "umb_mex": 16, "quiet_fab_r": 0.8, "quiet_air": 0, "mine_air": 0, "quiet_bombs": 14, "rain_home": 6, "quiet_hands": 4, "quiet_com": 10, "quiet_com_hi": 30, "quiet_mine": 14, "far_mine": 16,
    # rest_out: only the Commander's own planet rests
    "rest_out": 0,
    "yard": 1, "yard_mex": 40, "yard_fab": 3, "lasers": 40, "laser_go": 10, "laser_home": 1.0, "escort": 3.0,
    "yard_max": 6, "yard_bank": 0.2, "pads": 3,
    # unit cannons at a quiet home, and what they fire: slam, spark, or dox
    "quiet_cannon": 12, "cannon_all": 12, "cannon_pri": 906, "volley": "spark",
    # ending a won game
    "com_away": 1.2, "won": 0.35, "won_army": 40, "won_cannon": 2,
    # silo: so many nuclear launchers where the land is won, from silo_mex extractors in all on, for an enemy that lives on another planet
    # guard_all: anti-nukes round the Commander from so many extractors on, or as soon as the enemy has a launcher anywhere. A quiet home has anti_all for that
    # silo_deep: launchers only from so many advanced extractors on, in all, as one asks as many advanced fabbers to help as those need. salvo: no missile is started
    # before so many launchers stand on the planet. Missiles take the same time, so they are ready together, and an anti-nuke stops four at a time
    # silo_eyes: so many scout satellites once there is a launcher. It fires only at what the AI knows of, and one satellite never stays long where the enemy lives
    # silo_wait: no launcher is started while so many advanced air fabbers live, which only the engines ask for in numbers
    # silo_step: two more launchers for so many extractors above silo_mex, five times at most. silo_fort: launchers in the base with the walls and nowhere else (flag)
    # silo_help: so many fabbers help with a missile. Without them those that start together are ready together
    # silo_bank: launchers also from metal that is banked, whatever the number of extractors (flag)
    "silo": 0, "silo_mex": 60, "silo_n": 2, "silo_of": "", "silo_deep": 0, "salvo": 0, "silo_eyes": 0, "silo_step": 0, "silo_fort": 0, "silo_help": 4, "silo_bank": 0, "silo_wait": 0, "guard_all": 0,
    # halley: from so many extractors on, planet engines on a planet that has neither Commander, where the enemy lives elsewhere. With enough of them the AI flies the
    # planet into the one where the enemy's Commander and economy are worth most. halley_crew: advanced fabbers there. halley_works: the advanced
    # factory there, and half of the crew, from so many extractors on. halley_hands: so many basic fabbers there from then on, which help. halley_guard: so many anti-nukes there once the first is under way
    # and the enemy has a launcher. cata: from so many extractors on, Catalysts
    # on a metal planet, whose weapon the AI fires in the same way, and cata_deep advanced ones, as Catalysts take every advanced fabber at home.
    # cata_crew: so many advanced fabbers there
    # cata_air: so many advanced fabbers there that fly, and an advanced air factory for them, both from cata_works extractors on, whatever the advanced ones are.
    # The five sites lie round the whole planet, and a tank fabber walks 10 a second, so it is on its way while the others build. An air fabber flies 30 a second
    # halley_first: a basic factory there first, and the advanced one waits for so many of those hands. One basic air fabber alone needs eight minutes for it.
    # Neither is built where no engine finds room: on a small planet with much lava that depends on where the base is
    # halley_air: so many fighters there, which also bring down a transport that hangs over the planet and keeps the base on alert
    # doom_help: while so many fabbers don't help with an engine or a Catalyst, no other fabber there starts anything below it
    # tank_hands: no basic bot fabbers while a tank factory stands. The Exiles' tank fabber builds 10 metal/s for 600 energy/s, the bot one 6 for 500
    # lend_rich: with a metal store that is three quarters full fabbers help from this much energy on, not only from lend
    # doom_lend: they help whatever the energy store holds. A fabber that may neither help nor start anything stands idle
    # doom_push: so many fabbers may help the works there with an advanced fabber
    # cata_push: the three above for Catalysts alone, with so many helpers. For engines they cost the home its metal
    # doom_fits: so many more clearances for the engines and the advanced factory of their crew. Each has places of its own, and a small planet with lava has few
    # doom_works: so many advanced factories for the engines' crew, the ones after the first once an engine is under way. One takes 50 s for each of the crew
    # doom_early: those after the first as soon as it stands, before any engine. One factory alone makes an advanced fabber every 40 to 50 s
    # doom_pri: the priority of the engines and of their crew's works. Above 1012 the crew doesn't leave them for an advanced power plant each time the energy store is half empty.
    # Above 1005 the anti-nuke of halley_guard also waits while an engine has fewer than doom_help helpers
    # doom_power: so many power plants at once that basic fabbers raise beside an engine under way while the energy store is below 60%
    # doom_n, cata_n: so many engines, and so many Catalysts, under construction at once
    # doom_eyes: scout satellites once either stands, as the AI has to know the target (flag). No launcher is started while either stands or is under way
    "halley": 0, "halley_crew": 6, "halley_works": 0, "halley_hands": 0, "halley_first": 0, "halley_air": 0, "halley_guard": 0, "cata": 0, "cata_deep": 0, "cata_crew": 0, "cata_air": 0, "cata_works": 0, "doom_help": 4, "doom_lend": 0, "doom_push": 0, "cata_push": 0, "doom_fits": 0, "doom_works": 1, "doom_early": 0, "doom_pri": 1004, "doom_power": 0, "doom_n": 1, "cata_n": 1, "doom_eyes": 4,
    # ferry_won: where the land is won, so many land fabbers are kept for the transports, and these go to an enemy's planet too
    # army_top: no more land fighters on a planet from so many on. At the engine's limit of 4,000 mobile units no fabbers or transports are built either
    # won_top: the same where the land is won, as those left idle there cost what launchers and extractors need
    # beach: where the land is won, so many advanced air fabbers for the transports in place of the land fabbers. One unloads over water too, and raises a teleporter
    # in 17 s, where a tank fabber takes 91 and the enemy is there within a minute
    "ferry_won": 0, "beach": 0, "army_top": 0, "won_top": 0,
    # net: Harrow's own networks in place of the game's (see nets.py). A land group attacks from net_go times the enemies' strength at a place on, and turns back below
    # net_run times. It counts as weaker where it has less than net_few of the units and buildings there. rain and kite are the same for bombers and fighters
    # net_com: so much more strength before it goes for a Commander in reach. net_mode: Range or Micro, for attacks of that kind
    "net": 0, "net_go": 0.6, "net_run": 0.3, "net_few": 0.3, "net_aim": "near", "net_mode": "", "net_com": 0.0, "rain_aim": "works", "rain_go": 0.5, "rain_run": 0.25, "rain_few": 0.25, "kite_go": 0.5, "kite_run": 0.25,
    # the personality
    "mdrain": 0.6, "edrain": 0.75, "mdem": 0.6, "edem": 0.75, "micro": 2, "neural": 1.0, "adv_mod": 0.8, "adv_alone": 0.6, "unable": 0, "exp_delay": 0, "spots": 1,
}
# an option, and those that are off without it. The order matters: quiet turns rest_bank off, and that turns off what spends the banked metal
NEEDED = {
    "races": ("eye_wing",),   # only the Bugs can have a base without scouts
    "quiet": ("rest_army", "rest_fac", "rest_air", "rest_mex", "rest_bank", "rest_out", "quiet_adv", "quiet_fab", "quiet_air", "mine_air", "quiet_bombs", "quiet_com", "quiet_mine", "quiet_cannon", "yard", "pads",
              "anti_all"),
    "flag": ("flag_mex", "flag_mark", "flag_top", "cross_off", "com_stay", "com_power", "fort_umb", "fort_umb_early", "fort_gun", "fort_anti", "fort_match", "silo_fort", "halley", "cata"),
    "flag_mex": ("flag_mark",),
    "deep_hands": ("deep_hands_mex", "deep_hands_r"),
    "halley": ("halley_hands", "halley_air", "halley_guard", "doom_power"),
    "halley_hands": ("halley_first",),
    "gate_crew": ("gate_crew_mex",),
    "gate_homes": ("gate_homes_mex",),
    "gate_camp": ("gate_camps",),
    "ferry_adv": ("ferry_adv_mex",),
    "umb_wide": ("umb_wide_mex",),
    "moon_bombs": ("moon_bombs_mex",),
    "cata": ("cata_air", "cata_push"),
    "cata_air": ("cata_works",),
    "flag_mark": ("mark_mex", "flag_won"),
    "eyes_land": ("eyes_land_mex",),
    "mine_eyes": ("mine_eyes_mex",),
    "rest_bank": ("umb_rich", "rich_hands", "sky_rich", "cannon_rich", "cannon_crews", "silo_bank")}
FOR_THE_TREE = {"name", "path", "races", "seers", "dbg", "net", "net_go", "net_run", "net_few", "net_aim", "net_mode", "net_com", "rain_aim", "rain_go", "rain_run", "rain_few", "kite_go", "kite_run",
                 "mdrain", "edrain", "mdem", "edem", "micro", "neural", "adv_mod", "adv_alone", "unable", "exp_delay", "spots"}

MARK_OF = {"mla": "Custom58", **{race: table["mark"] for race, table in RACES.items()}}   # a faction's units have this type

SIZES = ("rout", "keep", "band_max", "att_min", "att_mid", "att_big", "beh_band", "beh_host")


def drop_unused(params):
    """Turns off what an option that is off needs"""
    for option, others in NEEDED.items():
        if not params[option]:
            params = {**params, **dict.fromkeys(others, 0)}
    return params


def refuse(params, platoons, whose, mark=None):
    """Stops at a mix of options in which one keeps another from ever doing anything"""
    p = drop_unused(params)
    if p["gate_crew"] and (p["yard"] and p["yard_fab"] or p["sky_titan"]):
        sys.exit("gate_crew: the orbital fabbers of the yard and the titans' crew stay at home, and the transports of %s would wait for them. Set yard_fab and sky_titan to 0" % whose)
    if p["sky_titan"] and p["titan_fleet"] > p["sky_titan"]:
        sys.exit("titan_fleet: the crew of %s builds no more than sky_titan titans, so the fleet would never leave" % whose)
    groups = {"Harrow Rain": p["rain"], "Harrow Rain Guard": p["rain_home"], **({"Harrow Sting": p["sting_n"]} if p["sting"] or mark in p["sting_of"].split(" | ") else {})}
    fewest = min(groups[group["name"]] for group in platoons if group["name"] in groups)
    if any(0 < p[key] < fewest for key in ("moon_bombs", "hold_bombs")):
        sys.exit("moon_bombs, hold_bombs: no group takes fewer than %d of the bombers that %s would keep" % (fewest, whose))
    if p["anti_field"] and not any(p[key] for key in ("anti", "anti_all", "guard_all", "fort_anti")):
        sys.exit("anti_field: it adds to the anti-nukes of %s, so another option has to build the first one" % whose)


def lists(params, quiet=0):
    """The unit map, the fabber, factory, and platoon entries, and the platoon templates, for one set of parameters. quiet: the setting that the
    platoons get where the parameters have it off, for a faction without a quiet home in a tree whose platoons know one"""
    groups = Platoons(drop_unused({**params, "quiet": params["quiet"] or quiet}))
    params = drop_unused(params)
    return unit_map(bool(params["races"]), bool(params["yard"]), bool(params["spy"]), bool(params["sky_titan"]), bool(params["flag"]), bool(params["halley"]),
                    bool(params["flag_mark"]), bool(params["spot_ways"])), Fabbers(params).entries(), Factories(params).entries(), groups.entries(), groups.templates()


def whose(name):
    """(faction, which games it's for, setting) for an argument such as lasers, legion.lasers, legion.near.lasers, or legion.v_bugs.lasers. mla is the base
    game's own faction, and only settings against an enemy can name it."""
    race, _, key = name.rpartition(".")
    race, _, games = race.partition(".")
    if games not in ("", "near", *("v_" + enemy for enemy in MARK_OF if enemy != race)):
        sys.exit(name + ": a faction's settings can only have near or v_ and another faction before them")
    if race == "mla" and not games.startswith("v_"):
        sys.exit(name + ": mla only goes with v_ and an enemy. Without a faction, a setting is the base game's")
    return race, games, key


def refuse_mistakes(given):
    """Stops on an argument that would change nothing"""
    races = given["races"].split("+") if given.get("races") else []
    if len(set(races)) < len(races) or not set(races) <= set(RACES):
        sys.exit("races: some of %s, each once, with + between them" % ", ".join(RACES))
    for name in given:
        race, _, key = whose(name)
        if key not in PARAMS:
            sys.exit("unknown parameter " + name)
        if race and race not in ["mla", *races]:
            sys.exit(name + ": not one of the factions in races")
        if race and key in FOR_THE_TREE:
            sys.exit(name + ": the same for every faction, so give it without the faction")


def settle(given):
    """Splits text arguments into the base game's parameters and each faction's own, as numbers where the default is one. A faction takes the settings
    without a name too, before those of its table"""
    refuse_mistakes(given)
    everyone, factions = {}, {}
    for name, text in given.items():
        race, games, key = whose(name)
        kind = type(PARAMS[key])
        found = kind(float(text)) if kind in (int, float) else text
        if kind is int and found != float(text):
            sys.exit("%s takes whole numbers, and got %s" % (name, text))
        if games:
            factions.setdefault(race, {}).setdefault(games, {})[key] = found
        elif race:
            factions.setdefault(race, {})[key] = found
        else:
            everyone[key] = found
    each = {key: value for key, value in everyone.items() if key not in FOR_THE_TREE}
    own = {race: {**each, **factions.get(race, {})} for race in everyone.get("races", "").split("+") if race}
    return {**PARAMS, **everyone}, {**own, **({"mla": factions["mla"]} if "mla" in factions else {})}


def personality(p):
    """Without the fields that only the Need* and MetMin* tests read (percent_*, the fabber and factory ratios): Harrow has none of those tests"""
    return {
        "name": p["name"], "display_name": p["name"], "ai_path": p["path"], "metal_drain_check": p["mdrain"], "energy_drain_check": p["edrain"],
        "metal_demand_check": p["mdem"], "energy_demand_check": p["edem"], "micro_type": p["micro"], "go_for_the_kill": True,
        "priority_scout_metal_spots": bool(p["spots"]), "enable_commander_danger_responses": True, "neural_data_mod": p["neural"], "adv_eco_mod": p["adv_mod"],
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


def write_json(path, content, indent=2):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="\n", encoding="utf8") as f:
        f.write(json.dumps(content, indent=indent, separators=None if indent else (",", ":")) + "\n")


def shares(text):
    """{"Belcher": 0.4} from "Belcher:0.4": a unit in a faction's "more" list, and the share of the others that it is built up to"""
    return {name: float(share) for name, share in (part.split(":") for part in text.split("/") if part)}


def only(item, test, opposite, end=""):
    """An entry as it is for the games in which the test passes, or nothing where all of its condition groups ask for the opposite"""
    groups = [group if test in group else [test] + group for group in item["build_conditions"] if opposite not in group]
    return [{**item, "name": item["name"] + end, "build_conditions": groups}] if groups else []


def join(first, others):
    """Joins trees into one. others: (tree, the test that holds in its games, the opposite test, the end of its names). An entry that all have alike stays single.
    Where another tree has it different, the first tree's entry asks for the opposite test, and the other one's for its own."""
    def lists_of(part):
        rest = [({item["name"]: item for item in tree[part]}, holds, fails, end) for tree, holds, fails, end in others]
        out = []
        for item in first[part]:
            mine, theirs = [item], []
            for names, holds, fails, end in rest:
                other = names.pop(item["name"], None)
                if other != item:
                    mine = [kept for one in mine for kept in only(one, fails, holds)]
                    theirs += only(other, holds, fails, end) if other else []
            out += mine + theirs
        return out + [item for names, holds, fails, end in rest for left in names.values() for item in only(left, holds, fails, end)]

    if any(tree[3:] != first[3:] for tree, *_ in others):
        sys.exit("a setting for shared starts or against a faction changes the platoons, and those are the same for all games")
    units = {key: unit for tree, *_ in others for key, unit in tree[0].items()}
    return {**first[0], **units}, lists_of(1), lists_of(2), *first[3:]


def settings_of(race, own, params, enemy=None):
    """A faction's settings where the enemy starts elsewhere, and where it starts on the same planet"""
    far = {key: value for key, value in own.items() if not isinstance(value, dict)}
    apart = drop_unused({**params, **RACES[race]["params"], **far})["flag_mark"]   # what tells the starts apart
    if own.get("near") and not apart:
        sys.exit("%s.near: nothing tells the starts apart without flag, flag_mex, and flag_mark" % race)
    table = {key: value for key, value in RACES[race].get("near", {}).items() if apart and key not in far}
    against = own.get(enemy, {})
    return {**far, **against}, {**far, **table, **own.get("near", {}), **against}


def tree(params, factions):
    """What lists() gives, with the factions' entries in it. A faction with other settings where the enemy starts on the same planet, or against one enemy, has more sets of them"""
    mla, factions = factions.get("mla", {}), {race: own for race, own in factions.items() if race != "mla"}
    enemies = ["v_" + enemy for enemy in MARK_OF if any("v_" + enemy in own for own in (mla, *factions.values()))]
    sets = {}
    for enemy in (None, *enemies):
        both = {race: settings_of(race, own, params, enemy) for race, own in factions.items()}
        sets[enemy] = [{race: pair[start] for race, pair in both.items()} for start in (0, 1)]
    starts = [settings for pair in sets.values() for settings in pair]

    def one(enemy):
        far, close = sets[enemy]
        found = one_tree(params, far, starts, mla.get(enemy, {}))
        unmarked, marked = count_all(MARKS, "<", 1), count_all(MARKS, ">=", 1)   # a storage marks a shared start
        return found if far == close else join(found, [(one_tree(params, close, starts, mla.get(enemy, {})), marked, unmarked, " Near")])

    unit = {enemy: "Mobile & (Land | Air | Naval) & " + MARK_OF[enemy[2:]] for enemy in enemies}   # without Orbital: all factions use the base game's units there
    return join(one(None), [(one(enemy), seen(types), no("HaveSeenEnemyUnits", unit_type_string0=types), " " + enemy) for enemy, types in unit.items()])


def with_marks(params, races, starts):
    """The platoons are shared, so a rule that only some factions have is limited to their units"""
    for option in ("rovers", "lone", "sting", "spy", "silo", "cross_in", "sky_titan", "flag"):
        if not params[option]:
            params = {**params, option + "_of": " | ".join(RACES[race]["mark"] for race in races if any({**RACES[race]["params"], **each[race]}.get(option) for each in starts))}
    # the Exiles see mines without it, so here the option can be on for the base game and off for a faction
    eyes = [RACES[race]["mark"] for race in races if any({**params, **RACES[race]["params"], **each[race]}["mine_eyes"] for each in starts)]
    return {**params, "mine_eyes_of": " | ".join(["Custom58"] * bool(params["mine_eyes"]) + eyes)}


def with_numbers(params, own):
    """What else the shared platoons have to know of the factions' own settings: one number for those that have a rule, and each faction's group sizes"""
    if not params["cross_rest"]:
        rest = {race: settings["cross_rest"] for race, settings in own.items() if settings.get("cross_rest")}
        if len(set(rest.values())) > 1:
            sys.exit("cross_rest: one number for all factions that have it")
        params = {**params, "cross_rest_of": " | ".join(RACES[race]["mark"] for race in rest), "cross_rest_n": max(rest.values(), default=0)}
    if not (params["cross_off"] and params["flag"]):
        off = {settings.get("cross_off", 0) for settings in own.values() if settings.get("flag")}
        if len(off) > 1:
            sys.exit("cross_off: one number for all factions that have the flag")
        params = {**params, "cross_off_n": max(off, default=0)}
    if params["sky_titan"] and params.get("flag_of") and not params["flag"]:
        sys.exit("sky_titan needs the flag too where a faction has it, as the titans' groups are shared")
    chosen = {race: {key: settings.get(key, params[key]) for key in SIZES} for race, settings in own.items()}
    return {**params, "sizes_of": {race: sizes for race, sizes in chosen.items() if any(sizes[key] != params[key] for key in SIZES)}}


def refuse_race(race, own, params):
    """Stops where a faction has no unit for a setting, or needs another setting for it"""
    if HEAVY_LAND[own["works2"]][0] not in RACES[race]["units"]:
        sys.exit("the %s have no factory for works2=%s" % (race, own["works2"]))
    if own["orb_plant"] and RACES[race]["units"].get("HwOrbFabs") != "=":
        sys.exit("the orbital fabbers of the %s can't build the geothermal plant, so orb_plant has to be 0 for them" % race)
    if own["sky_titan"] and "HwSkyTitan" not in RACES[race]["units"]:
        sys.exit("the %s have no orbital titan" % race)
    if own["sky_titan"] and params.get("flag_of") and not own["flag"]:
        sys.exit("the %s need the flag too, as the titans' groups are shared" % race)


def one_tree(params, factions, starts, mla):
    """What lists() gives, with the factions' entries in it. The platoons serve every kind of start. mla: settings for the base game's entries only"""
    races = params["races"].split("+") if params["races"] else ()
    params = with_numbers(with_marks(params, races, starts), {race: {**RACES[race]["params"], **factions[race]} for race in races})
    units, fabbers, factories, platoons, templates = lists({**params, **mla})
    units, fabbers = without_hover(units, fabbers)
    refuse({**params, **mla}, platoons, "the base game")
    for race in races:
        own = {**params, **RACES[race]["params"], **factions[race], **{key: params[key] for key in SIZES}}
        refuse_race(race, own, params)
        parts = lists(own, params["quiet"])
        if parts[3:] != (platoons, templates):
            sys.exit("a setting for %s changes the platoons, and all factions share those" % race)
        refuse(own, platoons, "the " + race, RACES[race]["mark"])
        if not (own["eyes"] and RACES[race]["units"].get("HwFirefly") or own["eyes_land"]):
            sys.exit("the %s would have no scouts, and an army that knows of no target never attacks" % race)
        add(race, parts, units, fabbers, factories, shares(own["more"]), support(own), fighter_room(own))
    return units, fabbers, factories, platoons, templates


def main(out, given):
    params, factions = settle(given)
    units, fabbers, factories, platoons, templates = tree(params, factions)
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
    for name, content in networks(params).items() if params["net"] else ():   # all three or none, as the engine never takes one kind from the game's own folder
        write_json(os.path.join(root, "neural_networks", name + ".json"), content, indent=None)
    write_json(os.path.join(out, "personality.json"), personality(params))


if __name__ == "__main__":
    pairs = (part.split("=", 1) for part in sys.argv[2:])
    main(sys.argv[1], dict(pairs))   # an error for a part without =
