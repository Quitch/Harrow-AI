"""python package.py <tree folder> [out folder]: turns a generated tree (personality.json + pa/) into the mod. The default out folder is this repo.
Replaces out/pa/ai_harrow and the lobby script. modinfo.json is written by hand and copied to any other out folder."""
import glob
import json
import os
import re
import shutil
import sys

from paths import REPO

SCRIPT = '''// Adds Harrow to the lobby's AI list. ES5 only: this must parse on Chromium 40.
(function () {
  var harrow = @HARROW@;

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
    var known = @MARKS@;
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
'''


def marks(data):
    """The type markers of the factions whose units a tree's unit map names"""
    found = set()
    for path in glob.glob(os.path.join(data, "unit_maps", "*.json")):
        with open(path, encoding="utf8") as f:
            found.update(re.findall(r"\bCustom\d+\b", f.read()))
    return ["UNITTYPE_" + mark for mark in sorted(found)]


def script(personality, known):
    """The lobby script"""
    return SCRIPT.replace("@HARROW@", json.dumps(personality, indent=2).replace("\n", "\n  ")).replace("@MARKS@", json.dumps(known))


def main(tree, out=REPO):
    tree, out = os.path.abspath(tree), os.path.abspath(out)
    with open(os.path.join(tree, "personality.json"), encoding="utf8") as f:
        personality = json.load(f)
    target, scripts = os.path.join(out, "pa", "ai_harrow"), os.path.join(out, "ui", "mods", "com.pa.quitch.harrow")
    shutil.rmtree(target, ignore_errors=True)
    shutil.copytree(os.path.join(tree, "pa", "ai_harrow"), target)
    os.makedirs(scripts, exist_ok=True)
    if out != REPO:
        shutil.copyfile(os.path.join(REPO, "modinfo.json"), os.path.join(out, "modinfo.json"))
    with open(os.path.join(scripts, "new_game.js"), "w", newline="\n", encoding="utf8") as f:
        f.write(script(personality, marks(target)))
    print("packaged", tree, "->", out)


if __name__ == "__main__":
    main(*sys.argv[1:3])
