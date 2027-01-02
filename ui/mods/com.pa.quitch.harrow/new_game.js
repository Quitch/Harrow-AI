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

  // "Random" takes any AI for any Commander, and Harrow builds nothing with one whose units it doesn't know.
  // So it leaves Harrow out while a random AI has such a Commander.
  try {
    var known = ["UNITTYPE_Custom1", "UNITTYPE_Custom2", "UNITTYPE_Custom58", "UNITTYPE_Custom6"];
    var foreign = {};
    var look = function (commander, path) {
      $.getJSON("spec:/" + path).then(function (spec) {
        if (spec.unit_types) foreign[commander] = !_.intersection(spec.unit_types, known).length;
        else if (spec.base_spec) look(commander, spec.base_spec);
      });
    };
    var aiSlots = function () {
      return _.filter(_.flatten(_.map(model.armies(), function (army) { return army.slots(); })), function (slot) {
        return slot.ai() === true;
      });
    };
    ko.computed(function () {
      _.forEach(aiSlots(), function (slot) {
        var commander = slot.commander();
        if (!commander || _.has(foreign, commander)) return;
        foreign[commander] = false;
        look(commander, commander);
      });
    });

    var pick = model.assignRandomAI;
    model.assignRandomAI = function () {
      var names = model.aiPersonalityNames;
      var unfit = _.some(aiSlots(), function (slot) {
        return /Random/.test(slot.aiPersonality()) && foreign[slot.commander()];
      });
      if (unfit) model.aiPersonalityNames = function () { return _.without(names(), harrow.name); };
      try {
        return pick.apply(model, arguments);
      } finally {
        model.aiPersonalityNames = names;
      }
    };
  } catch (e) {
    console.error("Harrow AI: could not guard the random AI", e);
  }
})();
