"""python survey.py v/x [--opp qUber] [--jobs 6] [--pairs legion-mla,mla-legion] [--rounds 2] [--show]: one version against the opponent in all 12 pairings
of two different factions, on 12 development maps from both seats (docs/testing.md, "Cross-faction play"). The yardstick for a pairing is what the opponent gets
against itself with the same two factions. Games that already have a result aren't played again."""
import argparse
import itertools
import math

from games import in_lanes, play_one, points, result, tidy

RACES = ("mla", "legion", "bugs", "exiles")
MAPS = {"land": ("Canyon", "Castle", "Haze", "Rotunda"), "hybrid": ("Fractured Islands", "Shard", "Riptide", "Skaro"),
        "orbital": ("Hemlock", "Basilica", "Pax", "Monday Night System")}   # the first two Orbital maps have shared starts, and the other two separate ones


def player(name, race):
    return name if race == "mla" else "%s@%s" % (name, race)


def schedule(pairs, rounds):
    """(version's game?, race, race, map, seat, round): every pairing plays a map before the next map begins, so that unfinished surveys compare the same maps"""
    mirrors = sorted({tuple(sorted(pair, key=RACES.index)) for pair in pairs})
    for turn, name, seat in itertools.product(range(rounds), [name for maps in zip(*MAPS.values()) for name in maps], (0, 1)):
        yield from ((True, mine, theirs, name, seat, turn) for mine, theirs in pairs)
        yield from ((False, mine, theirs, name, seat, turn) for mine, theirs in mirrors)


def entrants(version, opponent, job):
    ours, mine, theirs = job[:3]
    return player(version if ours else opponent, mine), player(opponent, theirs)


def folder(version, opponent, job):
    ours, mine, theirs, name, seat, turn = job
    return "sv-%s-%s/%s-%s/%s-%d-%d" % (version.split("/")[-1] if ours else opponent, opponent, mine, theirs, name.replace(" ", ""), seat, turn)


def scores(version, opponent, jobs):
    """Points of the first faction for each game that has a result. A void game has none, so it is played again."""
    found = ((job, result(folder(version, opponent, job))) for job in jobs)
    return {job: points(game, entrants(version, opponent, job)[0]) for job, game in found if game and game["result"] != "void"}


def share(got):
    """The mean in percent, and its standard error"""
    mean = sum(got) / len(got)
    return 100 * mean, 100 * math.sqrt(max(0.05, sum((p - mean) ** 2 for p in got) / len(got)) / len(got))


def report(done, pairs):
    """One line for each pairing: the version's score, the yardstick, and the difference, with standard errors"""
    lines = []
    for mine, theirs in pairs:
        ours = [p for job, p in done.items() if job[:3] == (True, mine, theirs)]
        base = [p for job, p in done.items() if job[:3] == (False, mine, theirs)] + [1 - p for job, p in done.items() if job[:3] == (False, theirs, mine)]
        if not ours or not base:
            continue
        (a, da), (b, db) = share(ours), share(base)
        by_type = "  ".join("%s %s" % (kind, "%g/%d" % (sum(got), len(got))) for kind, got in (
            (kind, [p for job, p in done.items() if job[:3] == (True, mine, theirs) and job[3] in maps]) for kind, maps in MAPS.items()))
        lines.append("%-16s %3.0f%% +-%2.0f of %2d   yardstick %3.0f%% +-%2.0f of %2d   %+4.0f +-%2.0f   %s" % (
            "%s v %s" % (mine, theirs), a, da, len(ours), b, db, len(base), a - b, math.hypot(da, db), by_type))
    return lines


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("version")
    ap.add_argument("--opp", default="qUber")
    ap.add_argument("--pairs", default="", help="only these pairings, such as legion-mla for the version's Legion against the opponent's base game")
    ap.add_argument("--rounds", type=int, default=1, help="how often each map is played from each seat")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--draw", type=int, default=3600)
    ap.add_argument("--wall", type=int, default=7200)
    ap.add_argument("--port", type=int, default=42000)
    which = ap.add_mutually_exclusive_group()
    which.add_argument("--yardstick", action="store_true", help="only the opponent's games against itself, which every version is compared with")
    which.add_argument("--mine", action="store_true", help="only the version's own games, without the yardstick's")
    ap.add_argument("--show", action="store_true", help="only print the results so far")
    args = ap.parse_args(argv)
    version, pairs = tidy(args.version), list(itertools.permutations(RACES, 2))
    if args.pairs:
        asked = [tuple(pair.split("-")) for pair in args.pairs.split(",")]
        if set(asked) - set(pairs):
            ap.error("the pairings are %s" % ", ".join("-".join(pair) for pair in pairs))
        pairs = asked
    jobs = list(schedule(pairs, args.rounds))
    if not args.show:
        done = scores(version, args.opp, jobs)

        def work(numbered):
            number, job = numbered
            me, other = entrants(version, args.opp, job)
            play_one(me, other, job[3], job[4], folder(version, args.opp, job), args.port + 4 * number, args.draw, args.wall)
        in_lanes(work, [(n, job) for n, job in enumerate(jobs) if job not in done and not (args.mine if not job[0] else args.yardstick)], args.jobs)
    print("\n".join(report(scores(version, args.opp, jobs), pairs)) or "no games yet")


if __name__ == "__main__":
    main()
