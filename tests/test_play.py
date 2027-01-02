"""The match runner, with the game server replaced by a function that writes a log"""
import contextlib
import io
import json
import os
import subprocess
import sys
import threading
import time
import unittest
import zipfile
from unittest import mock

import duel
import games
import play
import stats
from .fake_game import UNITS

LOG = ["noise", 'x AIM sample {"t": 30, "units": [{}, {}]}', 'x AIM sample {"t": 60, "un', 'x AIM stats {"n": 1}']


def ended(first_lost, second_lost):
    return LOG + ["AIM result " + json.dumps({"t": 700, "defeated": [first_lost, second_lost]})]


class Logs(unittest.TestCase):
    def test_outcomes(self):
        for lost, result in (((True, False), "B"), ((False, True), "A"), ((True, True), "draw"), ((False, False), "draw")):
            with self.subTest(result):
                out, samples = play.read_log(ended(*lost))
                self.assertEqual((out["result"], out["t"], out["stats"], len(samples), out["both_dead"]), (result, 700, {"n": 1}, 1, all(lost)))

    def test_a_match_that_never_ended(self):
        self.assertEqual(play.read_log(LOG)[0]["result"], "void")


class Matches(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with contextlib.redirect_stdout(io.StringIO()):
            stats.main()
        tree = os.path.join(games.WORK, "v", "mine")
        os.makedirs(os.path.join(tree, "pa"), exist_ok=True)
        with open(os.path.join(tree, "personality.json"), "w", encoding="utf8") as f:
            json.dump({"name": "Mine"}, f)

    def run_main(self, *args, stuck=0):
        self.seen = []

        def fake(line, log, *_):
            downloads = line[line.index("--download-dir") + 1].rstrip("\\")
            with open(os.path.join(downloads, "match.json"), encoding="utf8") as f:
                config = json.load(f)
            lists = []
            if os.path.exists(os.path.join(downloads, "units.zip")):
                with zipfile.ZipFile(os.path.join(downloads, "units.zip")) as z:
                    lists = json.loads(z.read("pa/units/unit_list.json"))["units"]
            self.seen.append({"line": line, "config": config, "units": lists})
            mine = [army["personality"]["name"] == "Mine" for army in config["armies"]]
            never_began = LOG + ['AIM stuck {"t": 151, "armies": [false, true]}']
            with open(log, "w", encoding="utf8") as f:
                f.write("\n".join(never_began if len(self.seen) <= stuck else ended(not mine[0], not mine[1])))
            return 0
        said = io.StringIO()
        with mock.patch.object(play, "run_server", side_effect=fake), contextlib.redirect_stdout(said):
            play.main(["--a", "v/mine", "--maps", "Field", "--jobs", "1", *args])
        return said.getvalue()

    def test_both_seats(self):
        text = self.run_main("--b", "Easy", "--out", "both")
        self.assertIn("v/mine v Easy: W2 L0 D0 void0 score 100.0%", text)
        self.assertEqual([m["config"]["armies"][0]["personality"]["name"] for m in self.seen], ["Mine", "Easy"])
        self.assertEqual(self.seen[0]["config"]["match"]["costs"][UNITS + "land/tank/tank.json"], 150)
        with open(os.path.join(games.WORK, "games", "both", "results.json"), encoding="utf8") as f:
            self.assertEqual([game["winner"] for game in json.load(f)], ["v/mine", "v/mine"])

    def test_a_folder_shows_that_it_is_played_in(self):
        held = []

        def fake(*_):
            held.append((os.path.exists(os.path.join(games.WORK, "games", "busy", games.PLAYING)), games.running("busy")))
        with mock.patch.object(play, "play_all", side_effect=fake):
            play.main(["--a", "v/mine", "--maps", "Field", "--out", "busy"])
        self.assertEqual(held, [(True, os.name == "nt")], "only Windows refuses to rename an open file")
        self.assertFalse(games.running("busy"))

    def test_a_game_that_never_began_is_played_again(self):
        self.assertIn("W1 L0 D0 void0", self.run_main("--b", "Easy", "--out", "again", "--half", stuck=2))
        self.assertEqual(self.seen[0]["config"]["match"]["starts"], [True, True])
        self.assertEqual(len(self.seen), 3)
        self.assertIn("W0 L0 D0 void1", self.run_main("--b", "Easy", "--out", "again", "--half", stuck=9))
        self.assertEqual(len(self.seen), 3)

    def test_a_faction_match_merges_the_unit_lists(self):
        self.run_main("--b", "qHard@legion", "--out", "mixed", "--half", "--debug", "--speed", "0")
        match = self.seen[0]
        self.assertIn(UNITS + "land/l_tank/l_tank.json", match["units"])
        self.assertEqual(match["config"]["armies"][1]["slots"][0]["commander"], play.COMMANDERS["legion"])
        self.assertIn("--ai-debug", match["line"])
        self.assertIn("--no-waiting", match["line"])
        mounts = json.loads(match["line"][match["line"].index("--mount-zips") + 1])
        self.assertEqual(len(mounts), 5)
        self.assertEqual(mounts[-1][0], "/download/units.zip")

    def test_maps_with_units_on_them_are_refused(self):
        with self.assertRaises(SystemExit):
            play.main(["--maps", "Camp", "--out", "never"])

    def test_names_that_are_not_there(self):
        for args in (("--b", "Esay"), ("--b", "Easy", "--a", "v/none"), ("--b", "Easy@bees"), ("--maps", "Feild")):
            with self.subTest(args), self.assertRaises(SystemExit):
                play.main(["--a", "v/mine", "--maps", "Field", "--out", "never", *args])

    def test_a_bad_core_mask_stops_before_any_match(self):
        with mock.patch.dict(os.environ, {"HARROW_CORES": "0-7"}), mock.patch.object(play, "run_server") as run, self.assertRaises(ValueError):
            play.main(["--a", "v/mine", "--b", "Easy", "--maps", "Field", "--out", "never"])
        run.assert_not_called()

    @contextlib.contextmanager
    def memory(self, *free, total=32.0, started=()):
        """The free memory at each look, after games that started so many seconds ago. A wait lets a minute pass. Yields the mock of time.sleep."""
        def write(*ago):
            with open(os.path.join(play.WORK, "last-start"), "w", encoding="utf8") as f:
                f.writelines("%.0f\n" % (time.time() - seconds) for seconds in ago)
        write(*started)
        with mock.patch.object(play, "memory", side_effect=[(gb, total) for gb in free]), mock.patch.object(play.time, "sleep", side_effect=lambda _: write()) as sleep:
            yield sleep

    def test_a_game_waits_for_free_memory(self):
        with self.memory(2.5, 5.9, 6.1) as sleep:
            play.wait_for_memory(0)
            sleep.assert_not_called()
            play.wait_for_memory(6)
        self.assertEqual(sleep.call_count, 2)

    def test_two_games_dont_start_at_the_same_moment(self):
        with self.memory(9, 9, 9) as sleep:
            play.wait_for_memory(6)
            sleep.assert_not_called()
            play.wait_for_memory(6)
        sleep.assert_called_once()

    def test_each_start_of_the_last_minute_asks_for_as_much_again(self):
        for free, started, starts in ((13, (20,), True), (11, (20,), False), (13, (20, 40), False), (7, (70, 300), True)):
            with self.subTest(free=free, started=started), self.memory(free, started=started):
                self.assertEqual(play.may_start(6), starts)

    def test_a_start_can_ask_for_less_than_the_first(self):
        with self.memory(*[9] * 5), mock.patch.dict(os.environ, {"HARROW_CLAIM": "1.5"}):
            self.assertEqual([play.may_start(6) for _ in range(5)], [True, True, True, False, False])

    def test_starts_add_up(self):
        with self.memory(*[13] * 5):
            self.assertEqual([play.may_start(6) for _ in range(5)], [True, True, False, False, False])

    def test_only_one_thread_starts_a_game(self):
        together, got = threading.Barrier(8), []

        def look():
            together.wait()
            got.append(play.may_start(6))
        with self.memory(*[9] * 8):
            threads = [threading.Thread(target=look) for _ in range(8)]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join()
        self.assertEqual(sorted(got), [False] * 7 + [True])

    def test_the_lock_of_a_stopped_runner_goes(self):
        """The file stays, and nobody holds it any more"""
        holds = "import os, play, sys\nlock = open(sys.argv[1], 'a')\nprint(play.take(lock), flush=True)\nsys.stdin.read()\nos._exit(1)"
        with self.memory(9), subprocess.Popen([sys.executable, "-c", holds, os.path.join(play.WORK, "last-start.lock")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                                              cwd=os.path.dirname(play.__file__)) as other:
            self.assertEqual(other.stdout.readline().strip(), "True")
            self.assertFalse(play.may_start(6))
            other.communicate()   # it ends without giving the lock back
            self.assertTrue(play.may_start(6))

    def test_memory_wanted(self):
        self.assertEqual(play.memory_wanted(), 0)
        for given, wanted in (("6", 6), ("0", 0), ("6GB", None), ("6000", None), ("-1", None), ("nan", None)):
            with self.subTest(given), self.memory(9), mock.patch.dict(os.environ, {"HARROW_FREE": given}):
                if wanted is None:
                    self.assertRaises(SystemExit, play.memory_wanted)
                else:
                    self.assertEqual(play.memory_wanted(), wanted)

    def bench(self, *args, unended=0):
        """duel.py with a server that lets half of the tanks win, and leaves the first few fights without an end"""
        tank, fights = UNITS + "land/tank/tank.json", []
        self.led = []

        def fake(line, log, *_):
            with open(os.path.join(line[line.index("--download-dir") + 1].rstrip("\\"), "match.json"), encoding="utf8") as f:
                match = json.load(f)
            drops = match["match"]["drops"]
            self.led.append([army["slots"][0]["commander"] for army in match["armies"]])
            groups = [[path for army, path, _ in drops["units"] if army == side] for side in (0, 1)]
            fights.append(groups)
            samples = [{"t": t, "units": [{path: left(path, len(group)) for path in group} for group in groups]} for t, left in (
                (20, lambda path, many: many), (40, lambda path, many: many // 2 if path == tank else 0))]
            with open(log, "w", encoding="utf8") as f:
                f.write("\n".join(["AIM sample " + json.dumps(sample) for sample in samples] + (ended(False, False)[-1:] if len(fights) > unended else [])))
            return 0
        said = io.StringIO()
        with mock.patch.object(play, "run_server", side_effect=fake), contextlib.redirect_stdout(said):
            duel.main(["tank", "--against", "fabber", "--lead", "v/mine", "--metal", "1200", "--at", "Field:300,400,0", "--jobs", "1", "--out", "bench", *args])
        return said.getvalue(), fights

    def test_a_fight_on_the_bench(self):
        text, fights = self.bench("--repeat", "1")
        self.assertEqual([sorted(map(len, groups)) for groups in fights], [[8, 12], [8, 12]])
        self.assertNotEqual(*fights)   # both seats
        self.assertIn("+0.50", text)

    def test_a_fight_between_two_factions(self):
        text, _ = self.bench("--repeat", "1", "--other", "legion")
        self.assertEqual(self.led, [[play.COMMANDERS[""], play.COMMANDERS["legion"]], [play.COMMANDERS["legion"], play.COMMANDERS[""]]])
        self.assertIn("+0.50", text)
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            duel.options(["tank", "--lead", "v/mine", "--other", "legion"])

    def test_a_fight_that_never_ended_does_not_count(self):
        text, _ = self.bench("--repeat", "1", unended=2)
        self.assertEqual(text.count("the fight never ended"), 2)
        self.assertNotIn("+0.50", text)

    def test_every_game_of_harrow_has_the_mod_it_requires(self):
        entrants = play.Entrants(("Easy",))
        self.assertEqual(entrants.sources("Easy"), [])
        self.assertEqual([os.path.basename(s) for s in entrants.sources("v/x@legion")], ["x", "aibf", "legion"])

    def test_faction_mods_are_mounted_first(self):
        entrants = play.Entrants(("qHard@legion",))
        self.assertEqual([os.path.basename(s) for s in entrants.sources("qHard@legion")], ["queller", "aibf", "legion"])
        folder = os.path.join(games.WORK, "mounts")
        os.makedirs(folder, exist_ok=True)
        entrants.zip_all(folder)
        entrants.mounts(("qHard@legion", "qHard@legion"), folder)
        with zipfile.ZipFile(os.path.join(folder, "m0.zip")) as z:
            self.assertIn("pa/units/land/l_tank/l_tank.json", z.namelist())
