"""python duel.py --race bugs --metal 3000 bug_grunt bug_belcher ... [--against bug_scorcher ...] [--other legion]: a bench for units.
Two groups that cost the same are dropped close to each other on open ground, and the same version of Harrow leads both, with no income. Every unit meets every other one, or
only those of --against, each time from both seats at the same place (--at gives other places, for ships). Prints the share of its metal that the row's group keeps, less the share that the
column's group keeps. A mix is one entry: tin:0.5+can:0.5. Towers, terrain, and mixed armies aren't tested, so a change still needs a series."""
import argparse
import itertools
import math
import os
import shutil
import sys

import play
from games import in_lanes, tidy
from paths import WORK
from stats import read_json, table

FLAT = ("Castle", "Turnpike")
METAL = 2   # its column in the unit table
DROP_AT, WIDE, SPACE, FROM_STARTS = 15, 8, 10, 300


def group(entry, metal, units):
    """{path: how many} for an entry such as tin or tin:0.5+can:0.5"""
    paths = {path.rsplit("/", 1)[1].removesuffix(".json"): path for path in units}
    out = {}
    for part in entry.split("+"):
        name, _, share = part.partition(":")
        if name not in paths:
            sys.exit("no unit " + name)
        out[paths[name]] = max(1, round(metal * float(share or 1) / units[paths[name]][METAL]))
    return out


def open_places(planet):
    """Metal spots away from the starts: open ground that a land unit can reach"""
    starts = planet["landing_zones"]["list"]
    return [spot for spot in planet["metal_spots"] if all(math.dist(spot, start) > FROM_STARTS for start in starts)]


def beside(spot, along, across):
    """A point on the ground, so far along and across from a spot"""
    height = math.hypot(*spot)
    up = [x / height for x in spot]
    pole = (0, 0, 1) if abs(up[2]) < 0.9 else (1, 0, 0)
    east = [up[1] * pole[2] - up[2] * pole[1], up[2] * pole[0] - up[0] * pole[2], up[0] * pole[1] - up[1] * pole[0]]
    east = [x / math.hypot(*east) for x in east]
    north = [up[1] * east[2] - up[2] * east[1], up[2] * east[0] - up[0] * east[2], up[0] * east[1] - up[1] * east[0]]
    point = [s + along * e + across * n for s, e, n in zip(spot, east, north)]
    return [x * height / math.hypot(*point) for x in point]


def block(units, spot, gap, side):
    """[(path, position)]: rows of eight, the first row half the gap from the spot, on one side of it"""
    paths = [path for path, many in units.items() for _ in range(many)]
    return [(path, beside(spot, side * (gap / 2 + SPACE * (i // WIDE)), SPACE * (i % WIDE - (WIDE - 1) / 2))) for i, path in enumerate(paths)]


def drops(row, column, seat, spot, gap):
    """The two groups in the order of the armies, and what to drop. The seat changes the army and the side of the spot, so that neither helps one group."""
    sides = [column, row] if seat else [row, column]
    return sides, [(army, path, at) for army, units in enumerate(sides) for path, at in block(units, spot, gap, 1 - 2 * army)]


def left(standing, units, table_of):
    """The share of a group's metal that still stands"""
    return sum(table_of[path][METAL] * min(many, standing.get(path, 0)) for path, many in units.items()) / sum(table_of[path][METAL] * many for path, many in units.items())


def judge(samples, sides, table_of):
    """The first group's share less the second's when one is gone, or at the end. None when a fifth of a group never got to the ground."""
    shares = [[left(standing, units, table_of) for standing, units in zip(sample["units"], sides)] for sample in samples]
    if not shares or min(max(share[i] for share in shares) for i in (0, 1)) < 0.8:
        return None
    first = next(i for i, share in enumerate(shares) if min(share) >= 0.5)
    end = next((share for share in shares[first:] if min(share) <= 0.1), shares[-1])
    return end[0] - end[1]


def ground(places, place, systems):
    """The map and the point for a place's number: one of the given places, or a metal spot on a flat map"""
    if places:
        name, _, point = places[place % len(places)].partition(":")
        return name, [float(x) for x in point.split(",")]
    name = FLAT[place % len(FLAT)]
    spots = open_places(systems[name]["planets"][0])
    return name, spots[7 * place % len(spots)]


def fights(rows, columns, repeat):
    """(row, column, place, seat): two seats at each place"""
    pairs = list(itertools.product(rows, columns)) if columns else list(itertools.combinations(rows, 2))
    return [(row, column, place, seat) for place in range(repeat) for row, column in pairs for seat in (0, 1)]


def lines(found, rows, columns):
    """The table as text"""
    def cell(row, column):
        known = found.get((row, column)) or [-x for x in found.get((column, row), [])]
        return sum(known) / len(known) if known else None
    out = [" " * 24 + "".join("%12s" % name[-11:] for name in columns) + "        mean"]
    for row in rows:
        cells = [cell(row, column) for column in columns]
        known = [x for x in cells if x is not None]
        out.append("%-24s" % row[:23] + "".join("%12s" % ("" if x is None else "%+.2f" % x) for x in cells) + "%+12.2f" % (sum(known) / max(1, len(known))))
    return out


def options(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("units", nargs="+")
    ap.add_argument("--against", nargs="+", default=[])
    ap.add_argument("--at", nargs="+", default=[], help="places to fight at, for example Skaro:659,196,35, in place of open ground on flat maps")
    ap.add_argument("--race", default="", help="legion, bugs, or exiles")
    ap.add_argument("--other", help="the faction of the groups of --against, where it's another one. mla is the base game's")
    ap.add_argument("--lead", required=True, help="the version that leads both sides, for example v/mine")
    ap.add_argument("--metal", type=float, default=3000)
    ap.add_argument("--gap", type=float, default=100, help="between the front rows. Groups that don't see each other don't fight")
    ap.add_argument("--repeat", type=int, default=2)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--port", type=int, default=26000)
    ap.add_argument("--out", default="duel")
    args = ap.parse_args(argv)
    if args.other and not args.against:
        ap.error("--other needs --against")
    return args


def main(argv=None):
    args = options(argv)
    known = table()
    armies = {entry: group(entry, args.metal, known) for entry in args.units + args.against}
    who = [tidy(args.lead) + ("@" + race if race not in ("", "mla") else "") for race in (args.race, args.other or args.race)]
    game = play.options(["--out", args.out, "--draw", "130", "--sample", "5", "--econ", "0", "--port", str(args.port), "--wall", "240"])
    game.cores, game.free, game.costs = play.cores(), 0, {}   # a fight is short and has no economy, so it takes little memory
    game.systems = {system["name"]: system for system in read_json(play.SYSTEMS)}
    folder = os.path.join(WORK, "games", args.out)
    shutil.rmtree(folder, ignore_errors=True)
    os.makedirs(folder)
    entrants = play.Entrants(who)
    entrants.zip_all(folder)
    found = {}

    def work(job):
        number, (row, column, place, seat) = job
        name, spot = ground(args.at, place, game.systems)
        sides, dropped = drops(armies[row], armies[column], seat, spot, args.gap)
        done = play.play((number, "%03d" % number, tuple(who[::-1] if seat else who), name), folder, entrants, game, {"at": DROP_AT, "units": dropped})
        score = judge(read_json(os.path.join(folder, done["gid"], "samples.json")), sides, known)
        if done["result"] == "void" or score is None:
            print("%s v %s on %s: %s" % (row, column, name, "the fight never ended" if done["result"] == "void" else "not all of them got to the ground"), flush=True)
        else:
            found.setdefault((row, column), []).append(-score if seat else score)
    in_lanes(work, list(enumerate(fights(args.units, args.against, args.repeat), 1)), args.jobs)
    print("\n".join(lines(found, args.units, args.against or args.units)))


if __name__ == "__main__":
    main()
