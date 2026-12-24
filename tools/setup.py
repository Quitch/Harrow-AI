"""python setup.py --queller <Queller-AI checkout> --aibf <AI-Bugfixes checkout> [--queller-ref develop] [--aibf-ref develop] [--factions <folder of mod zips>]
Builds tools/local: a private copy of the game's server scripts with ai_match.js added, the unit table, the opponents' files and
personalities, and the engine vocabulary that lint.py reads. Nothing in tools/local belongs to this repo, so it is never committed."""
import argparse
import io
import os
import shutil
import subprocess
import sys
import tarfile
import zipfile

from paths import LOCAL, MEDIA, TOOLS

FACTIONS = {"legion": "com.pa.legion-expansion-server", "bugs": "com.pa.ferretmaster.bugs", "exiles": "com.pa.nik.exiles"}
LOBBY_SCRIPT = "ui/mods/com.pa.quitch.qquellerai/new_game.js"


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], check=True, stdout=subprocess.PIPE).stdout


def fresh(name):
    """An empty folder for a mod's files"""
    out = os.path.join(LOCAL, "src", name)
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    return out


def export(repo, ref, name):
    with tarfile.open(fileobj=io.BytesIO(git(repo, "archive", ref, "pa"))) as t:
        t.extractall(fresh(name), filter="data")


def unpack(zips, name, mod):
    with zipfile.ZipFile(os.path.join(zips, mod + ".zip")) as z:
        z.extractall(fresh(name), [n for n in z.namelist() if n.startswith("pa/")])


def keep(repo, ref, path, name):
    with open(os.path.join(LOCAL, name), "wb") as f:
        f.write(git(repo, "show", ref + ":" + path))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--queller", required=True)
    ap.add_argument("--queller-ref", default="develop")
    ap.add_argument("--aibf", required=True)
    ap.add_argument("--aibf-ref", default="develop")
    ap.add_argument("--factions", help="folder that holds the Legion, Bug Faction and Exiles server mods as zips, for example PA's own download folder")
    args = ap.parse_args()
    if not os.path.isdir(MEDIA):
        sys.exit("no game install at %s: set PA_DIR" % MEDIA)
    scripts = os.path.join(LOCAL, "server-script")
    shutil.rmtree(scripts, ignore_errors=True)
    shutil.copytree(os.path.join(MEDIA, "server-script"), scripts)
    shutil.copyfile(os.path.join(TOOLS, "server-script", "ai_match.js"), os.path.join(scripts, "states", "ai_match.js"))
    export(args.queller, args.queller_ref, "queller")
    export(args.aibf, args.aibf_ref, "aibf")
    for name, mod in FACTIONS.items() if args.factions else ():
        unpack(args.factions, name, mod)
    keep(args.queller, args.queller_ref, LOBBY_SCRIPT, "queller_new_game.js")
    keep(args.queller, "develop", "docs/engine-vocabulary.md", "engine-vocabulary.md")
    subprocess.run(["node", os.path.join(TOOLS, "personalities.js"), os.path.join(LOCAL, "queller_new_game.js"), os.path.join(LOCAL, "opponents.json")],
                   check=True, env={**os.environ, "PA_MEDIA": MEDIA})
    with open(os.path.join(LOCAL, "units.txt"), "w", encoding="utf8") as f:
        subprocess.run([sys.executable, os.path.join(TOOLS, "stats.py")], check=True, stdout=f, cwd=TOOLS)
    print("ready:", LOCAL)


if __name__ == "__main__":
    main()
