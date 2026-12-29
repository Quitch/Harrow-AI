"""python milestone.py v/x --opp Absurd --types land,hybrid,orbital [--jobs 9] [--show]: one version on the development maps of each type, both
seats, 48 games a type, to 60 minutes. A type is a milestone at 60% (docs/testing.md). Games that already have a result aren't played again.
With --rounds it plays more games on the same maps, for a closer look at one version; the first 48 of them are the milestone's.
With --counted it plays the series that decides a level instead: the accept maps, both seats, 20 games a type."""
import argparse
import itertools

from games import in_lanes, play_one, points, pools, result, tidy

POOLS = {"land": ("land24", 1), "hybrid": ("hybrid12", 2), "orbital": ("space", 3)}   # maps, and how often each is played from each seat
FULL, PASS = 48, 0.6
COUNTED, LEVEL = 20, 0.7   # games of a type in the counted series, and the share of all of them that beats the level


def pool(kind, counted):
    """The maps of a type, and how often each is played from each seat"""
    if counted:
        types = pools("classes.json")
        return [name for name in pools()["accept"] if types[name] == kind], 1
    name, rounds = POOLS[kind]
    return pools()[name], rounds


def schedule(types, counted=False, more=0):
    """(type, map, seat, round) for every game; `more` is a number of rounds in place of the milestone's"""
    out = []
    for kind in types:
        maps, rounds = pool(kind, counted)
        rounds = more or rounds
        out += [(kind, name, seat, turn) for turn in range(rounds) for name in maps for seat in (0, 1)]
    return out


def folder(version, opponent, job, counted=False):
    kind, name, seat, turn = job
    return "%s-%s-%s/%s/%s-%d-%d" % ("ct" if counted else "ms", version.split("/")[-1].replace("@", "-"), opponent.replace("@", "-"), kind,
                                     name.replace(" ", ""), seat, turn)


def scores(version, opponent, jobs, counted=False):
    """Points for each game that has a result. A void game has none, so it is played again."""
    found = ((job, result(folder(version, opponent, job, counted))) for job in jobs)
    return {job: points(game, version) for job, game in found if game and game["result"] != "void"}


def summary(kind, played, counted=False, more=0):
    """Two lines for a type: its score, and its score on each map. Only a milestone or a counted series gets a verdict."""
    got = list(played.values())
    share = sum(got) / len(got)
    verdict = ""
    if not more and len(got) == (COUNTED if counted else FULL):
        reached = "60% or more" if counted else "MILESTONE"
        verdict = reached if share >= PASS else "below 60%"
    lines = ["%-8s %.1f of %d = %.0f%%  W%d L%d D%d  %s" % (kind, sum(got), len(got), 100 * share, got.count(1), got.count(0), got.count(0.5), verdict)]
    by_map = {name: [p for job, p in played.items() if job[1] == name] for name in pool(kind, counted)[0]}
    lines.append("    " + "  ".join("%s %g/%d" % (name, sum(p), len(p)) for name, p in by_map.items()))
    return lines


def level(done):
    """The line that ends a counted series: a level is beaten at 70% of all the games, and 60% of each type"""
    share = sum(done.values()) / len(done)
    types = {kind: [p for job, p in done.items() if job[0] == kind] for kind in POOLS}
    line = "all      %.1f of %d = %.0f%%  " % (sum(done.values()), len(done), 100 * share)
    if any(len(got) < COUNTED for got in types.values()):
        return line
    return line + ("LEVEL BEATEN" if share >= LEVEL and all(sum(got) >= PASS * COUNTED for got in types.values()) else "level not beaten")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("version")
    ap.add_argument("--opp", default="Absurd")
    ap.add_argument("--types", default="land,hybrid,orbital")
    ap.add_argument("--jobs", type=int, default=9)
    ap.add_argument("--draw", default="3600")
    ap.add_argument("--port", type=int, default=40000)
    ap.add_argument("--wall", type=int, default=7200, help="seconds of real time after which a game is void")
    ap.add_argument("--race", default="", help="@legion, @bugs, or @exiles: both sides play it")
    ap.add_argument("--rounds", type=int, default=0, help="how often each map is played from each seat, in place of the milestone's number")
    ap.add_argument("--counted", action="store_true", help="the accept maps: play these once for each version, and never tune on them")
    ap.add_argument("--show", action="store_true", help="only print the results so far")
    args = ap.parse_args(argv)
    if args.counted and args.rounds:
        ap.error("a counted series has a fixed number of games")
    args.version, args.opp = tidy(args.version), tidy(args.opp)
    me, other = args.version + args.race, args.opp + args.race
    jobs = schedule(args.types.split(","), args.counted, args.rounds)
    if not args.show:
        done = scores(me, other, jobs, args.counted)

        def work(numbered):
            number, job = numbered
            play_one(me, other, job[1], job[2], folder(me, other, job, args.counted), args.port + 4 * number, args.draw, args.wall)
        in_lanes(work, [(n, job) for n, job in enumerate(jobs) if job not in done], args.jobs)
    done = scores(me, other, jobs, args.counted)
    print("%s v %s" % (me, other))
    for kind, played in itertools.groupby(done.items(), key=lambda pair: pair[0][0]):
        print("\n".join(summary(kind, dict(played), args.counted, args.rounds)))
    if args.counted and done:
        print(level(done))


if __name__ == "__main__":
    main()
