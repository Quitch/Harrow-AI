"""python early.py exp-q3 exp-orb1 ...: how likely a win is from the state of a game at ten minutes. Fits it on the games of finished series, prints how good it is
on maps that it didn't see, and writes early.json, which fact.py reads. Orbital maps get a fit of their own."""
import argparse
import json
import math
import os
import sys
from collections import defaultdict

from games import pools
from paths import TOOLS, WORK
from stats import table, worth

AT, NEAR = 600, 25   # the state that counts, in game seconds, and how far off a sample may be
FILE = os.path.join(TOOLS, "early.json")
FEATURES = (("extractors", 3), ("army", 1500), ("factories", 1), ("advanced factories", 1), ("aircraft", 800), ("metal used", 5000), ("power", 2), ("fabbers", 2))


def kind(types):
    if "MetalProduction" in types:
        return "extractors"
    if "Structure" in types and "EnergyProduction" in types:
        return "power"
    if "Structure" in types:
        return "factories" if "Factory" in types else None
    if "Fabber" in types:
        return "fabbers"
    if "Mobile" in types and "Offense" in types and "Commander" not in types:
        return "aircraft" if "Air" in types else "army"
    return None


def holdings(units, lost, known):
    """What one side has: numbers of buildings and fabbers, and metal in units"""
    out = defaultdict(float)
    for path, number in units.items():
        unit = known.get(path)
        what = kind(unit[13]) if unit else None
        if what:
            out[what] += number * (unit[2] if what in ("army", "aircraft") else 1)
            out["advanced factories"] += number * (what == "factories" and "Advanced" in unit[13])
    out["metal used"] = worth(units, known) + worth(lost, known)
    return out


def state(samples, seat, known):
    """ln(mine / theirs) for each feature near ten minutes, or None when the game had ended"""
    sample = min(samples, key=lambda s: abs(s["t"] - AT), default=None)
    if not sample or abs(sample["t"] - AT) > NEAR or "lost" not in sample:
        return None
    mine, theirs = (holdings(sample["units"][i], sample["lost"][i], known) for i in (seat, 1 - seat))
    return [math.log((mine[name] + spare) / (theirs[name] + spare)) for name, spare in FEATURES]


def chance(weights, features):
    total = weights[0] + sum(w * x for w, x in zip(weights[1:], features))
    return 1 / (1 + math.exp(-total))


def solve(matrix, vector):
    """Gaussian elimination for a small positive definite system"""
    rows = [list(row) + [v] for row, v in zip(matrix, vector)]
    size = len(rows)
    for i in range(size):
        for j in range(i + 1, size):
            share = rows[j][i] / rows[i][i]
            rows[j] = [b - share * a for a, b in zip(rows[i], rows[j])]
    out = [0.0] * size
    for i in reversed(range(size)):
        out[i] = (rows[i][size] - sum(rows[i][j] * out[j] for j in range(i + 1, size))) / rows[i][i]
    return out


def fit(states, results, hold=1.0, steps=30):
    """Logistic regression by Newton's method. hold keeps the weights small."""
    cases = [[1.0] + list(s) for s in states]
    size = len(cases[0])
    weights = [0.0] * size
    for _ in range(steps):
        slope = [hold * w * (i > 0) for i, w in enumerate(weights)]
        bend = [[hold * (i == j) for j in range(size)] for i in range(size)]
        for case, result in zip(cases, results):
            p = chance(weights, case[1:])
            for i in range(size):
                slope[i] += case[i] * (p - result)
                for j in range(size):
                    bend[i][j] += p * (1 - p) * case[i] * case[j]
        weights = [w - d for w, d in zip(weights, solve(bend, slope))]
    return weights


def right_order(chances, results):
    """How often a game that was won had the higher chance of the two, over all pairs of a won and a lost game: 0.5 is a guess"""
    won = [c for c, r in zip(chances, results) if r == 1]
    lost = [c for c, r in zip(chances, results) if r == 0]
    pairs = [(a > b) + (a == b) / 2 for a in won for b in lost]
    return sum(pairs) / len(pairs) if pairs else float("nan")


def played(series, known):
    """(map, state, points) for each game of a series that lasted ten minutes. Harrow is the side whose version is in v/."""
    root = os.path.join(WORK, "games", series)
    for name in sorted(os.listdir(root)):
        path = os.path.join(root, name)
        if not os.path.exists(os.path.join(path, "results.json")):
            continue
        with open(os.path.join(path, "results.json"), encoding="utf8") as f:
            game = json.load(f)[0]
        if game["result"] == "void":
            continue
        if game["a"].startswith("v/") == game["b"].startswith("v/"):
            sys.exit("%s: a fit needs games of a Harrow version against an opponent" % series)
        seat = 0 if game["a"].startswith("v/") else 1
        with open(os.path.join(path, game["gid"], "samples.json"), encoding="utf8") as f:
            found = state(json.load(f), seat, known)
        if found:
            yield game["map"], found, {"draw": 0.5}.get(game["winner"], float(game["winner"].startswith("v/")))


def group(map_name, types):
    return "orbital" if types.get(map_name) == "orbital" else "ground"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("series", nargs="+")
    args = ap.parse_args(argv)
    known, types, games = table(), pools("classes.json"), defaultdict(list)
    for series in args.series:
        for game in played(series, known):
            games[group(game[0], types)].append(game)
    if not games:
        sys.exit("no game there lasted ten minutes")
    out = {}
    if os.path.exists(FILE):   # maps of a type that these series don't have keep their fit
        with open(FILE, encoding="utf8") as f:
            out = json.load(f)
    for name, found in sorted(games.items()):
        blind = []
        for place in sorted({g[0] for g in found}):   # each map judged by a fit that didn't see it
            others = [g for g in found if g[0] != place]
            weights = fit([g[1] for g in others], [g[2] for g in others]) if others else [0.0] * (len(FEATURES) + 1)
            blind += [(chance(weights, g[1]), g[2]) for g in found if g[0] == place]
        out[name] = [round(w, 3) for w in fit([g[1] for g in found], [g[2] for g in found])]
        print("%s: %d games, right order %.2f" % (name, len(found), right_order(*zip(*blind))))
    with open(FILE, "w", encoding="utf8", newline="\n") as f:
        f.write(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
