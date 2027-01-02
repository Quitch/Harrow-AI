"""The scripts that play and count games, with play.py replaced by a function that writes a result"""
import contextlib
import csv
import glob
import io
import itertools
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

import collect
import early
import fact
import games
import milestone
import package
import stats
import survey
from .fake_game import UNITS

# a lobby with one random AI for each Commander. It prints whether the pick is offered Harrow, and whether the list of names is put back
LOBBY = """
var has = function (list) { return function (x) { return list.indexOf(x) >= 0; }; };
var _ = { intersection: function (a, b) { return a.filter(has(b)); }, forEach: function (a, f) { a.forEach(f); }, some: function (a, f) { return a.some(f); },
  without: function (a, x) { return a.filter(function (y) { return y !== x; }); }, filter: function (a, f) { return a.filter(f); }, map: function (a, f) { return a.map(f); },
  flatten: function (a) { return [].concat.apply([], a); }, has: function (o, k) { return Object.prototype.hasOwnProperty.call(o, k); } };
var specs = { base: { unit_types: ["UNITTYPE_Custom58"] }, own: { base_spec: "base", unit_types: ["UNITTYPE_Custom58"] }, foreign: { base_spec: "base", unit_types: ["UNITTYPE_Custom1"] },
  child: { base_spec: "foreign" } };
var ko = { computed: function (f) { f(); } }, $ = { getJSON: function (url) { return { then: function (f) { f(specs[url.replace("spec:/", "")]); } }; } };
var ai = {}, names = function () { return Object.keys(ai); }, aiPersonalities = function () { return ai; };
aiPersonalities.valueHasMutated = function () {};
var model = { aiPersonalities: aiPersonalities, aiPersonalityNames: names, assignRandomAI: function () { console.log(has(model.aiPersonalityNames())("Harrow")); } };
var slot = function (c) { return { ai: function () { return true; }, aiPersonality: function () { return "Random"; }, commander: function () { return c; } }; };
model.armies = function () { return %s.map(function (c) { return { slots: function () { return [slot(c)]; } }; }); };
%s
model.assignRandomAI();
console.log(model.aiPersonalityNames === names);
"""
TANK, MINE = UNITS + "land/tank/tank.json", UNITS + "land/mine/mine.json"


def write_result(folder, winner, me="v/x", other="Easy", seat=0, map_name="Canyon", tanks=(4, 1), log=""):
    place = os.path.join(games.WORK, "games", folder)
    os.makedirs(os.path.join(place, "g"), exist_ok=True)
    first, second = (me, other) if seat == 0 else (other, me)
    game = {"gid": "g", "a": first, "b": second, "map": map_name, "t": 900, "winner": winner, "result": "void" if winner == "void" else "A"}
    with open(os.path.join(place, "results.json"), "w", encoding="utf8") as f:
        json.dump([game], f)
    units = [{TANK: n} for n in (tanks if seat == 0 else tanks[::-1])]
    with open(os.path.join(place, "g", "samples.json"), "w", encoding="utf8") as f:
        json.dump([{"t": 660, "units": units}], f)
    if log:
        with open(os.path.join(place, "g", "stdout.txt"), "w", encoding="utf8") as f:
            f.write(log)


def quiet(function, *args):
    said = io.StringIO()
    with contextlib.redirect_stdout(said):
        function(*args)
    return said.getvalue()


class Lanes(unittest.TestCase):
    def test_every_job_runs_once(self):
        done = []
        games.in_lanes(done.append, range(50), 4)
        self.assertEqual(sorted(done), list(range(50)))

    def test_an_error_is_raised_when_the_others_are_done(self):
        done = []

        def work(job):
            if job == 3:
                raise KeyError(job)
            done.append(job)
        with self.assertRaises(KeyError):
            games.in_lanes(work, range(20), 4)
        self.assertEqual(len(done), 19)

    def test_the_command_swaps_seats(self):
        with mock.patch.object(games.subprocess, "run") as run:
            games.play_one("v/x", "Easy", "Canyon", 1, "out", 5000, 60, 90)
        line = run.call_args.args[0]
        self.assertEqual((line[line.index("--a") + 1], line[line.index("--b") + 1], line[line.index("--port") + 1]), ("Easy", "v/x", "5000"))

    def test_a_run_that_failed_is_an_error(self):
        with mock.patch.object(games, "TOOLS", os.path.dirname(__file__)), self.assertRaises(games.subprocess.CalledProcessError):   # no play.py there
            games.play_one("v/x", "Easy", "Canyon", 0, "out", 5000, 60, 90)

    def test_names(self):
        for typed, name in (("./v/a/", "v/a"), (".\\v\\a\\@legion", "v/a@legion"), ("qHard@bugs", "qHard@bugs")):
            with self.subTest(typed):
                self.assertEqual(games.tidy(typed), name)

    def test_a_game_of_someone_else_has_no_points(self):
        with self.assertRaises(SystemExit):
            games.points({"a": "v/x", "b": "Easy", "winner": "v/x"}, "v/X")

    def test_no_result_yet(self):
        self.assertIsNone(games.result("never"))

    def test_a_log_that_a_server_writes_to(self):
        write_result("held [1]", "Easy")
        log = os.path.join(games.WORK, "games", "held [1]", "g", "stdout.txt")
        with open(log, "w", encoding="utf8") as f:
            f.write("said")
        self.assertFalse(games.running("held [1]"))
        with open(log, encoding="utf8") as f:
            self.assertEqual(f.read(), "said")
        with mock.patch.object(games.os, "rename", side_effect=PermissionError):
            self.assertTrue(games.running("held [1]"))
        self.assertFalse(games.running("never"))


class Surveys(unittest.TestCase):
    def play(self, winner_of, *argv):
        def fake(me, other, name, seat, folder, *_):
            write_result(folder, winner_of(me, other), me, other, seat, name)
        with mock.patch.object(survey, "play_one", side_effect=fake) as played:
            text = quiet(survey.main, ["v/s", "--opp", "Easy", *argv])
        return played.call_count, text

    def test_all_pairings(self):
        count, text = self.play(lambda me, other: me if me.startswith("v/") or "exiles" in me else other)
        self.assertEqual(count, 24 * (12 + 6), "a yardstick game counts for both of its factions")
        self.assertEqual(len(text.splitlines()), 12)
        self.assertRegex(text, r"legion v bugs +100% .* of 24 +yardstick +0% .* of 24 +\+100 .*land 8/8  hybrid 8/8  orbital 8/8")
        self.assertRegex(text, r"bugs v legion +100% .*yardstick 100% .* \+0 ")
        self.assertEqual(self.play(lambda *_: "void")[0], 0, "games with a result aren't played again")

    def test_a_single_pairing(self):
        text = self.play(lambda me, other: "void", "--pairs", "legion-mla", "--opp", "Hard")[1]
        self.assertEqual(text, "no games yet\n")
        count, text = self.play(lambda me, other: "draw", "--pairs", "legion-mla", "--opp", "Hard")
        self.assertEqual(count, 48)
        self.assertRegex(text, r"^legion v mla +50% .*yardstick +50%")
        with self.assertRaises(SystemExit):
            quiet(survey.main, ["v/s", "--pairs", "legion-legion"])

    def test_the_yardstick_alone(self):
        self.assertEqual(self.play(lambda me, other: me, "--yardstick", "--opp", "Normal"), (24 * 6, "no games yet\n"))
        self.assertEqual(self.play(lambda me, other: me, "--opp", "Normal")[0], 24 * 12)

    def test_the_version_alone(self):
        self.assertEqual(self.play(lambda me, other: me, "--mine", "--opp", "Casual")[0], 24 * 12)
        self.assertEqual(self.play(lambda me, other: me, "--yardstick", "--opp", "Casual")[0], 24 * 6)

    def test_the_maps_are_for_development(self):
        known = {name for kind in milestone.POOLS for name in milestone.pool(kind, False)[0]} | set(games.pools()["space2"])
        maps = {name for names in survey.MAPS.values() for name in names}
        self.assertEqual(len(maps), 12)
        self.assertFalse(maps - known)
        self.assertFalse(maps & set(games.pools()["accept"]))


class Milestones(unittest.TestCase):
    def play(self, winner_of, version="v/m"):
        def fake(me, other, name, seat, folder, *_):
            write_result(folder, winner_of(me, other, name, seat), me, other, seat, name)
        with mock.patch.object(milestone, "play_one", side_effect=fake) as played:
            text = quiet(milestone.main, [version, "--opp", "Easy", "--types", "hybrid", "--jobs", "3"])
        return played.call_count, text

    def test_a_type_is_48_games(self):
        for kind in milestone.POOLS:
            self.assertEqual(len(set(milestone.schedule([kind]))), milestone.FULL)
            self.assertEqual(len(set(milestone.schedule([kind], counted=True))), milestone.COUNTED)

    def test_the_counted_series_shares_no_map_with_the_milestones(self):
        ours, theirs = ({job[1] for job in milestone.schedule(milestone.POOLS, counted)} for counted in (False, True))
        self.assertFalse(ours & theirs)
        self.assertEqual(theirs, set(games.pools()["accept"]))

    def test_reaching_it(self):
        count, text = self.play(lambda me, other, name, seat: me)
        self.assertEqual(count, 48)
        self.assertIn("48.0 of 48 = 100%", text)
        self.assertIn("MILESTONE", text)
        self.assertEqual(self.play(lambda *_: "void", "./v/m/")[0], 0, "games with a result aren't played again")

    def test_missing_it(self):
        text = self.play(lambda me, other, name, seat: me if seat else "draw", "v/half")[1]
        self.assertIn("75%", text)
        text = self.play(lambda me, other, name, seat: me if seat else other, "v/even")[1]
        self.assertIn("below 60%", text)

    def test_an_opponent_that_is_a_version(self):
        with mock.patch.object(milestone, "play_one", side_effect=lambda me, other, name, seat, folder, *_: write_result(folder, other, me, other, seat, name)):
            text = quiet(milestone.main, ["v/new", "--opp", "./v/old/", "--types", "land"])
        self.assertIn("W0 L48 D0", text)

    def test_a_void_game_is_played_again(self):
        self.play(lambda *_: "void", "v/void")
        self.assertEqual(self.play(lambda me, *_: me, "v/void")[0], 48)

    def test_more_rounds_keep_the_games_of_the_milestone(self):
        self.play(lambda me, *_: me, "v/more")
        with mock.patch.object(milestone, "play_one", side_effect=lambda me, other, name, seat, folder, *_: write_result(folder, me, me, other, seat, name)) as played:
            text = quiet(milestone.main, ["v/more", "--opp", "Easy", "--types", "hybrid", "--rounds", "4"])
        self.assertEqual(played.call_count, 48)
        self.assertIn("96.0 of 96 = 100%", text)
        self.assertNotIn("MILESTONE", text)
        with self.assertRaises(SystemExit):
            quiet(milestone.main, ["v/more", "--counted", "--rounds", "4"])

    def install(self, build):
        self.build = build
        with open(os.path.join(milestone.PA, "build.txt"), "w", encoding="utf8") as f:
            f.write(build + "\n")

    def setUp(self):
        os.makedirs(milestone.PA, exist_ok=True)
        self.install("8")
        self.addCleanup(os.remove, os.path.join(milestone.PA, "build.txt"))

    def counted(self, version, winner_of, *more):
        def fake(me, other, name, seat, folder, *_):
            log = "Loaded build %s" % self.build
            write_result(folder, winner_of(me, other, folder, seat), me, other, seat, name, log=log)
        with mock.patch.object(milestone, "play_one", side_effect=fake) as played:
            return played, quiet(milestone.main, [version, "--opp", "Absurd", *(more or ["--counted"])])

    def test_a_step_needs_all_types(self):
        played, text = self.counted("v/all", lambda me, *_: me)
        self.assertEqual(played.call_count, 60)
        self.assertIn("STEP 1 PASSED", text)
        text = self.counted("v/dry", lambda me, other, folder, seat: other if "/hybrid/" in folder and seat else me)[1]
        self.assertIn("50.0 of 60 = 83%  STEP 1 PASSED", text, "a map type may be even")
        text = self.counted("v/dryer", lambda me, other, folder, seat: other if "/hybrid/" in folder and (seat or "Canals" in folder) else me)[1]
        self.assertIn("step 1 not passed".upper(), text.upper())

    def test_a_higher_step_asks_for_more_games_and_more_points(self):
        self.counted("v/up", lambda me, *_: me)
        played, text = self.counted("v/up", lambda me, other, folder, seat: other if "/hybrid/" in folder and seat else me, "--counted", "--step", "2")
        self.assertEqual(played.call_count, 180, "the games of the first step count")
        self.assertIn("STEP 2 PASSED", text)
        self.assertIn("STEP 4 not passed", self.counted("v/up", None, "--counted", "--step", "4", "--show")[1])

    def test_a_series_stays_on_one_build(self):
        win = lambda me, *_: me
        self.counted("v/old", win, "--counted", "--types", "land")
        self.install("9")
        with self.assertRaisesRegex(SystemExit, "games on build 8, and build 9 is installed"):
            self.counted("v/old", win, "--counted", "--types", "hybrid,orbital")
        self.assertIn("20.0 of 20", self.counted("v/old", None, "--counted", "--show")[1], "the games so far can still be read")

    def test_a_series_without_logs_does_not_go_on(self):
        self.counted("v/tidied", lambda me, *_: me)
        for log in glob.glob(os.path.join(games.WORK, "games", "ct-tidied-Absurd", "*", "*", "g", "stdout.txt")):
            os.remove(log)
        self.assertIn("STEP 1 PASSED", self.counted("v/tidied", None, "--counted", "--show")[1])
        with self.assertRaisesRegex(SystemExit, "games on build unknown"):
            self.counted("v/tidied", None, "--counted", "--step", "2")

    def test_an_update_during_a_series_leaves_it_without_a_verdict(self):
        def update(me, *_):
            self.install("9")
            return me
        text = self.counted("v/updated", update)[1]
        self.assertIn("no verdict: games on builds 8, 9", text)
        self.assertNotIn("PASSED", text)

    def test_a_series_that_is_not_complete_has_no_verdict(self):
        text = self.counted("v/part", lambda me, other, folder, seat: "void" if "/land/" in folder and seat else me)[1]
        self.assertIn("50.0 of 50 = 100%", text)
        self.assertNotIn("PASSED", text.upper())

    def test_a_recheck_passes_within_one_standard_error(self):
        def won(number):
            """A winner for the first so many of 60 games, spread evenly over the types"""
            left = {kind: number // 3 for kind in milestone.POOLS}

            def winner(me, other, folder, _):
                kind = folder.split("/")[-2]
                left[kind] -= 1
                return me if left[kind] >= 0 else other
            return winner
        played, text = self.counted("v/kept", won(39), "--recheck", "124763", "--step", "2")
        self.assertEqual(played.call_count, 60)
        self.assertIn("STEP 2 HOLDS", text, "65% is within 4 points of 68%")
        self.assertIn("step 2 fails, step 1 holds", self.counted("v/less", won(36), "--recheck", "124763", "--step", "2")[1])
        self.assertIn("no step holds", self.counted("v/lost", won(30), "--recheck", "124763")[1])
        self.assertEqual(self.counted("v/kept", won(60), "--recheck", "124770", "--step", "2")[0].call_count, 60, "each label has games of its own")
        for wrong in (["--recheck", "x", "--counted"], ["--recheck", "x", "--rounds", "2"], ["--recheck", "x", "--opp", "Easy"]):
            with self.assertRaises(SystemExit):
                quiet(milestone.main, ["v/kept", *wrong])

    def test_show_plays_nothing(self):
        with mock.patch.object(milestone, "play_one") as played:
            text = quiet(milestone.main, ["v/none", "--show"])
        played.assert_not_called()
        self.assertEqual(text, "v/none v Absurd\n")


class Factorials(unittest.TestCase):
    def test_designs_are_balanced(self):
        for factors in range(2, 17):
            versions = fact.design(factors)
            with self.subTest(factors):
                self.assertEqual(len(versions), len(set(versions)))
                self.assertEqual({len(v) for v in versions}, {factors})
                self.assertTrue(all(2 * sum(v[i] for v in versions) == len(versions) for i in range(factors)))
        self.assertEqual([len(fact.design(n)) for n in range(1, 17)], [2, 4, 4, 8] + 4 * [16] + 8 * [32])
        self.assertEqual(len(fact.design(3, full=True)), 8)
        with self.assertRaises(SystemExit):
            fact.design(17)

    def test_no_factor_is_mixed_with_a_pair(self):
        for factors in (8, 16):
            signs = [[2 * level - 1 for level in v] for v in fact.design(factors)]
            for a, b, c in itertools.combinations(range(factors), 3):
                self.assertEqual(sum(v[a] * v[b] * v[c] for v in signs), 0, (factors, a, b, c))

    def test_arguments(self):
        self.assertEqual(fact.arguments("a=1,b=2", [("X", "b=3"), ("Y", "c=4")], (1, 0)), {"a": "1", "b": "3"})
        with self.assertRaises(ValueError):
            fact.settings("races")

    def test_seats(self):
        versions = fact.design(5)
        self.assertEqual(len(fact.schedule(versions, ["A", "B"], both=True)), 64)
        one = fact.schedule(versions, ["A", "B"], both=False)
        self.assertEqual(sum(seat for _, _, seat in one), 16)

    def test_no_factor_follows_the_seat(self):
        for factors in range(2, 17):
            jobs = fact.schedule(fact.design(factors), ["A"], both=False)
            for i in range(factors):
                with self.subTest(factors=factors, factor=i):
                    self.assertEqual(len({(levels[i], seat) for levels, _, seat in jobs}), 2 if factors == 3 else 4)

    def test_a_void_game_does_not_count(self):
        quiet(stats.main)
        with mock.patch.object(fact, "play_one", side_effect=lambda me, other, name, seat, folder, *_: write_result(folder, "void", me, other, seat, name)), \
                mock.patch.object(fact.build, "main"), mock.patch.object(fact, "lint", return_value=0):
            text = quiet(fact.main, ["Only:late=1", "--opp", "Easy", "--maps", "Canyon", "--tag", "deep/voids"])
        self.assertIn("all: 0.0 of 0", text)

    def test_an_opponent_can_have_its_own_faction(self):
        quiet(stats.main)
        for tag, opp, race, mine, enemy in (("ca", "Easy", "@legion", "@legion", "Easy@legion"), ("cb", "Easy@exiles", "@legion", "@legion", "Easy@exiles"),
                                            ("cc", "Easy@exiles", "", "", "Easy@exiles")):
            sides = set()

            def fake(me, other, name, seat, folder, *_):
                sides.add((me[len("v/ca-x0"):], other))
                write_result(folder, other, me, other, seat, name)
            with self.subTest(tag), mock.patch.object(fact, "play_one", side_effect=fake), mock.patch.object(fact.build, "main"), mock.patch.object(fact, "lint", return_value=0):
                quiet(fact.main, ["Only:late=1", "--opp", opp, "--race", race, "--maps", "Canyon", "--tag", tag])
                self.assertEqual(sides, {(mine, enemy)})

    def test_a_stopped_series_goes_on(self):
        quiet(stats.main)
        outcomes, asked = ["void", "v/r-x0"], []

        def fake(me, other, name, seat, folder, *_):
            asked.append(folder)
            write_result(folder, outcomes.pop(0) if outcomes else other, me, other, seat, name)
        series = ["Only:late=1", "--opp", "Easy", "--maps", "Canyon", "--tag", "r"]
        with mock.patch.object(fact, "play_one", side_effect=fake), mock.patch.object(fact.build, "main") as built, mock.patch.object(fact, "lint", return_value=0):
            quiet(fact.main, series + ["--jobs", "1"])
            void = asked[0]
            quiet(fact.main, series + ["--resume"])
            self.assertEqual((asked[2:], built.call_count), ([void], 2), "only the void game is played again, with the same versions")
            quiet(fact.main, series + ["--resume"])
            self.assertEqual(len(asked), 3)
            write_result(void, "void")
            with mock.patch.object(fact, "running", return_value=True), self.assertRaisesRegex(SystemExit, "1 games of the series r are still running"):
                fact.main(series + ["--resume"])
            for other in (["Only:late=2"] + series[1:], series + ["--draw", "640"]):
                with self.subTest(other), self.assertRaisesRegex(SystemExit, "other settings"):
                    fact.main(other + ["--resume"])

    def test_lead(self):
        units = {TANK: ["tank", TANK, 150] + [0] * 10 + [["Tank"]]}
        samples = [{"t": 660, "units": [{TANK: 10}, {}]}]
        self.assertEqual(fact.lead([], 0, 1, units), 1.5)
        self.assertEqual(fact.lead([], 0, 0, units), -1.5)
        self.assertIsNone(fact.lead([{"t": 640, "units": [{}, {}]}], 0, 0.5, units), "a series of short games")
        self.assertIsNone(fact.lead(samples, 0, 0.5, units), "undecided, and stopped before the second time")
        self.assertIsNone(fact.lead(samples, 0, 0.5, units, (900, 660)), "in any order")
        self.assertAlmostEqual(fact.lead(samples, 0, 0.5, units, both_dead=True), fact.math.log(4) / 2)
        samples.append({"t": 780, "units": [{}, {}]})
        self.assertAlmostEqual(fact.lead(samples, 0, 0.5, units), fact.math.log(4) / 2)
        self.assertAlmostEqual(fact.lead(samples, 1, 0.5, units), -fact.math.log(4) / 2)
        self.assertEqual(fact.lead(samples, 0, 1, units, (1500,)), 1.5, "later times, when the game is over")
        units["mine"] = ["mine", "mine", 120] + [0] * 6 + [5] + [0] * 3 + [["Structure"]]
        samples = [{"t": 660, "units": [{"mine": 6, TANK: 1}, {TANK: 50}]}]
        self.assertAlmostEqual(fact.lead(samples, 0, 0.5, units, (660,), by_income=True), fact.math.log(4))

    def test_times_on_both_sides_of_the_draw(self):
        for times in ((900, 1200), (960, 961)):
            with self.subTest(times), self.assertRaisesRegex(SystemExit, "after --draw 960"):
                fact.refuse_times(times, 960)
        for times in ((780, 960), (1000, 1200)):
            fact.refuse_times(times, 960)

    def test_a_series_finds_the_factor_that_wins(self):
        quiet(stats.main)

        def fake(me, other, name, seat, folder, *_):
            helped = me.split("-x")[1][0] == "1"
            write_result(folder, me if helped else other, me, other, seat, name, (9, 1) if helped else (1, 9))
        with mock.patch.object(fact, "play_one", side_effect=fake), mock.patch.object(fact.build, "main") as built, \
                mock.patch.object(fact, "lint", return_value=0):
            text = quiet(fact.main, ["Good:late=1", "Idle:late=2", "Other:sink=0", "--opp", "Easy", "--maps", "Canyon|Riptide", "--tag", "t", "--both"])
        self.assertEqual(built.call_count, 4)
        self.assertIn("all: 8.0 of 16 = 50%", text)
        self.assertRegex(text, r"Good +score \+100%")
        self.assertRegex(text, r"Idle +score +[+-]0%")
        self.assertIn("hybrid: ", text)
        again = quiet(fact.main, ["Good:late=1", "Idle:late=2", "Other:sink=0", "--tag", "t", "--show"])
        self.assertEqual(again, text, "--show doesn't need the opponent or the maps")
        for wrong in (["Good:late=1", "--tag", "t", "--show"], ["A:late=1", "B:late=2", "C:sink=0", "--tag", "t"]):
            with self.subTest(wrong), self.assertRaises(SystemExit):
                fact.main(wrong)

    def test_pairs_that_follow_the_seat_are_left_out(self):
        for count, maps, both, read in ((2, "A", False, False), (2, "AB", False, True), (2, "A", True, True), (3, "AB", True, False), (5, "AB", False, True)):
            with self.subTest(count=count, maps=maps, both=both):
                played = [fact.Game(levels, name, 1, 1, seat) for levels, name, seat in fact.schedule(fact.design(count), maps, both)]
                self.assertEqual(fact.pairs_can_be_read(played), read)
        self.assertFalse(fact.pairs_can_be_read([]))

    def test_a_bad_version_stops_the_series(self):
        with mock.patch.object(fact.build, "main"), mock.patch.object(fact, "lint", return_value=1), self.assertRaises(SystemExit):
            fact.main(["A:late=1", "B:late=2", "--maps", "Canyon", "--tag", "bad"])

    def test_too_few_games_for_an_effect(self):
        self.assertIsNone(fact.effect([fact.Game((1,), "A", 1, 1)], 2, fact.level_of(0)))


class TenMinutes(unittest.TestCase):
    def setUp(self):
        quiet(stats.main)
        self.known = stats.table()

    @staticmethod
    def sample(mine, theirs, at=600):
        return {"t": at, "units": [mine, theirs], "lost": [{}, {TANK: 1}]}

    def test_the_state_is_the_same_from_both_seats(self):
        samples = [self.sample({}, {}, 300), self.sample({MINE: 7, TANK: 10}, {MINE: 2})]
        first, second = (early.state(samples, seat, self.known) for seat in (0, 1))
        self.assertAlmostEqual(first[0], early.math.log(2))
        for a, b in zip(first, second):
            self.assertAlmostEqual(a, -b)

    def test_a_game_that_ended_has_no_state(self):
        for samples in ([], [self.sample({}, {}, 500)], [{"t": 600, "units": [{}, {}]}]):
            with self.subTest(samples):
                self.assertIsNone(early.state(samples, 0, self.known))

    def test_equations(self):
        self.assertEqual([round(x, 9) for x in early.solve([[4, 2], [2, 3]], [8, 7])], [1.25, 1.5])

    def test_order(self):
        self.assertEqual(early.right_order([0.9, 0.5, 0.5, 0.1], [1, 1, 0, 0]), 0.875)
        self.assertNotEqual(early.right_order([0.5], [1]), early.right_order([0.5], [1]), "not a number")

    def test_the_fit_finds_what_wins(self):
        for number, (name, mines) in enumerate(itertools.product(("Canyon", "Riptide"), ((9, 2), (8, 3), (2, 9), (3, 8)))):
            folder = "exp-fit/x-%d" % number
            write_result(folder, "v/x" if mines[0] > mines[1] else "Easy", map_name=name)
            with open(os.path.join(games.WORK, "games", folder, "g", "samples.json"), "w", encoding="utf8") as f:
                json.dump([self.sample({MINE: mines[0]}, {MINE: mines[1]})], f)
        write_result("exp-fit/void", "void")
        os.makedirs(os.path.join(games.WORK, "games", "exp-fit", "not-played"), exist_ok=True)
        with tempfile.TemporaryDirectory() as place, mock.patch.object(early, "FILE", os.path.join(place, "early.json")):
            with open(early.FILE, "w", encoding="utf8") as f:
                json.dump({"orbital": [7]}, f)
            self.assertIn("ground: 8 games, right order 1.00", quiet(early.main, ["exp-fit"]))
            with open(early.FILE, encoding="utf8") as f:
                fits = json.load(f)
            self.assertEqual(fits["orbital"], [7], "a type of map that the series doesn't have keeps its fit")
            weights = fits["ground"]
            ahead = early.state([self.sample({MINE: 9}, {MINE: 2})], 0, self.known)
            self.assertGreater(early.chance(weights, ahead), 0.7)
            self.assertGreater(fact.early_chance([self.sample({MINE: 9}, {MINE: 2})], 0, 0.5, self.known, weights), 0.7)
        self.assertEqual(fact.early_chance([], 0, 1, self.known, weights), 1)

    def test_two_harrow_versions_are_no_series_to_fit(self):
        write_result("exp-own/one", "v/x", other="v/y")
        with self.assertRaisesRegex(SystemExit, "against an opponent"):
            quiet(early.main, ["exp-own"])

    def test_nothing_to_fit(self):
        write_result("exp-nofit/one", "v/x")
        with self.assertRaises(SystemExit):
            quiet(early.main, ["exp-nofit"])


class Records(unittest.TestCase):
    def test_collect_replaces_a_series(self):
        write_result("exp-c1/one", "v/x", log="[14:07:52.423] INFO Loaded build 124761\n")
        write_result("exp-c1/deep/two", "Easy", seat=1, map_name="Nowhere", log="INFO Loaded build 124758\n")
        write_result("exp-versions/one", "v/x", other="v/old")
        write_result("exp-others/one", "Easy", me="Hard")
        with tempfile.TemporaryDirectory() as folder:
            out = os.path.join(folder, "results.csv")
            quiet(collect.main, ["exp-c1/deep"], out)
            os.remove(os.path.join(games.WORK, "games", "exp-c1", "deep", "two", "g", "stdout.txt"))
            quiet(collect.main, ["exp-c1"], out)
            os.remove(os.path.join(games.WORK, "games", "exp-c1", "one", "g", "stdout.txt"))
            quiet(collect.main, ["exp-c1"], out)
            quiet(collect.main, ["./exp-c1/"], out)
            quiet(collect.main, [os.path.join(games.WORK, "games", "exp-c1")], out)
            for bad in ("c1", "exp-versions", "exp-others", "."):
                with self.subTest(bad), self.assertRaises(SystemExit):
                    quiet(collect.main, [bad], out)
            with self.assertRaises(SystemExit):
                quiet(collect.main, ["exp-c1/deep"], out)
            with open(out, encoding="utf8", newline="") as f:
                rows = list(csv.DictReader(f))
        self.assertEqual([(r["series"], r["version"], r["opponent"], r["result"], r["harrow_seat"], r["type"], r["minutes"], r["build"]) for r in rows], [
            ("c1", "x", "Easy", "loss", "1", "?", "15.0", "124758"), ("c1", "x", "Easy", "win", "0", "land", "15.0", "124761")])

    def test_package(self):
        with tempfile.TemporaryDirectory() as folder:
            tree, out = os.path.join(folder, "tree"), os.path.join(folder, "mod")
            os.makedirs(os.path.join(tree, "pa", "ai_harrow"))
            os.makedirs(os.path.join(out, "pa", "ai_harrow", "stale"))
            with open(os.path.join(tree, "personality.json"), "w", encoding="utf8") as f:
                json.dump({"name": "Harrow"}, f)
            os.makedirs(os.path.join(tree, "pa", "ai_harrow", "unit_maps"))
            with open(os.path.join(tree, "pa", "ai_harrow", "unit_maps", "x.json"), "w", encoding="utf8") as f:
                f.write('{"unit_map": {"A": {"unit_types": "Tank & Custom58"}, "B": {"unit_types": "Bot & Custom1"}}}')
            quiet(package.main, tree, out)
            self.assertEqual(os.listdir(os.path.join(out, "pa", "ai_harrow")), ["unit_maps"])
            self.assertTrue(os.path.exists(os.path.join(out, "modinfo.json")))
            with open(os.path.join(out, "ui", "mods", "com.pa.quitch.harrow", "new_game.js"), encoding="utf8") as f:
                script = f.read()
            self.assertIn('"name": "Harrow"', script)
            self.assertIn('known = ["UNITTYPE_Custom1", "UNITTYPE_Custom58"]', script)

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_random_never_gives_harrow_a_commander_it_cannot_play(self):
        for commanders, offered in (("base own", True), ("base foreign", False), ("base child", False), ("base", True)):
            with self.subTest(commanders):
                run = subprocess.run(["node", "-e", LOBBY % (json.dumps(commanders.split()), package.script({"name": "Harrow"}, ["UNITTYPE_Custom58"]))],
                                     capture_output=True, encoding="utf8", check=True)
                self.assertEqual(run.stdout.split(), ["true" if offered else "false", "true"], run.stderr)
