"""python planets.py <game dir> [seconds]: what one Harrow army has on each planet over time, from a game of a version built with probe=2 and played with
--debug. X extractors, F basic fabbers, W basic works, N land army (each "at least"), T gate, O orbital fabber, P launch pad, S fighters, C Commander,
E enemy on the surface, A enemy in orbit, and as this planet sees it: I orbital fabber on its way, G a finished gate anywhere, B PresenceOnOtherPlanet,
H PlanetWithoutPresence, Q PlanetWithoutFabberWithTeleporter, R OtherPlanetCanReceiveLandUnitAssistance, D ThisPlanetNeedsLandUnitAssistance. A letter shows if its test passed at any check in the step; a small letter, if it passed at some and failed at others"""
import os, re, sys
from collections import defaultdict
step = int(sys.argv[2]) if len(sys.argv) > 2 else 60; t = 0; D = defaultdict(lambda: defaultdict(lambda: defaultdict(set))); N = defaultdict(set)
rx = re.compile(r" - \S+_\d (.+?) Harrow Probe ([A-Z])(\d+) \w+ (true|false)$")
for l in open(os.path.join(sys.argv[1], "stdout.txt"), encoding="utf8", errors="replace"):
    if "AIM sample" in l: t = int(re.search(r'"t":(\d+)', l).group(1)); continue
    if "Harrow Probe" not in l: continue
    m = rx.search(l.rstrip())
    if m and m.group(4) == "false": N[m.group(1), t // step].add(m.group(2) + m.group(3))
    if m and m.group(4) == "true": D[m.group(1)][t // step][m.group(2)].add(int(m.group(3)))
    elif m: D[m.group(1)][t // step]
for p, S in D.items():
    print(p)
    for b in sorted(S):
        v = S[b]; print("  %5d  " % (b * step) + " ".join(("%s%-3s" % (k.lower() if k in "IGBHQRD" and k + "1" in N[p, b] else k, max(v[k]) if k in "XFWNS" else "")) if v[k] else "    " for k in "XFWNTOPSCEAIGBHQRD"))
