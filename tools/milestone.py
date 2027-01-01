"""python milestone.py v/x --opp Absurd --types land,hybrid,orbital [--jobs 9] [--show]: one version on the development maps of each type, both
seats, 48 games a type, to 60 minutes. A type is a milestone at 60% (docs/testing.md). Games that already have a result aren't played again.
With --rounds it plays more games on the same maps, for a closer look at one version; the first 48 of them are the milestone's.
With --counted it plays the series that decides a target instead, on the accept maps from both seats: 20 games a type for step 1, and 80 for a
higher --step. With --recheck <label> it plays the 60 games that say whether a step still holds; the label is the game's build or the reason."""
import argparse
import itertools
import math
import os
import sys

from collect import game_build
from games import in_lanes, play_one, points, pools, result, tidy
from paths import PA, WORK

POOLS = {"land": ("land24", 1), "hybrid": ("hybrid12", 2), "orbital": ("space", 3)}   # maps, and how often each is played from each seat
FULL, PASS = 48, 0.6
COUNTED = 20   # games of a type in one round of the accept maps
STEPS = [(60 + 8 * n, 50 + 8 * n) for n in range(5)]   # what each step of a target asks for: % of all games, and % of each map type
LUCK = {"Absurd": 0.31, "qUber": 0.41}   # how far games of one version, map, and seat lie from their own mean (docs/testing.md, "The re-check")


def pool(kind, counted):
    """The maps of a type, and how often each is played from each seat"""
    if counted:
        types = pools("classes.json")
        return [name for name in pools()["accept"] if types[name] == kind], 1
    name, rounds = POOLS[kind]
    return pools()[name], rounds


def schedule(types, counted=False, more=0):
    """(type, map, seat, round) for every game; `more` is a number of rounds in place of the usual one"""
    out = []
    for kind in types:
        maps, rounds = pool(kind, counted)
        rounds = more or rounds
        out += [(kind, name, seat, turn) for turn in range(rounds) for name in maps for seat in (0, 1)]
    return out


def folder(version, opponent, job, counted=False):
    """counted: True for a counted series, or a re-check's label"""
    kind, name, seat, turn = job
    prefix = {True: "ct", False: "ms"}.get(counted, "rc%s" % counted)
    return "%s-%s-%s/%s/%s-%d-%d" % (prefix, version.split("/")[-1].replace("@", "-"), opponent.replace("@", "-"), kind,
                                     name.replace(" ", ""), seat, turn)


def scores(version, opponent, jobs, counted=False):
    """Points for each game that has a result. A void game has none, so it is played again."""
    found = ((job, result(folder(version, opponent, job, counted))) for job in jobs)
    return {job: points(game, version) for job, game in found if game and game["result"] != "void"}


def builds(version, opponent, jobs, counted):
    """The builds of the game that the series' games ran on, from their logs"""
    folders = (folder(version, opponent, job, counted) for job in jobs)
    return {game_build(os.path.join(WORK, "games", name), game) or "unknown" for name, game in ((name, result(name)) for name in folders) if game and game["result"] != "void"}


def refuse_another_build(seen):
    """Stops a series whose games so far ran on another build than the installed game. Step 1's 60 games count for the higher steps, perhaps days later."""
    with open(os.path.join(PA, "build.txt"), encoding="utf8") as f:
        installed = f.read().strip()
    if seen - {installed}:
        sys.exit("this series has games on build %s, and build %s is installed: play a series from its first game under a new version's name" % (", ".join(sorted(seen)), installed))


def summary(kind, played, counted=False, more=0):
    """Two lines for a type: its score, and its score on each map. Only a milestone or a counted series gets a verdict."""
    got = list(played.values())
    share = sum(got) / len(got)
    verdict = ""
    if not counted and not more and len(got) == FULL:
        verdict = "MILESTONE" if share >= PASS else "below 60%"
    lines = ["%-8s %.1f of %d = %.0f%%  W%d L%d D%d  %s" % (kind, sum(got), len(got), 100 * share, got.count(1), got.count(0), got.count(0.5), verdict)]
    by_map = {name: [p for job, p in played.items() if job[1] == name] for name in pool(kind, counted)[0]}
    lines.append("    " + "  ".join("%s %g/%d" % (name, sum(p), len(p)) for name, p in by_map.items()))
    return lines


def holds(step, types, luck=0):
    """Whether the points reach a step. luck: how far one game lies from its mean. A re-check passes within one standard error of what the step asks for."""
    def reaches(got, percent):
        return 100 * sum(got) / len(got) >= percent - 100 * luck / math.sqrt(len(got)) - 1e-9
    overall, each = STEPS[step - 1]
    return reaches([p for got in types.values() for p in got], overall) and all(reaches(got, each) for got in types.values())


def verdict(done, step, opponent, recheck=False):
    """The line that ends a counted series or a re-check. A re-check that fails names the highest step that still holds."""
    types = {kind: [p for job, p in done.items() if job[0] == kind] for kind in POOLS}
    line = "all      %.1f of %d = %.0f%%  " % (sum(done.values()), len(done), 100 * sum(done.values()) / len(done))
    if any(len(got) < COUNTED * rounds_of(step, recheck) for got in types.values()):
        return line
    if not recheck:
        return line + "STEP %d %s" % (step, "PASSED" if holds(step, types) else "not passed")
    left = next((n for n in range(step, 0, -1) if holds(n, types, LUCK[opponent.partition("@")[0]])), 0)
    if left == step:
        return line + "STEP %d HOLDS" % step
    return line + "step %d fails, %s" % (step, "step %d holds" % left if left else "no step holds")


def rounds_of(step, recheck=False):
    """How often each accept map is played from each seat: once for the first step and for a re-check, four times for a higher step"""
    return 1 if step == 1 or recheck else 4


def arguments(argv):
    """The command line. `counted` is what folder() takes: True for a counted series, a re-check's label, or False."""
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
    ap.add_argument("--step", type=int, default=1, choices=range(1, len(STEPS) + 1), help="the step of the target that --counted or --recheck is about")
    ap.add_argument("--recheck", default="", help="a label for the 60 games of a re-check, such as the game's build")
    ap.add_argument("--show", action="store_true", help="only print the results so far")
    args = ap.parse_args(argv)
    if args.rounds and (args.counted or args.recheck) or args.counted and args.recheck:
        ap.error("a counted series and a re-check have a fixed number of games, and are played one at a time")
    if args.recheck and args.opp.partition("@")[0] not in LUCK:
        ap.error("no LUCK is known for %s" % args.opp)
    args.version, args.opp, args.counted = tidy(args.version), tidy(args.opp), args.recheck or args.counted
    return args


def main(argv=None):
    args = arguments(argv)
    counted, me, other = args.counted, args.version + args.race, args.opp + args.race
    jobs = schedule(args.types.split(","), counted, rounds_of(args.step, args.recheck) if counted else args.rounds)
    series = schedule(POOLS, counted, rounds_of(args.step, args.recheck)) if counted else []   # all of it, whatever --types says
    if not args.show:
        if counted:
            refuse_another_build(builds(me, other, series, counted))
        done = scores(me, other, jobs, counted)

        def work(numbered):
            number, job = numbered
            play_one(me, other, job[1], job[2], folder(me, other, job, counted), args.port + 4 * number, args.draw, args.wall)
        in_lanes(work, [(n, job) for n, job in enumerate(jobs) if job not in done], args.jobs)
    done = scores(me, other, jobs, counted)
    print("%s v %s" % (me, other))
    for kind, played in itertools.groupby(done.items(), key=lambda pair: pair[0][0]):
        print("\n".join(summary(kind, dict(played), counted, args.rounds)))
    if counted and done:
        seen = builds(me, other, series, counted)   # the game can have been updated while the series ran
        print("no verdict: games on builds %s" % ", ".join(sorted(seen)) if len(seen) > 1 else verdict(done, args.step, other, bool(args.recheck)))


if __name__ == "__main__":
    main()
