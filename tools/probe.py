"""python probe.py <game dir> [step]: per planet, share of checks true per step sim s, for the Probe entries (probe=1, --debug)."""
import re, sys, collections
T = 0; ST = int(sys.argv[2]) if len(sys.argv) > 2 else 60; B = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0])); names = []; pl = []
for l in open(sys.argv[1] + "/stdout.txt", encoding="utf8", errors="replace"):
    m = re.search(r'AIM sample \{"t":(\d+)', l)
    if m: T = int(m[1]); continue
    m = re.search(r"INFO Army: (\S+) - \1 (.*?) Harrow Probe (\w+) (?!PlanetCount)\w+ (true|false)", l)
    if m:
        c = B[(m[2], T // ST * ST)][m[3]]; c[m[4] == "true"] += 1
        if m[3] not in names: names.append(m[3])
        if m[2] not in pl: pl.append(m[2])
for p in pl:
    print("==", p); print("   t " + " ".join("%5s" % n for n in names))
    for q, t in sorted(B):
        if q == p: print("%4d " % t + " ".join("%5s" % ("%d%%" % (100 * B[(q, t)][n][1] / max(1, sum(B[(q, t)][n]))) if n in B[(q, t)] else "-") for n in names))
