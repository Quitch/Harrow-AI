"""python fact.py --opp qPlatinum --maps wet --tag p7 --base "a=1,b=2" M:x=1,y=2 F:z=3 ... : two-level factorial series.
Every factor is on in half the versions, so every game counts for every factor. One or two factors get every combination. With three to five it plays the half
design 2^(k-1), where the last factor's level is the product of the others: with five, no effect is mixed with another effect of one or two factors. With
six to eight it plays 16 versions, and with nine to 16 it plays 32. In both, no factor's effect is mixed with a pair's, but pairs are mixed with each other.
Seats alternate by version and map. Three measures: the score, the lead: ln(my standing metal / theirs) averaged over 11 and 13 minutes (--lead-at), held within +-1.5,
and at that limit once a game is over, and the chance of a win that the state at ten minutes gives (early.py). For the chance alone, --draw 640 is enough."""
import argparse
import itertools
import json
import math
import os
import sys
from collections import defaultdict
from typing import NamedTuple

import build
import early
from games import in_lanes, play_one, points, pools, result, running, tidy
from lint import main as lint
from paths import WORK
from stats import income, table, worth

LATER = ((0, 1, 2), (1, 2, 3), (0, 2, 3), (0, 1, 3))   # factors five to eight are products of three of the first four
SEAT_BY = {1: 0, 2: 2, 3: 3, 4: 2, 5: 3}   # for each number of factors: a version's seat follows its first so many levels, and never one factor alone
LEAD_AT, LEAD_MOST, START_WORTH, START_INCOME = (660, 780), 1.5, 500, 10   # --lead-at gives other times: a change that shows later needs them


class Game(NamedTuple):
    levels: tuple
    map: str
    score: float
    lead: float | None
    seat: int = 0
    chance: float | None = None


def design(factors, full=False):
    """One tuple of 0s and 1s for each version: which factors it has on"""
    if factors > 16 and not full:
        sys.exit("more than 16 factors need --full")
    if full or factors < 3:
        return list(itertools.product((0, 1), repeat=factors))
    if factors > 8:   # with five basic factors, the rest are the products of three of them, and the product of all five
        odd = [*itertools.combinations(range(5), 3), range(5)][:factors - 5]
        return [v + tuple(sum(v[i] for i in some) % 2 for some in odd) for v in itertools.product((0, 1), repeat=5)]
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


def refuse_times(times, draw):
    """lead() leaves out undecided games that ended before the last time. With another time before the draw, the average would be over the decided games alone."""
    if min(times) <= draw < max(times):
        sys.exit("--lead-at has a time after --draw %g, and one before it" % draw)


def lead(samples, seat, score, units, times=LEAD_AT, both_dead=False, by_income=False):
    """How far ahead the version was, from the samples of a game. None when the series stopped an undecided game before the last time."""
    start, measure = (START_INCOME, income) if by_income else (START_WORTH, worth)
    found = []
    if 0 < score < 1 and not both_dead and all(s["t"] < max(times) - 15 for s in samples):
        return None
    for time in times:
        near = [s for s in samples if abs(s["t"] - time) < 16]
        if near:
            mine, theirs = (start + measure(near[-1]["units"][i], units) for i in (seat, 1 - seat))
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


def early_chance(samples, seat, score, known, weights):
    """The chance of a win at ten minutes. Once a game is over it is the score."""
    found = early.state(samples, seat, known)
    return early.chance(weights, found) if found else score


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


def factor_line(name, found, columns):
    """One factor's effects. found: the effect and its error for each column that could be read"""
    score, leads, chances = columns
    line = "   %-8s score %+4.0f%% +-%.0f" % (name, *(100 * x for x in found[score]))
    if leads in found:
        line += "   lead %+.2f +-%.2f (%+.1f)" % (*found[leads], found[leads][0] / max(found[leads][1], 1e-9))
    if chances in found:
        line += "   chance %+.1f%% +-%.1f" % tuple(100 * x for x in found[chances])
    return line


def report(label, games, names, pairs=False):
    """The score of these games, and what each factor did to it"""
    columns = [Game._fields.index(name) for name in ("score", "lead", "chance")]
    leads, chances = columns[1:]
    known = {column for column in columns if all(game[column] is not None for game in games)}
    total, count = sum(game.score for game in games), max(1, len(games))
    lines = ["%s: %.1f of %d = %.0f%%" % (label, total, len(games), 100 * total / count)]
    if chances in known:
        lines[0] += ", chance at ten minutes %.0f%%" % (100 * sum(game.chance for game in games) / count)
    for i, name in enumerate(names):
        found = {column: effect(games, column, level_of(i)) for column in known}
        if found and all(found.values()):
            lines.append(factor_line(name, found, columns))
    for i, j in itertools.combinations(range(len(names)), 2) if pairs and leads in known else ():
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
        self.units, self.types = table(), pools("classes.json")
        self.weights = {}
        if os.path.exists(early.FILE):
            with open(early.FILE, encoding="utf8") as f:
                self.weights = json.load(f)

    def version(self, levels):
        return "v/%s-%s" % (self.args.tag, code(levels))

    def folder(self, number):
        return "exp-%s/%s-0-%d" % (self.args.tag, code(self.jobs[number][0]), number)

    def entrant(self, levels):
        return self.version(levels) + self.args.race

    def enemy(self):
        return self.args.opp if "@" in self.args.opp else self.args.opp + self.args.race

    def settings(self):
        """What the games depend on, so a series only goes on with what it began with"""
        a = self.args
        return {"factors": a.factors, "base": a.base, "opp": a.opp, "race": a.race, "maps": a.maps, "draw": a.draw, "adj": a.adj, "both": a.both, "full": a.full,
                **({"econ": a.econ} if a.econ != 1 else {})}

    def begin(self):
        """Refuses a tag that has games, unless --resume goes on with the same settings"""
        folder = os.path.join(WORK, "games", "exp-" + self.args.tag)
        path = os.path.join(folder, "series.json")
        if os.path.exists(folder):
            if not self.args.resume:
                sys.exit("a series with the tag %s has games already: use another tag, --resume, or --show" % self.args.tag)
            before = None
            if os.path.exists(path):
                with open(path, encoding="utf8") as f:
                    before = json.load(f)
            if before != self.settings():
                sys.exit("the series %s began with other settings, or has no record of them" % self.args.tag)
            alive = [self.folder(number) for number in self.open_jobs() if running(self.folder(number))]
            if alive:   # the games of a series go on when only fact.py is stopped, and a second game would write to the same log
                sys.exit("%d games of the series %s are still running: %s" % (len(alive), self.args.tag, " ".join(alive)))
            return
        self.make_versions()
        os.makedirs(folder)
        with open(path, "w", encoding="utf8", newline="\n") as f:
            json.dump(self.settings(), f, indent=2)

    def open_jobs(self):
        """The games without a result. A void one is played again."""
        found = {number: result(self.folder(number)) for number in range(len(self.jobs))}
        return [number for number, game in found.items() if not game or game["result"] == "void"]

    def make_versions(self):
        for levels in self.versions:
            folder = os.path.join(WORK, self.version(levels))
            build.main(folder, arguments(self.args.base, self.factors, levels))
            if lint(folder):
                sys.exit("lint failed: " + code(levels))

    def play(self, number):
        levels, name, seat = self.jobs[number]
        play_one(self.entrant(levels), self.enemy(), name, seat, self.folder(number), self.args.port + 4 * number, self.args.draw, self.args.wall, self.args.adj, self.args.econ)

    def read(self, folder):
        """A game from its folder's name and its result, so --show doesn't need the opponent and maps that the series was played with"""
        game = result(folder)
        if not game or game["result"] == "void":
            return None
        levels = tuple(map(int, folder.rsplit("/", 1)[1].split("-")[0].removeprefix("x")))
        if len(levels) != len(self.factors):
            sys.exit("%s has %d factors, not %d" % (folder, len(levels), len(self.factors)))
        score = points(game, self.entrant(levels))
        seat = 0 if game["a"] == self.entrant(levels) else 1
        with open(os.path.join(WORK, "games", folder, game["gid"], "samples.json"), encoding="utf8") as f:
            samples = json.load(f)
        weights = self.weights.get(early.group(game["map"], self.types))
        return Game(levels, game["map"], score, lead(samples, seat, score, self.units, self.args.lead_at, game.get("both_dead", False), self.args.income), seat,
                    early_chance(samples, seat, score, self.units, weights) if weights else None)

    def show(self):
        types, names = self.types, [name for name, _ in self.factors]
        series = "exp-" + self.args.tag
        found = os.listdir(os.path.join(WORK, "games", series))
        games = [game for game in (self.read(series + "/" + name) for name in sorted(found)) if game]
        pairs = pairs_can_be_read(games)
        lines = report("all", games, names, pairs)
        for kind in sorted({types.get(game.map, "?") for game in games}):
            lines += report(kind, [game for game in games if types.get(game.map, "?") == kind], names)
        for levels in sorted({game.levels for game in games}):
            mine = [game for game in games if game.levels == levels]
            lines.append("   %s %.1f/%d" % (code(levels), sum(g.score for g in mine), len(mine)))
            if all(g.lead is not None for g in mine):
                lines[-1] += " %+.2f" % (sum(g.lead for g in mine) / len(mine))
        if not pairs and len(names) > 1:
            lines.append("   Pairs aren't shown: with these factors and maps, a pair can be mixed with another effect or with the seat.")
        print("\n".join(lines))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("factors", nargs="+", help="name:setting=value,...")
    ap.add_argument("--opp", default="qPlatinum")
    ap.add_argument("--race", default="", help="@legion, @bugs, or @exiles: both sides play it, unless --opp has its own (qUber@exiles). --base needs races=")
    ap.add_argument("--maps", default="wet", help="a pool from pools.json, or names with | between them")
    ap.add_argument("--tag", required=True)
    ap.add_argument("--base", default="", help="settings that every version has")
    ap.add_argument("--jobs", type=int, default=11)
    ap.add_argument("--draw", default="2400")
    ap.add_argument("--port", type=int, default=23100)
    ap.add_argument("--wall", type=int, default=2400, help="seconds of real time after which a game is void. Late games with thousands of units run slowly")
    ap.add_argument("--adj", type=float, default=0, help="end a game when one side is worth this many times the other for two minutes, after 10 minutes. "
                    "With 2, on maps with one planet, that side won 339 of 340 games that weren't drawn. On Orbital maps it won only 171 of 186.")
    ap.add_argument("--econ", type=float, default=1.0, help="the economy rate of both sides")
    ap.add_argument("--lead-at", type=lambda text: tuple(map(int, text.split(","))), default=LEAD_AT, help="the seconds that the lead is the average of")
    ap.add_argument("--income", action="store_true", help="the lead is that of the income, not of the standing metal")
    ap.add_argument("--both", action="store_true", help="every version plays every map from both seats")
    ap.add_argument("--full", action="store_true", help="every combination of the factors")
    ap.add_argument("--resume", action="store_true", help="play what a stopped series has left, with the same settings and versions")
    ap.add_argument("--show", action="store_true", help="only print the results so far")
    args = ap.parse_args(argv)
    refuse_times(args.lead_at, float(args.draw))
    series = Series(args)
    if not series.args.show:
        series.begin()
        in_lanes(series.play, series.open_jobs(), series.args.jobs)
    series.show()


if __name__ == "__main__":
    main()
