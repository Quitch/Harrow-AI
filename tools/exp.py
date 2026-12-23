"""python exp.py --opp Idle --maps "A|B" --draw 300 --jobs 5 [--half] label: label2:param=v,param=v ...   A/B of generator parameters."""
import argparse, json, os, subprocess, sys, threading, queue
from curve import summ, U
from paths import TOOLS as R, WORK as ROOT
PY = sys.executable
ap = argparse.ArgumentParser(); ap.add_argument("variants", nargs="+"); ap.add_argument("--opp", default="Idle"); ap.add_argument("--maps", default="dev"); ap.add_argument("--draw", default="900")
ap.add_argument("--jobs", type=int, default=6); ap.add_argument("--half", action="store_true"); ap.add_argument("--tag", default="x"); ap.add_argument("--port", type=int, default=26000); ap.add_argument("--wall", default="900"); ap.add_argument("--at", default="120,180,240,300"); ap.add_argument("--reps", type=int, default=1)
a = ap.parse_args()
PL = json.load(open(os.path.join(R, "pools.json"))); CL = json.load(open(os.path.join(R, "classes.json")))
if a.maps in PL: a.maps = "|".join(PL[a.maps])
Q = queue.Queue(); res = {}
from lint import main as lint
for i, v in enumerate(a.variants):
    n, _, ps = v.partition(":")
    if n.startswith("@"):
        for r in range(a.reps):
            for j, m in enumerate(a.maps.split("|")): Q.put((n, m, r, len(a.maps.split("|")) * (i * a.reps + r) + j)); res.setdefault(n, [])
        continue
    d = os.path.join(ROOT, "v", a.tag + "-" + n); os.makedirs(d, exist_ok=True)
    subprocess.check_call([PY, "build.py", d] + [p for p in ps.split(",") if p], cwd=R)
    if lint(d): sys.exit("lint failed: " + n)
    for r in range(a.reps):
        for j, m in enumerate(a.maps.split("|")): Q.put((n, m, r, len(a.maps.split("|")) * (i * a.reps + r) + j)); res.setdefault(n, [])
def lane():
    while True:
        try: n, m, r, k = Q.get_nowait()
        except queue.Empty: return
        out = "exp-%s/%s-%d-%d" % (a.tag, n.strip("@"), r, k); who = n[1:] if n[0] == "@" else "v/%s-%s" % (a.tag, n)
        subprocess.run([PY, "play.py", "--a", who, "--b", a.opp, "--maps", m, "--jobs", "1", "--out", out, "--draw", a.draw, "--sample", "10" if float(a.draw) <= 420 else "30", "--wall", a.wall, "--adj", "3", "--port", str(a.port + 4 * k)] + (["--half"] if a.half else []), cwd=R, stdout=subprocess.DEVNULL)
        o = os.path.join(ROOT, "games", out)
        for g in json.load(open(os.path.join(o, "results.json"))): res[n].append((m, g, json.load(open(os.path.join(o, g["gid"], "samples.json")))))
jobs = sorted(Q.queue, key=lambda x: (x[2], x[3] % len(a.maps.split("|")))); Q = queue.Queue(); [Q.put(x) for x in jobs]
ts = [threading.Thread(target=lane) for _ in range(a.jobs)]; [t.start() for t in ts]; [t.join() for t in ts]
at = [int(x) for x in a.at.split(",")]
val = lambda u: sum(U[p][2] * n for p, n in u.items() if p in U and "Commander" not in U[p][13])
import math
base = None
for n, gs in res.items():
    if a.opp != "Idle":
        sc = {}
        for m, g, s in gs:
            if not s: continue
            i = 0 if g["a"] != a.opp else 1; r = math.log((val(s[-1]["units"][i]) + 300) / (val(s[-1]["units"][1 - i]) + 300))
            if g["winner"] not in ("draw", "void"): r = 2.5 if g["winner"] != a.opp else -2.5
            sc.setdefault(m, []).append(max(-2.5, min(2.5, r)))
        sc = {m: sum(v) / len(v) for m, v in sc.items()}; xs = list(sc.values()); mu = sum(xs) / max(1, len(xs)); se = (sum((x - mu) ** 2 for x in xs) / max(1, len(xs) - 1) / max(1, len(xs))) ** .5
        base = base or sc; df = [sc[m] - base[m] for m in sc if m in base]; dm = sum(df) / max(1, len(df)); ds = (sum((x - dm) ** 2 for x in df) / max(1, len(df) - 1) / max(1, len(df))) ** .5
        by = {}
        for m, x in sc.items(): by.setdefault(CL.get(m, "?"), []).append(x)
        cls = "  ".join("%s %+.2f (%d)" % (k, sum(v) / len(v), len(v)) for k, v in sorted(by.items()))
        print("SCORE %-12s %+.2f +-%.2f  ahead on %d/%d  v first %+.2f +-%.2f" % (n, mu, se, sum(x > 0 for x in xs), len(xs), dm, ds) + "  | " + cls)
    w = sum(g["winner"] not in (a.opp, "draw", "void") for _, g, _ in gs); l = sum(g["winner"] == a.opp for _, g, _ in gs)
    line = "%-14s W%d L%d D%d |" % (n, w, l, len(gs) - w - l)
    for t in at:
        mine, foe = [], []
        for _, g, s in gs:
            x = [q for q in s if q["t"] <= t + 5]
            if not x or x[-1]["t"] < t - 40: continue
            i = 0 if g["a"] != a.opp else 1; mine.append((summ(x[-1]["units"][i]), val(x[-1]["units"][i]))); foe.append((summ(x[-1]["units"][1 - i]), val(x[-1]["units"][1 - i])))
        if not mine: continue
        av = lambda L, f: sum(f(o) for o in L) / len(L)
        line += " t%d inc%3.0f fab%4.1f val%5.0f army%5.0f" % (t, av(mine, lambda o: o[0]["inc"]), av(mine, lambda o: o[0]["fab"]), av(mine, lambda o: o[1]), av(mine, lambda o: o[0]["army"]))
        if a.opp != "Idle": line += " (foe inc%3.0f val%5.0f army%5.0f)" % (av(foe, lambda o: o[0]["inc"]), av(foe, lambda o: o[1]), av(foe, lambda o: o[0]["army"]))
        line += " |"
    print(line)
    if a.opp != "Idle":
        tot = [{}, {}]
        for _, g, s in gs:
            i = 0 if g["a"] != a.opp else 1; L = s[-1].get("lost") if s else None
            if not L: continue
            for k, j in ((0, i), (1, 1 - i)):
                for p, c in L[j].items():
                    if p in U and "Commander" not in U[p][13]: tot[k][U[p][0]] = tot[k].get(U[p][0], 0) + c * U[p][2]
        sm = [sum(x.values()) for x in tot]
        if sm[0]: print("   lost %6.0fk mine %6.0fk foe  trade %.2f | mine: %s | foe: %s" % (sm[0] / 1000, sm[1] / 1000, sm[1] / sm[0], " ".join("%s %d%%" % (p, 100 * v / sm[0]) for p, v in sorted(tot[0].items(), key=lambda q: -q[1])[:9]), " ".join("%s %d%%" % (p, 100 * v / sm[1]) for p, v in sorted(tot[1].items(), key=lambda q: -q[1])[:9])))
