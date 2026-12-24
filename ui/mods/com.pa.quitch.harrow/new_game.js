// Adds Harrow to the lobby's AI list. ES5 only: this must parse on Chromium 40.
(function () {
  var harrow = {
    "name": "Harrow",
    "display_name": "Harrow",
    "ai_path": "/pa/ai_harrow",
    "percent_vehicle": 0.55,
    "percent_bot": 0.25,
    "percent_air": 0.2,
    "percent_naval": 0.0,
    "percent_orbital": 0.1,
    "percent_land": 0.8,
    "metal_drain_check": 0.6,
    "energy_drain_check": 0.75,
    "metal_demand_check": 0.6,
    "energy_demand_check": 0.75,
    "micro_type": 2,
    "go_for_the_kill": true,
    "priority_scout_metal_spots": true,
    "enable_commander_danger_responses": true,
    "neural_data_mod": 1.5,
    "adv_eco_mod": 0.8,
    "adv_eco_mod_alone": 0.6,
    "factory_build_delay_min": 0,
    "factory_build_delay_max": 0,
    "unable_to_expand_delay": 0,
    "per_expansion_delay": 0,
    "fabber_to_factory_ratio_basic": 2.0,
    "fabber_to_factory_ratio_advanced": 1.5,
    "fabber_alone_on_planet_mod": 1.5,
    "factory_alone_on_planet_mod": 0.5,
    "basic_to_advanced_factory_ratio": 1.0,
    "min_basic_fabbers": 6,
    "max_basic_fabbers": 20,
    "min_advanced_fabbers": 2,
    "max_advanced_fabbers": 6,
    "starting_location_evaluation_radius": 350,
    "personality_tags": [
      "Harrow"
    ]
  };

  try {
    var all = model.aiPersonalities();
    all[harrow.name] = harrow;
    model.aiPersonalities.valueHasMutated();
  } catch (e) {
    console.error("Harrow AI: could not add the personality", e);
  }
})();
