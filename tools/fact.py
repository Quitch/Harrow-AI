"""python fact.py --opp qPlatinum --maps wet --tag p7 --base "a=1,b=2" M:x=1,y=2 F:z=3 ... : two-level factorial series.
Every factor is on in half the versions, so every game counts for every factor. One or two factors get every combination. With three to five it plays the half
design 2^(k-1), where the last factor's level is the product of the others: with five, no effect is mixed with another effect of one or two factors. With
six to eight it plays 16 versions, where no factor's effect is mixed with a pair's, but pairs are mixed with each other. Seats alternate by version and map.
Two measures: the score, and the lead: ln(my standing metal / theirs) averaged over 11 and 13 minutes, held within +-1.5, and at that limit once a game is
over. On series p7 the lead agreed with the score, and told factors apart with half as many games."""
import argparse
import itertools
import json
import math
import os
import sys
from collections import defaultdict
from typing import NamedTuple

import build
from games import in_lanes, play_one, points, pools, result, tidy
from lint import main as lint
from paths import WORK
from stats import table, worth

LATER = ((0, 1, 2), (1, 2, 3), (0, 2, 3), (0, 1, 3))   # factors five to eight are products of three of the first four
SEAT_BY = {1: 0, 2: 2, 3: 3, 4: 2, 5: 3}   # for each number of factors: a version's seat follows its first so many levels, and never one factor alone
LEAD_AT, LEAD_MOST, START_WORTH = (660, 780), 1.5, 500


class Game(NamedTuple):
    levels: tuple
    map: str
    score: float
    lead: float
    seat: int = 0


def design(factors, full=False):
    """One tuple of 0s and 1s for each version: which factors it has on"""
    if factors > 8 and not full:
        sys.exit("more than eight factors need --full")
    if full or factors < 3:
        return list(itertools.product((0, 1), repeat=factors))
    if factors > 5:
        return [v + tuple((sum(v[i] for i in three) + 1) % 2 for three in LATER[:factors - 4]) for v in itertools.product((0, 1), repeat=4)]
    return [v + ((sum(v) + factors) % 2,) for v in itertools.product((0, 1), repeat=factors - 1)]


def settings(text):
    pairs = (part.split("=", 1) for part in text.split(",") if part)
    return dict(pairs)   # an error for a part without =


def arguments(base, factors, levels):
    """The generator's arguments for a version. factors: (name, settings)"""
    out = settings(base)
    for (_, changes), on in zip(factors, levels):
        if on:
            out.update(settings(changes))
    return out


def code(levels):
    return "x" + "".join(map(str, levels))


def schedule(versions, maps, both):
    """(levels, map, seat) for every game"""
    count = len(versions[0])
    jobs = []
    for turn, name in enumerate(maps):
        for levels in versions:
            seats = (0, 1) if both else ((sum(levels[:SEAT_BY.get(count, 4)]) + turn) % 2,)
            jobs += [(levels, name, seat) for seat in seats]
    return jobs


def lead(samples, seat, score, units):
    """How far ahead the version was, from the samples of a game"""
    found = []
    for time in LEAD_AT:
        near = [s for s in samples if abs(s["t"] - time) < 16]
        if near:
            mine, theirs = (START_WORTH + worth(near[-1]["units"][i], units) for i in (seat, 1 - seat))
            found.append(max(-LEAD_MOST, min(LEAD_MOST, math.log(mine / theirs))))
        else:   # the game is over
            found.append(LEAD_MOST * (2 * score - 1))
    return sum(found) / len(found)


def effect(games, column, on):
    """The mean difference between the games where on(levels) holds and the others, with its standard error. Each map's own mean is taken out first."""
    by_map = defaultdict(list)
    for game in games:
        by_map[game.map].append(game[column])
    means = {name: sum(values) / len(values) for name, values in by_map.items()}
    sides = ([], [])
    for game in games:
        sides[bool(on(game.levels))].append(game[column] - means[game.map])
    if min(map(len, sides)) < 2:
        return None
    averages = [sum(side) / len(side) for side in sides]
    errors = [sum((x - average) ** 2 for x in side) / (len(side) - 1) / len(side) for side, average in zip(sides, averages)]
    return averages[1] - averages[0], math.sqrt(sum(errors))


def pairs_can_be_read(games):
    """Whether a pair's effect is not mixed with another factor's, nor with the seat"""
    versions, seats = {game.levels for game in games}, defaultdict(set)
    for game in games:
        seats[game.levels, game.map].add(game.seat)
    count = len(games[0].levels) if games else 0
    seats_even = all(len(both) == 2 for both in seats.values()) or len({game.map for game in games}) % 2 == 0
    return count > 1 and seats_even and (count == 5 or len(versions) == 2 ** count)


def level_of(index):
    return lambda levels: levels[index]


def same_level(first, second):
    return lambda levels: levels[first] == levels[second]


def report(label, games, names, pairs=False):
    """The score of these games, and what each factor did to it"""
    score, leads = Game._fields.index("score"), Game._fields.index("lead")
    total = sum(game.score for game in games)
    lines = ["%s: %.1f of %d = %.0f%%" % (label, total, len(games), 100 * total / max(1, len(games)))]
    for i, name in enumerate(names):
        by_score, by_lead = (effect(games, column, level_of(i)) for column in (score, leads))
        if by_score and by_lead:
            lines.append("   %-8s score %+4.0f%% +-%.0f   lead %+.2f +-%.2f (%+.1f)" % (
                name, 100 * by_score[0], 100 * by_score[1], *by_lead, by_lead[0] / max(by_lead[1], 1e-9)))
    for i, j in itertools.combinations(range(len(names)), 2) if pairs else ():
        found = effect(games, leads, same_level(i, j))
        if found and abs(found[0]) > 1.8 * found[1]:
            lines.append("   %s x %s lead %+.2f +-%.2f" % (names[i], names[j], *found))
    return lines


class Series:
    def __init__(self, args):
        self.args = args
        args.opp = tidy(args.opp)
        self.factors = [tuple(f.split(":", 1)) for f in args.factors]
        self.versions = design(len(self.factors), args.full)
        self.jobs = schedule(self.versions, pools().get(args.maps) or args.maps.split("|"), args.both)
        self.units = table()

    def version(self, levels):
        return "v/%s-%s" % (self.args.tag, code(levels))

    def folder(self, number):
        return "exp-%s/%s-0-%d" % (self.args.tag, code(self.jobs[number][0]), number)

    def make_versions(self):
        for levels in self.versions:
            folder = os.path.join(WORK, self.version(levels))
            build.main(folder, arguments(self.args.base, self.factors, levels))
            if lint(folder):
                sys.exit("lint failed: " + code(levels))

    def play(self, number):
        levels, name, seat = self.jobs[number]
        play_one(self.version(levels), self.args.opp, name, seat, self.folder(number), self.args.port + 4 * number, self.args.draw, 2400, self.args.adj)

    def read(self, folder):
        """A game from its folder's name and its result, so --show doesn't need the opponent and maps that the series was played with"""
        game = result(folder)
        if not game or game["result"] == "void":
            return None
        levels = tuple(map(int, folder.rsplit("/", 1)[1].split("-")[0].removeprefix("x")))
        if len(levels) != len(self.factors):
            sys.exit("%s has %d factors, not %d" % (folder, len(levels), len(self.factors)))
        score = points(game, self.version(levels))
        seat = 0 if game["a"] == self.version(levels) else 1
        with open(os.path.join(WORK, "games", folder, game["gid"], "samples.json"), encoding="utf8") as f:
            return Game(levels, game["map"], score, lead(json.load(f), seat, score, self.units), seat)

    def show(self):
        types, names = pools("classes.json"), [name for name, _ in self.factors]
        series = "exp-" + self.args.tag
        found = os.listdir(os.path.join(WORK, "games", series))
        games = [game for game in (self.read(series + "/" + name) for name in sorted(found)) if game]
        pairs = pairs_can_be_read(games)
        lines = report("all", games, names, pairs)
        for kind in sorted({types.get(game.map, "?") for game in games}):
            lines += report(kind, [game for game in games if types.get(game.map, "?") == kind], names)
        for levels in sorted({game.levels for game in games}):
            mine = [game for game in games if game.levels == levels]
            lines.append("   %s %.1f/%d %+.2f" % (code(levels), sum(g.score for g in mine), len(mine), sum(g.lead for g in mine) / max(1, len(mine))))
        if not pairs and len(names) > 1:
            lines.append("   Pairs aren't shown: with these factors and maps, a pair can be mixed with another effect or with the seat.")
        print("\n".join(lines))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("factors", nargs="+", help="name:setting=value,...")
    ap.add_argument("--opp", default="qPlatinum")
    ap.add_argument("--maps", default="wet", help="a pool from pools.json, or names with | between them")
    ap.add_argument("--tag", required=True)
    ap.add_argument("--base", default="", help="settings that every version has")
    ap.add_argument("--jobs", type=int, default=11)
    ap.add_argument("--draw", default="2400")
    ap.add_argument("--port", type=int, default=23100)
    ap.add_argument("--adj", type=float, default=0, help="end a game when one side is worth this many times the other for two minutes, after 10 minutes. "
                    "With 2, on maps with one planet, that side won 339 of 340 games that weren't drawn. On Orbital maps it won only 171 of 186.")
    ap.add_argument("--both", action="store_true", help="every version plays every map from both seats")
    ap.add_argument("--full", action="store_true", help="every combination of the factors")
    ap.add_argument("--show", action="store_true", help="only print the results so far")
    series = Series(ap.parse_args(argv))
    if not series.args.show:
        if os.path.exists(os.path.join(WORK, "games", "exp-" + series.args.tag)):
            sys.exit("a series with the tag %s has games already: use another tag, or --show" % series.args.tag)
        series.make_versions()
        in_lanes(series.play, range(len(series.jobs)), series.args.jobs)
    series.show()


if __name__ == "__main__":
    main()
