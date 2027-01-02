"""The unit map: the names that the engine looks up, and Harrow's own names for units and sets of builders"""

FOLDERS = {
    "land": {
        "BasicMetalExtractor": "metal_extractor", "AdvancedMetalExtractor": "metal_extractor_adv", "GeothermalPlant": "geothermal",
        "ControlModule": "control_module", "BasicVehicleFactory": "vehicle_factory", "BasicBotFactory": "bot_factory",
        "HwVehicleWorks2": "vehicle_factory_adv", "HwBotWorks2": "bot_factory_adv", "HwPower": "energy_plant", "HwPower2": "energy_plant_adv",
        "HwRadar": "radar", "HwFlakTower": "air_defense", "HwGunTower": "laser_defense", "HwSmallTower": "laser_defense_single",
        "HwBotFab": "fabrication_bot", "HwTankFab": "fabrication_vehicle", "HwBotFab2": "fabrication_bot_adv", "HwTankFab2": "fabrication_vehicle_adv",
        "HwDox": "assault_bot", "HwSpark": "bot_tesla", "HwGrenadier": "bot_grenadier", "HwStinger": "bot_aa", "HwAnt": "tank_light_laser",
        "HwInferno": "tank_armor", "HwSpinner": "aa_missile_vehicle", "HwStryker": "attack_vehicle", "HwSkitter": "land_scout", "HwLeveler": "tank_laser_adv",
        "HwVanguard": "tank_heavy_armor", "HwStorm": "tank_flak", "HwSlammer": "assault_bot_adv", "HwGate": "teleporter",
        "HwSilo": "nuke_launcher", "HwCannon": "unit_cannon", "HwShield": "anti_nuke_launcher", "HwFlag": "land_barrier", "HwMark": "metal_storage"},
    "air": {
        "BasicAirFactory": "air_factory", "HwAirWorks2": "air_factory_adv", "HwAirFab": "fabrication_aircraft", "HwAirFab2": "fabrication_aircraft_adv",
        "HwFirefly": "air_scout", "HwHummingbird": "fighter", "HwBumblebee": "bomber", "HwPhoenix": "fighter_adv", "HwKestrel": "gunship"},
    "sea": {
        "BasicNavalFactory": "naval_factory", "HwNavalWorks2": "naval_factory_adv", "HwShipFab": "fabrication_ship", "HwShipFab2": "fabrication_ship_adv",
        "HwNarwhal": "frigate", "HwOrca": "destroyer", "HwBarracuda": "attack_sub", "HwLeviathan": "battleship"},
    "orbital": {
        "OrbitalLauncher": "orbital_launcher", "HwUmbrella": "ion_defense", "HwArkyd": "radar_satellite", "HwFerry": "orbital_lander",
        "HwAvenger": "orbital_fighter", "HwOrbFab": "orbital_fabrication_bot", "HwJig": "mining_platform", "HwAnchor": "defense_satellite",
        "HwOrbitYard": "orbital_factory", "HwBeam": "orbital_laser", "HwSkyTitan": "titan_orbital", "HwEngine": "delta_v_engine"},
}
MISSILES = {"HwRocket": "nuke_launcher/nuke_launcher_ammo", "HwShieldRocket": "anti_nuke_launcher/anti_nuke_launcher_ammo"}


def unit_map(factions=False, orbital_factory=False, early_scout=False, sky_titan=False, flag=False, engine=False, mark=False, ways=False):
    """factions: the tree also serves other factions, so the Commander set must name the base game's own"""
    units = {key: {"spec_id": "/pa/units/%s/%s/%s.json" % (folder, unit, unit)} for folder, names in FOLDERS.items() for key, unit in names.items()}
    units.update({key: {"spec_id": "/pa/units/land/%s.json" % path} for key, path in MISSILES.items()})
    for key in (() if orbital_factory else ("HwOrbitYard", "HwBeam")) + (() if sky_titan else ("HwSkyTitan",)) + (() if flag else ("HwFlag",)) + (() if engine else ("HwEngine",)) + (() if mark else ("HwMark",)):
        del units[key]
    if early_scout:
        units["HwSpy"] = units["HwSkitter"]
    units["HwCommander"] = {"unit_types": "Commander & Custom58" if factions else "Commander"}
    units["HwFabs"] = {"unit_types": "Fabber & Basic & Mobile & Custom58 - Orbital"}
    units["HwLandFabs"] = {"unit_types": "Fabber & Basic & Mobile & Land & Custom58 - Orbital"}   # the ones that a teleporter takes
    units["HwLandFabs2"] = {"unit_types": "Fabber & Advanced & Mobile & Land & Custom58 - Orbital - SupportCommander"}
    for key, where in (("Walk", "Land & Custom58 - Hover - Amphibious"), ("Hover", "Hover & Custom58"), ("Wing", "Air & Custom58"), ("Swim", "Naval & Custom58")) if ways else ():
        units["Hw%sFabs" % key] = {"unit_types": "Fabber & Basic & Mobile & %s - Orbital" % where}
        units["Hw%sFabs2" % key] = {"unit_types": "Fabber & Advanced & Mobile & %s - Orbital - SupportCommander" % where}
    units["HwOrbFabs"] = {"unit_types": "Orbital & Fabber & Mobile & Custom58"}
    units["HwFabs2"] = {"unit_types": "Fabber & Advanced & Mobile & Custom58 - Orbital - SupportCommander"}
    return units
