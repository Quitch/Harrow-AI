"""python milestone.py v/x --opp Absurd --types land,hybrid,orbital [--jobs 9] [--show]: one version on the development maps of each type, both
seats, 48 games a type, to 60 minutes. A type is a milestone at 60% (docs/testing.md). Games that already have a result aren't played again."""
import argparse, json, os, queue, subprocess, sys, threading
from paths import TOOLS as R, WORK
POOL = dict(land=("land24", 1), hybrid=("hybrid12", 2), orbital=("space", 3))   # maps, and how often each is played from each seat
ap = argparse.ArgumentParser(); ap.add_argument("v"); ap.add_argument("--opp", default="Absurd"); ap.add_argument("--types", default="land,hybrid,orbital")
ap.add_argument("--jobs", type=int, default=9); ap.add_argument("--draw", default="3600"); ap.add_argument("--port", type=int, default=40000); ap.add_argument("--race", default=""); ap.add_argument("--show", action="store_true")
a = ap.parse_args(); PL = json.load(open(os.path.join(R, "pools.json"))); me, op = a.v + a.race, a.opp + a.race
out = lambda t, m, s, r: "ms-%s/%s/%s-%d-%d" % ((a.v.split("/")[-1] + "-" + a.opp + a.race).replace("@", "-"), t, m.replace(" ", ""), s, r)
jobs = [(t, m, s, r) for t in a.types.split(",") for r in range(POOL[t][1]) for m in PL[POOL[t][0]] for s in (0, 1)]; res = {}
def read(j):
    f = os.path.join(WORK, "games", out(*j), "results.json")
    if os.path.exists(f):
        g = json.load(open(f))[0]
        if g["result"] != "void": res[j] = (1 if g["winner"] == me else 0 if g["winner"] == op else .5)
    return j in res
todo = [(k, j) for k, j in enumerate(jobs) if not read(j)]; Q = queue.Queue(); [Q.put(x) for x in todo]
def lane():
    while True:
        try: k, j = Q.get_nowait()
        except queue.Empty: return
        t, m, s, r = j; x, y = (op, me) if s else (me, op)
        subprocess.run([sys.executable, "play.py", "--a", x, "--b", y, "--maps", m, "--jobs", "1", "--half", "--out", out(*j), "--draw", a.draw, "--wall", "3600", "--port", str(a.port + 4 * k)], cwd=R, stdout=subprocess.DEVNULL); read(j)
if not a.show: ts = [threading.Thread(target=lane) for _ in range(a.jobs)]; [t.start() for t in ts]; [t.join() for t in ts]
print("%s v %s" % (me, op))
for t in a.types.split(","):
    x = {j: v for j, v in res.items() if j[0] == t}
    if not x: continue
    n, p = len(x), sum(x.values()); v = list(x.values())
    print("%-8s %.1f of %d = %.0f%%  W%d L%d D%d  %s" % (t, p, n, 100 * p / n, v.count(1), v.count(0), v.count(.5), "MILESTONE" if n >= 48 and p >= .6 * n else "" if n < 48 else "below 60%"))
    print("   ", "  ".join("%s %g/%d" % (m, sum(q for j, q in x.items() if j[1] == m), sum(j[1] == m for j in x)) for m in PL[POOL[t][0]]))
