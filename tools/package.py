"""python package.py <tree folder> [out folder]: turns a generated tree (personality.json + pa/) into the mod. The default out folder is this repo.
Replaces out/pa/ai_harrow and the lobby script. modinfo.json is written by hand and copied to any other out folder."""
import json
import os
import shutil
import sys

from paths import REPO

SCRIPT = '''// Adds Harrow to the lobby's AI list. ES5 only: this must parse on Chromium 40.
(function () {
  var harrow = %s;

  try {
    var all = model.aiPersonalities();
    all[harrow.name] = harrow;
    model.aiPersonalities.valueHasMutated();
  } catch (e) {
    console.error("Harrow AI: could not add the personality", e);
  }
})();
'''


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
        f.write(SCRIPT % json.dumps(personality, indent=2).replace("\n", "\n  "))
    print("packaged", tree, "->", out)


if __name__ == "__main__":
    main(*sys.argv[1:3])
