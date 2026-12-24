"""python shoreline.py <units.jsonl>...: do ships stop out of reach of every enemy, away from home? From recorded client games (each unit's position every 25 s).
A stop is a warship that moves less than 12 for two samples or more, over 200 from where its side's ships gather, with no enemy on the surface
inside its longest weapon range the whole time. For each side: stops, how long, how far the nearest enemy structure was, and where the ship went next. A trip is a sail of over 200 from there and back to within
120; "for nothing" means that no enemy on the surface was ever in weapon range at a sample. Idle is the share of samples away from home, out of reach, in which
the ship had moved less than 12 since the last one."""
import json, math, sys, os
from collections import Counter, defaultdict
from paths import LOCAL
U = {r[1]: r for r in json.load(open(os.path.join(LOCAL, "units.json")))}
ship = lambda s: s in U and "Naval" in U[s][13] and "Mobile" in U[s][13] and U[s][4] > 0 and "Fabber" not in U[s][13]
fixed = lambda s: s in U and "Structure" in U[s][13]
air = lambda s: s in U and ("Air" in U[s][13] or "Orbital" in U[s][13]) and "Structure" not in U[s][13]
def dist(a, b):
    if a[0] != b[0]: return 1e9
    return math.dist(a[1:], b[1:])
med = lambda v: sorted(v)[len(v) // 2] if v else 0
for f in sys.argv[1:]:
    L = [json.loads(l) for l in open(f, encoding="utf8")]; h = L[0]; L = L[1:]; B = h["bArmy"] - 1
    print("==", h["map"], os.path.basename(f))
    for side in (B, 1 - B):
        track = defaultdict(list); spec = {}
        for k, r in enumerate(L):
            for s, ids in r["armies"][side].items():
                if ship(s):
                    for u in ids:
                        if str(u) in r["pos"]: track[u].append((k, r["pos"][str(u)])); spec[u] = s
        yards = [t[0][1] for t in track.values()]
        home = min(yards, key=lambda p: sum(dist(p, q) for q in yards)) if yards else None
        stops = []; far = trips = empty = idle = away = 0
        def reach(u, k, p):
            E = [L[k]["pos"].get(str(x)) for s, ids in L[k]["armies"][1 - side].items() if not air(s) for x in ids]
            return min((dist(p, q) for q in E if q), default=1e9) <= U[spec[u]][5] + 15
        for u, t in track.items():
            if any(dist(p, home) > 200 for _, p in t): far += 1
            out = None
            for n, (k, p) in enumerate(t):
                d = dist(p, home); hit = reach(u, k, p) if d > 200 or out is not None else False
                if d > 200:
                    away += 1; idle += n > 0 and not hit and dist(p, t[n - 1][1]) < 12; out = bool(out) or hit
                elif out is not None and d < 120: trips += 1; empty += not out; out = None
                elif out is not None: out = out or hit
            i = 0
            while i < len(t):
                j = i
                while j + 1 < len(t) and dist(t[j + 1][1], t[i][1]) < 12: j += 1
                if j - i >= 2 and dist(t[i][1], home) > 200:
                    near = []; base = []
                    for k, p in t[i:j + 1]:
                        E = [(s, L[k]["pos"].get(str(x))) for s, ids in L[k]["armies"][1 - side].items() for x in ids]
                        near.append(min((dist(p, q) for s, q in E if q and not air(s)), default=1e9)); base.append(min((dist(p, q) for s, q in E if q and fixed(s)), default=1e9))
                    if min(near) > U[spec[u]][5]:
                        after = t[j + 1:]; end = "dies" if not after and j + 1 == len(t) and t[j][0] < len(L) - 1 else "stays to the end" if not after else "goes home" if min(dist(p, home) for _, p in after) < 120 else "moves on"
                        stops.append((round(L[t[j][0]]["sim"] - L[t[i][0]]["sim"]), round(min(near)), round(min(base)), end, U[spec[u]][0], round(L[t[i][0]]["sim"])))
                i = max(j, i + 1)
        print("  %s ships %3d, left home %3d, trips home %2d (%d for nothing), idle %d of %d, stops out of reach %3d" % ("Harrow  " if side == B else "opponent", len(track), far, trips, empty, idle, away, len(stops)) + ("; median %d s, nearest enemy %d, nearest enemy structure %d; then %s; %s" % (med([s[0] for s in stops]), med([s[1] for s in stops]), med([s[2] for s in stops]), dict(Counter(s[3] for s in stops)), dict(Counter(s[4] for s in stops))) if stops else ""))
