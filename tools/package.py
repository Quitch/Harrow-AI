"""python package.py <tree folder> [out folder]: turns a generated tree (personality.json + pa/) into the mod. The default out folder is this repo.
Replaces out/pa/ai_harrow and the lobby script. modinfo.json is written by hand and copied to any other out folder."""
import json, os, shutil, sys
from paths import REPO
src, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else REPO)
p = json.load(open(os.path.join(src, "personality.json"))); tree = os.path.join(out, "pa", "ai_harrow")
shutil.rmtree(tree, ignore_errors=True); shutil.copytree(os.path.join(src, "pa", "ai_harrow"), tree)
ui = os.path.join(out, "ui", "mods", "com.pa.quitch.harrow"); os.makedirs(ui, exist_ok=True)
if out != REPO: shutil.copyfile(os.path.join(REPO, "modinfo.json"), os.path.join(out, "modinfo.json"))
js = '''// Adds Harrow to the lobby's AI list. ES5 only: this must parse on Chromium 40.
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
''' % json.dumps(p, indent=2).replace("\n", "\n  ")
open(os.path.join(ui, "new_game.js"), "w", newline="\n").write(js)
print("packaged", src, "->", out)
