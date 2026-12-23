"""python curve.py <games/out> [gid-substring]: economy and army metal per side over time, from samples."""
import json, os, sys, glob
from stats import res
from paths import LOCAL
U = {r[1]: r for r in json.load(open(os.path.join(LOCAL, "units.json")))}
def key(p): return p.split("?")[0]
def summ(u):
    o = dict(mex=0, pw=0, fac=0, fab=0, army=0, inc=0, air=0, towers=0, t2=0, n=0)
    for p, n in u.items():
        r = U.get(key(p)); 
        if not r: continue
        ty = r[13]; o["n"] += n; o["inc"] += r[9] * n
        if "MetalProduction" in ty: o["mex"] += n
        elif "EnergyProduction" in ty and "Structure" in ty: o["pw"] += n
        elif "Factory" in ty: o["fac"] += n; o["t2"] += n * ("Advanced" in ty)
        elif "Fabber" in ty: o["fab"] += n
        elif "Structure" in ty and "Defense" in ty: o["towers"] += n
        elif "Mobile" in ty and "Offense" in ty and "Commander" not in ty:
            if "Air" in ty: o["air"] += r[2] * n
            else: o["army"] += r[2] * n
    return o
if __name__ == "__main__":
    for d in sorted(glob.glob(os.path.join(sys.argv[1], "*", "samples.json"))):
        if len(sys.argv) > 2 and sys.argv[2] not in d: continue
        s = json.load(open(d)); print(os.path.basename(os.path.dirname(d)))
        step = max(1, len(s) // 14)
        for x in s[::step]:
            a, b = summ(x["units"][0]), summ(x["units"][1])
            f = lambda o: "inc%4d mex%3d pw%3d fac%2d(%d) fab%2d tow%2d army%6d air%5d" % (o["inc"], o["mex"], o["pw"], o["fac"], o["t2"], o["fab"], o["towers"], o["army"], o["air"])
            print("%5d | %s | %s" % (x["t"], f(a), f(b)))
