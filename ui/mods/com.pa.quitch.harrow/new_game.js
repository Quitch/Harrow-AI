// Adds Harrow to the lobby's AI list. ES5 only: this must parse on Chromium 40.
(function () {
  var harrow = {
    "name": "Harrow",
    "display_name": "Harrow",
    "ai_path": "/pa/ai_harrow",
    "metal_drain_check": 0.6,
    "energy_drain_check": 0.75,
    "metal_demand_check": 0.6,
    "energy_demand_check": 0.75,
    "micro_type": 2,
    "go_for_the_kill": true,
    "priority_scout_metal_spots": true,
    "enable_commander_danger_responses": true,
    "neural_data_mod": 1.0,
    "adv_eco_mod": 0.8,
    "adv_eco_mod_alone": 0.6,
    "factory_build_delay_min": 0,
    "factory_build_delay_max": 0,
    "unable_to_expand_delay": 0,
    "per_expansion_delay": 0,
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
