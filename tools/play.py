"""Headless match runner. python play.py --a v/mine --b Absurd --maps dev --jobs 4 --out dev1 [--draw 3600]
A name can end in @legion, @bugs or @exiles, for example qUber@legion: that side then plays the faction. setup.py --factions gets the mods.
Sides are swapped: every map is played with A in army 0 and again in army 1 (unless --half)."""
import argparse
import ctypes
import json
import os
import random
import re
import shutil
import subprocess
import sys
import threading
import time
import zipfile

from games import PLAYING, in_lanes, pools, tidy
from paths import LOCAL, PA, WORK
from stats import read_json, table, unit_list

if os.name == "nt":
    import msvcrt
else:   # the tests run on Linux too
    import fcntl

SERVER = os.path.join(PA, "bin_x64", "server.exe")
SYSTEMS = os.path.join(PA, "media", "ui", "main", "shared", "default_systems.json")
COMMANDERS = {"": "/pa/units/commanders/imperial_delta/imperial_delta.json", "legion": "/pa/units/commanders/l_overwatch/l_overwatch.json",
              "bugs": "/pa/units/commanders/bug_commander/bug_commander.json", "exiles": "/pa/units/commanders/exiles_maxim/exiles_maxim.json"}
COLOURS = ([[210, 50, 44], [51, 151, 197]], [[182, 54, 182], [219, 217, 37]])
LOBBY = {"dynamic_alliances": False, "dynamic_alliance_victory": False, "eradication_mode": False, "eradication_mode_sub_commanders": False,
         "eradication_mode_factories": False, "eradication_mode_fabricators": False, "bounty_mode": False, "bounty_value": 0.2, "sandbox": False,
         "listen_to_spectators": False, "game_type": "FreeForAll", "land_anywhere": False, "sudden_death_mode": False, "shuffle_landing_zones": False}
MESSAGE = re.compile(r"AIM (\w+) (.*)$")
DETAILS = ("unit", "army", "sim", "stats", "fatal", "stuck", "refused")


def faction(name):
    return name.partition("@")[2]


def zip_tree(folder, target):
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        for place, _, names in os.walk(folder):
            for name in names:
                path = os.path.join(place, name)
                z.write(path, os.path.relpath(path, folder).replace("\\", "/"))


class Entrants:
    """Personalities and files, by name: an opponent, or a folder under work/ with personality.json and pa/"""

    def __init__(self, names):
        self.opponents = read_json(os.path.join(LOCAL, "opponents.json"))
        self.names = names
        for name in names:
            missing = [source for source in self.sources(name) if not os.path.isdir(source)]
            if missing or not self.personality(name):
                sys.exit("%s isn't an opponent or a version%s" % (name, ": no " + ", ".join(missing) if missing else ""))
        self.zips = {}   # a source folder: its zip

    def personality(self, name):
        plain = name.partition("@")[0]
        return self.opponents.get(plain) or read_json(os.path.join(WORK, plain, "personality.json"))

    def sources(self, name):
        plain = name.partition("@")[0]
        mods = [faction(name)] if faction(name) else []
        if plain not in self.opponents:   # Harrow's modinfo.json requires AI Bugfixes, so a player always has both
            return [os.path.join(WORK, plain)] + [os.path.join(LOCAL, "src", mod) for mod in ["aibf"] + mods]
        return [os.path.join(LOCAL, "src", mod) for mod in (["queller", "aibf"] if plain.startswith("q") else []) + mods]

    def zip_all(self, folder):
        for name in self.names:
            for source in self.sources(name):
                if source not in self.zips:
                    self.zips[source] = os.path.join(folder, "_z%d.zip" % len(self.zips))
                    zip_tree(source, self.zips[source])

    def mounts(self, pair, folder):
        """Copies a game's files into its download folder. The last mount wins, and AI Bugfixes must win over the faction mods."""
        sources = sorted({s: None for name in pair for s in self.sources(name)}, key=lambda s: os.path.basename(s) not in COMMANDERS)
        out = []
        for i, source in enumerate(sources):
            shutil.copyfile(self.zips[source], os.path.join(folder, "m%d.zip" % i))
            out.append(["/download/m%d.zip" % i, "/"])
        played = sorted({faction(name) for name in pair} - {""})
        if played:   # each mod ships the whole unit list, so two of them need a merged one
            units = unit_list() + [unit for mod in played for unit in unit_list(mod)]
            with zipfile.ZipFile(os.path.join(folder, "units.zip"), "w") as z:
                z.writestr("pa/units/unit_list.json", json.dumps({"units": units}))
            out.append(["/download/units.zip", "/"])
        return out


def army(name, seat, personality, econ):
    slot = {"name": "%s_%d" % (re.sub(r"[/@]", "-", name), seat), "commander": COMMANDERS[faction(name)], "client": None, "army": seat, "slot": 0, "ai": True,
            "personality": personality, "landing_policy": "no_restriction", "creator": False}
    return {"slots": [slot], "alliance_group": 0, "spec_tag": "", "color": COLOURS[seat], "color_index": seat, "econ_rate": econ, "personality": personality,
            "landing_policy": "no_restriction"}


def match_config(armies, system, args, drops=None):
    """What ai_match.js reads: the lobby's game description, the armies, and how to run the match. drops: units that appear during it, for duel.py"""
    lobby = {"armies": [{"slots": ["player"], "alliance_group": 0, "spec_tag": ""}] * 2, "system": system, "enable_lan": False, "spectators": 0,
             "password": "", "friends": [], "blocked": [], "public": False, "players": 2, "vs_ai": False, "game_options": LOBBY}
    return {"game": lobby, "armies": armies, "players": {}, "ranked": False,
            "match": {"adj": args.adj, "costs": args.costs, "speed": args.speed, "sample": args.sample, "draw": args.draw, "describe": args.describe, "drops": drops,
                      "starts": [not slot["personality"].get("idle") for army in armies for slot in army["slots"]]}}


def command(folder, downloads, mounts, port, args):
    out = [SERVER, "--headless", "--state", "ai_match", "--disable-replays", "--disable-upnp", "--port", str(port), "--output-dir", folder,
           "--download-dir", downloads + "\\", "--userdatadir", folder, "--scripturl", os.path.join(LOCAL, "server-script").replace("\\", "/") + "/",
           "--mount-zips", json.dumps(mounts), "--max-threads", str(args.threads), "--mt-enabled", "--ai-log", "--squelch-messages"]
    return out + (["--ai-debug"] if args.debug else []) + ([] if args.speed else ["--no-waiting"])


def run_server(line, log, wall, cores):
    """Runs one match below normal priority. cores: a mask of the processors that it may use. Returns the exit code."""
    with open(log, "w", encoding="utf8", errors="replace") as out:
        server = subprocess.Popen(line, stdout=out, stderr=subprocess.STDOUT, cwd=os.path.dirname(SERVER),
                                  creationflags=subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS)
        try:
            ctypes.windll.kernel32.SetProcessAffinityMask(int(server._handle), ctypes.c_size_t(cores))
            return server.wait(wall)
        except subprocess.TimeoutExpired:
            return None
        finally:
            server.kill()   # nothing happens when it has ended
            server.wait()


def messages(lines):
    """(kind, content) for each line that ai_match.js wrote"""
    for found in filter(None, map(MESSAGE.search, lines)):
        try:
            yield found.group(1), json.loads(found.group(2))
        except ValueError:   # another line cut into this one
            continue


def outcome(first_lost, second_lost):
    if first_lost == second_lost:
        return "draw"
    return "B" if first_lost else "A"


def read_log(lines):
    """The outcome and the samples in a server log. A match that never ended is void."""
    out, samples = {"result": "void", "t": None}, []
    for kind, content in messages(lines):
        if kind == "sample":
            samples.append(content)
        elif kind in DETAILS:
            out[kind] = content
        elif kind == "result":
            out["t"] = content["t"]
            out["result"] = outcome(*content["defeated"])
            out["both_dead"] = all(content["defeated"])   # the other draws ran out of time
    return out, samples


def cores():
    """A mask of the processors that the servers may use"""
    return int(os.environ.get("HARROW_CORES", "0xFFFF"), 0)


class Memory(ctypes.Structure):
    """MEMORYSTATUSEX, as Windows fills it"""
    _fields_ = [("length", ctypes.c_uint32), ("load", ctypes.c_uint32)] + [(name, ctypes.c_uint64) for name in (
        "total", "free", "total_page", "free_page", "total_virtual", "free_virtual", "extended")]


def memory():
    """GB of memory: what no program uses, and all of it"""
    state = Memory(length=ctypes.sizeof(Memory))
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(state))
    return state.free / 2 ** 30, state.total / 2 ** 30


def memory_wanted():
    """HARROW_FREE: the GB that must be free before a game starts. 0 if it isn't set, and then no game waits"""
    given = os.environ.get("HARROW_FREE", "0")
    try:
        wanted = float(given)
    except ValueError:
        wanted = -1
    if not 0 <= wanted < (memory()[1] if wanted > 0 else 1):
        sys.exit("HARROW_FREE isn't a number of GB that this computer has: " + given)
    return wanted


def take(lock):
    """Whether this open file was free. The system frees it when it's closed, also when its runner is stopped."""
    try:
        if os.name == "nt":
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        return False
    return True


def may_start(wanted):
    """Whether a game may start now. If so, it goes into the list of starts that all runners share: a new server needs a minute before its memory shows,
    so each start of the last minute asks for as much again, or for HARROW_CLAIM GB. Only one thread of one runner looks at a time; the others get a no."""
    starts = os.path.join(WORK, "last-start")
    with open(starts + ".lock", "a", encoding="utf8") as lock:
        if not take(lock):
            return False
        now = time.time()
        with open(starts, "a+", encoding="utf8") as f:
            f.seek(0)
            recent = [start for start in map(float, f) if now - start < 60]
        if memory()[0] < wanted + float(os.environ.get("HARROW_CLAIM", wanted)) * len(recent):
            return False
        with open(starts, "w", encoding="utf8") as f:
            f.writelines("%.0f\n" % start for start in [*recent, now])
        return True


def wait_for_memory(wanted):
    """Returns when so many GB are free. A server on an Orbital map can grow to 4.5 GB, and one stopped for want of memory is a void game."""
    while wanted and not may_start(wanted):
        time.sleep(random.uniform(5, 20))


def play(game, folder, entrants, args, drops=None):
    """One game. game: number, name, both sides, and map"""
    number, gid, pair, map_name = game
    folder = os.path.join(folder, gid)
    downloads = os.path.join(folder, "dl")
    shutil.rmtree(folder, ignore_errors=True)
    os.makedirs(downloads)
    armies = [army(name, seat, entrants.personality(name), args.econ) for seat, name in enumerate(pair)]
    with open(os.path.join(downloads, "match.json"), "w", encoding="utf8") as f:
        json.dump(match_config(armies, args.systems[map_name], args, drops), f)
    line = command(folder, downloads, entrants.mounts(pair, downloads), args.port + number, args)
    log = os.path.join(folder, "stdout.txt")
    wait_for_memory(args.free)
    started = time.time()
    code = run_server(line, log, args.wall, args.cores)
    shutil.rmtree(downloads, ignore_errors=True)
    out = {"gid": gid, "a": pair[0], "b": pair[1], "map": map_name, "wall": round(time.time() - started), "rc": code}
    with open(log, encoding="utf8", errors="replace") as f:
        ended, samples = read_log(f)
    with open(os.path.join(folder, "samples.json"), "w", encoding="utf8") as f:
        json.dump(samples, f)
    out.update(ended)
    out["winner"] = {"A": pair[0], "B": pair[1]}.get(out["result"], out["result"])
    return out


def schedule(first, second, maps, half):
    """(number, name, sides, map) for every game: each map from both seats, or from one"""
    turns = [(name, swap) for name in maps for swap in ((0,) if half else (0, 1))]
    return [(i, "%02d-%s-%d" % (i, re.sub(r"\W+", "", name), swap), (second, first) if swap else (first, second), name)
            for i, (name, swap) in enumerate(turns, 1)]


def total(results, me, other):
    won, lost, drawn, void = (sum(r["winner"] == who for r in results) for who in (me, other, "draw", "void"))
    return "%s v %s: W%d L%d D%d void%d score %.1f%%" % (me, other, won, lost, drawn, void, 100 * (won + drawn / 2) / max(1, won + lost + drawn))


def options(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", default="mod")
    ap.add_argument("--b", default="Absurd")
    ap.add_argument("--maps", default="dev", help="a pool from pools.json, or names with | between them")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--out", required=True)
    ap.add_argument("--draw", type=int, default=3600)
    ap.add_argument("--half", action="store_true")
    ap.add_argument("--sample", type=int, default=30)
    ap.add_argument("--econ", type=float, default=1.0)
    ap.add_argument("--debug", action="store_true")
    ap.add_argument("--describe", action="store_true")
    ap.add_argument("--wall", type=int, default=1500)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--speed", type=float, default=20)
    ap.add_argument("--adj", type=float, default=0, help="end a game when one side is worth this many times the other for 4 checks 30 s apart, after 600 s")
    ap.add_argument("--port", type=int, default=21000)
    args = ap.parse_args(argv)
    args.a, args.b = tidy(args.a), tidy(args.b)
    return args


def main(argv=None):
    args = options(argv)
    maps = pools().get(args.maps) or [name.strip() for name in args.maps.split("|")]
    args.cores, args.free = cores(), memory_wanted()
    args.costs = {path: unit[2] for path, unit in table().items() if "Commander" not in unit[13]}
    args.systems = {system["name"]: system for system in read_json(SYSTEMS)}
    unknown = [name for name in maps if name not in args.systems]
    if unknown:
        sys.exit("not a pool or a map: " + ", ".join(unknown))
    placed = [name for name in maps if any(planet.get("units") for planet in args.systems[name]["planets"])]
    if placed:
        sys.exit("maps with neutral or hostile units already on them: " + ", ".join(placed))
    out = os.path.join(WORK, "games", args.out)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, PLAYING), "w", encoding="utf8"):   # held open until the end, and running() looks for that
        play_all(args, maps, out)


def play_all(args, maps, out):
    entrants = Entrants((args.a, args.b))
    entrants.zip_all(out)
    results, writing = [], threading.Lock()

    def work(game):
        for _ in range(3):
            done = play(game, out, entrants, args)
            if "stuck" not in done:
                break
        with writing:
            results.append(done)
            with open(os.path.join(out, "results.json"), "w", encoding="utf8") as f:
                json.dump(results, f, indent=1)
        print("%-28s winner=%-10s t=%s wall=%ss rc=%s" % (done["gid"], done["winner"], done["t"], done["wall"], done["rc"]), flush=True)
    in_lanes(work, schedule(args.a, args.b, maps, args.half), args.jobs)
    print(total(results, args.a, args.b))


if __name__ == "__main__":
    main()
