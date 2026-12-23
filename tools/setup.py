"""python setup.py --queller <Queller-AI checkout> --aibf <AI-Bugfixes checkout> [--queller-ref develop] [--aibf-ref develop]
Builds tools/local: a private copy of the game's server scripts with ai_match.js added, the unit table, the opponents' files and
personalities, and the engine vocabulary that lint.py reads. Nothing in tools/local belongs to this repo, so it is never committed."""
import argparse, io, os, shutil, subprocess, sys, tarfile
from paths import LOCAL, MEDIA, TOOLS

def git(repo, *args): return subprocess.run(["git", "-C", repo] + list(args), check=True, stdout=subprocess.PIPE).stdout

def export(repo, ref, name):
    out = os.path.join(LOCAL, "src", name); shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    with tarfile.open(fileobj=io.BytesIO(git(repo, "archive", ref, "pa"))) as t: t.extractall(out, filter="data")

ap = argparse.ArgumentParser()
ap.add_argument("--queller", required=True); ap.add_argument("--queller-ref", default="develop")
ap.add_argument("--aibf", required=True); ap.add_argument("--aibf-ref", default="develop")
a = ap.parse_args()
if not os.path.isdir(MEDIA): sys.exit("no game install at %s: set PA_DIR" % MEDIA)
scripts = os.path.join(LOCAL, "server-script"); shutil.rmtree(scripts, ignore_errors=True)
shutil.copytree(os.path.join(MEDIA, "server-script"), scripts)
shutil.copyfile(os.path.join(TOOLS, "server-script", "ai_match.js"), os.path.join(scripts, "states", "ai_match.js"))
export(a.queller, a.queller_ref, "queller"); export(a.aibf, a.aibf_ref, "aibf")
def keep(ref, path, name):
    with open(os.path.join(LOCAL, name), "wb") as f: f.write(git(a.queller, "show", ref + ":" + path))
keep(a.queller_ref, "ui/mods/com.pa.quitch.qquellerai/new_game.js", "queller_new_game.js")
keep("develop", "docs/engine-vocabulary.md", "engine-vocabulary.md")
subprocess.run(["node", os.path.join(TOOLS, "personalities.js"), os.path.join(LOCAL, "queller_new_game.js"), os.path.join(LOCAL, "opponents.json")], check=True, env=dict(os.environ, PA_MEDIA=MEDIA))
with open(os.path.join(LOCAL, "units.txt"), "w", encoding="utf8") as f: subprocess.run([sys.executable, os.path.join(TOOLS, "stats.py")], check=True, stdout=f, cwd=TOOLS)
print("ready:", LOCAL)
