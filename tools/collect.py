"""python collect.py <folder under work/games> ...: adds each game's outcome to docs/results.csv (one row a game), replacing rows of the same series"""
import csv, glob, json, os, sys
from paths import REPO, TOOLS, WORK
OUT = os.path.join(REPO, "docs", "results.csv"); HEAD = ["series", "version", "opponent", "map", "type", "harrow_seat", "result", "minutes"]
types = json.load(open(os.path.join(TOOLS, "classes.json"))); rows = []
if os.path.exists(OUT):
    with open(OUT, encoding="utf8", newline="") as f: rows = [r for r in csv.DictReader(f)]
for name in sys.argv[1:]:
    series = name[4:] if name.startswith("exp-") else name; rows = [r for r in rows if r["series"] != series]
    d = os.path.join(WORK, "games", name)
    for f in sorted(glob.glob(os.path.join(d, "results.json")) + glob.glob(os.path.join(d, "*", "results.json"))):
        for g in json.load(open(f)):
            seat = 0 if "/" in g["a"] else 1; me, opp = (g["a"], g["b"]) if seat == 0 else (g["b"], g["a"])
            rows.append(dict(series=series, version=me.split("/")[-1], opponent=opp, map=g["map"], type=types.get(g["map"], "?"), harrow_seat=seat,
                result="win" if g["winner"] == me else "loss" if g["winner"] == opp else g["winner"], minutes=round(g["t"] / 60, 1) if g["t"] else ""))
with open(OUT, "w", encoding="utf8", newline="") as f: w = csv.DictWriter(f, HEAD, lineterminator="\n"); w.writeheader(); w.writerows(rows)
print(len(rows), "games in", OUT)
