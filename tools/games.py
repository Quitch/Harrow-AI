"""What the series scripts share: lanes of play.py runs, each with a folder and ports of its own"""
import glob
import json
import os
import queue
import subprocess
import sys
import threading

from paths import TOOLS, WORK

PLAYING = "playing.lock"   # play.py holds this file in its folder


def pools(name="pools.json"):
    with open(os.path.join(TOOLS, name), encoding="utf8") as f:
        return json.load(f)


def tidy(name):
    """The same name for an entrant however it was typed: v/mine@legion for ./v/mine/@legion"""
    folder, at, faction = name.partition("@")
    return os.path.normpath(folder.replace("\\", "/")).replace("\\", "/") + at + faction


def result(folder):
    """The outcome of a one-game folder under work/games, or None when it has not been played"""
    path = os.path.join(WORK, "games", folder, "results.json")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf8") as f:
        return json.load(f)[0]


def running(folder):
    """Whether play.py is still at work in a folder, or a server that outlived it. Windows doesn't rename a file that a program has open for writing."""
    place = glob.escape(os.path.join(WORK, "games", folder))
    for held in glob.glob(os.path.join(place, PLAYING)) + glob.glob(os.path.join(place, "*", "stdout.txt")):
        try:
            os.rename(held, held + "~")
        except PermissionError:
            return True
        os.rename(held + "~", held)
    return False


def points(game, me):
    """1 for a win, 0 for a loss, and half for a draw"""
    if me not in (game["a"], game["b"]):
        sys.exit("a game of %s v %s, not of %s" % (game["a"], game["b"], me))
    return {me: 1, "draw": 0.5}.get(game["winner"], 0)


def play_one(me, other, map_name, seat, folder, port, draw, wall, adj=0, econ=1.0):
    """Raises an error when play.py fails. A game that doesn't end is void, and not an error."""
    first, second = (me, other) if seat == 0 else (other, me)
    subprocess.run([sys.executable, "play.py", "--a", first, "--b", second, "--maps", map_name, "--jobs", "1", "--half", "--out", folder, "--draw", str(draw),
                    "--wall", str(wall), "--port", str(port), "--adj", str(adj), "--econ", str(econ)], cwd=TOOLS, stdout=subprocess.DEVNULL, check=True)


def in_lanes(work, jobs, lanes):
    """Calls work(job) for every job, several at a time. Raises the first error at the end, so a run that broke off doesn't look finished."""
    waiting, errors = queue.Queue(), []
    for job in jobs:
        waiting.put(job)

    def lane():
        while True:
            try:
                job = waiting.get_nowait()
            except queue.Empty:
                return
            try:
                work(job)
            except Exception as error:
                errors.append(error)
    threads = [threading.Thread(target=lane) for _ in range(lanes)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    if errors:
        raise errors[0]
