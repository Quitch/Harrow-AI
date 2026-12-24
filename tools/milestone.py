"""python milestone.py v/x --opp Absurd --types land,hybrid,orbital [--jobs 9] [--show]: one version on the development maps of each type, both
seats, 48 games a type, to 60 minutes. A type is a milestone at 60% (docs/testing.md). Games that already have a result aren't played again."""
import argparse
import itertools

from games import in_lanes, play_one, points, pools, result, tidy

POOLS = {"land": ("land24", 1), "hybrid": ("hybrid12", 2), "orbital": ("space", 3)}   # maps, and how often each is played from each seat
FULL, PASS = 48, 0.6


def schedule(types, maps):
    """(type, map, seat, round) for every game"""
    return [(kind, name, seat, turn) for kind in types for turn in range(POOLS[kind][1]) for name in maps[POOLS[kind][0]] for seat in (0, 1)]


def folder(version, opponent, job):
    kind, name, seat, turn = job
    return "ms-%s-%s/%s/%s-%d-%d" % (version.split("/")[-1].replace("@", "-"), opponent.replace("@", "-"), kind, name.replace(" ", ""), seat, turn)


def scores(version, opponent, jobs):
    """Points for each game that has a result. A void game has none, so it is played again."""
    found = ((job, result(folder(version, opponent, job))) for job in jobs)
    return {job: points(game, version, opponent) for job, game in found if game and game["result"] != "void"}


def summary(kind, played, maps):
    """Two lines for a type: its score, and its score on each map"""
    got = list(played.values())
    share = sum(got) / len(got)
    verdict = ""
    if len(got) == FULL:
        verdict = "MILESTONE" if share >= PASS else "below 60%"
    lines = ["%-8s %.1f of %d = %.0f%%  W%d L%d D%d  %s" % (kind, sum(got), len(got), 100 * share, got.count(1), got.count(0), got.count(0.5), verdict)]
    by_map = {name: [p for job, p in played.items() if job[1] == name] for name in maps}
    lines.append("    " + "  ".join("%s %g/%d" % (name, sum(p), len(p)) for name, p in by_map.items()))
    return lines


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("version")
    ap.add_argument("--opp", default="Absurd")
    ap.add_argument("--types", default="land,hybrid,orbital")
    ap.add_argument("--jobs", type=int, default=9)
    ap.add_argument("--draw", default="3600")
    ap.add_argument("--port", type=int, default=40000)
    ap.add_argument("--race", default="", help="@legion, @bugs, or @exiles: both sides play it")
    ap.add_argument("--show", action="store_true", help="only print the results so far")
    args = ap.parse_args(argv)
    args.version, args.opp = tidy(args.version), tidy(args.opp)
    maps, me, other = pools(), args.version + args.race, args.opp + args.race
    jobs = schedule(args.types.split(","), maps)
    if not args.show:
        done = scores(me, other, jobs)

        def work(numbered):
            number, (_, name, seat, _) = numbered
            play_one(me, other, name, seat, folder(me, other, jobs[number]), args.port + 4 * number, args.draw, 3600)
        in_lanes(work, [(n, job) for n, job in enumerate(jobs) if job not in done], args.jobs)
    done = scores(me, other, jobs)
    print("%s v %s" % (me, other))
    for kind, played in itertools.groupby(done.items(), key=lambda pair: pair[0][0]):
        print("\n".join(summary(kind, dict(played), maps[POOLS[kind][0]])))


if __name__ == "__main__":
    main()
