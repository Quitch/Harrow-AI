"""python collect.py <folder under work/games> ...: adds each game's outcome to docs/results.csv (one row a game), replacing rows of the same series"""
import csv
import glob
import json
import os
import re
import sys

from paths import REPO, TOOLS, WORK

OUT = os.path.join(REPO, "docs", "results.csv")
HEAD = ["series", "version", "opponent", "map", "type", "harrow_seat", "result", "minutes", "build"]
BUILD = re.compile(r"Loaded build (\d+)")


def game_build(folder, game):
    """The game build that a match ran on, from the head of its log. Empty when the log is gone."""
    path = os.path.join(folder, game.get("gid", ""), "stdout.txt")
    if not os.path.isfile(path):
        return ""
    with open(path, encoding="utf8", errors="replace") as f:
        found = BUILD.search(f.read(20000))
    return found.group(1) if found else ""


def row(series, game, types, build=""):
    if ("/" in game["a"]) == ("/" in game["b"]):   # a version's name is a folder
        sys.exit("%s: results.csv is for games of a Harrow version against an opponent" % series)
    seat = 0 if "/" in game["a"] else 1
    me, other = (game["a"], game["b"]) if seat == 0 else (game["b"], game["a"])
    result = {me: "win", other: "loss"}.get(game["winner"], game["winner"])
    return {"series": series, "version": me.split("/")[-1], "opponent": other, "map": game["map"], "type": types.get(game["map"], "?"), "harrow_seat": seat,
            "result": result, "minutes": round(game["t"] / 60, 1) if game["t"] else "", "build": build}


def game_key(row):
    """What identifies a game among those of a series, for keeping its build when the log is gone"""
    return tuple(str(row[name]) for name in HEAD if name not in ("series", "type", "build"))


def games(folder):
    """(game, build) for each game. A series is one results.json, or one for each game in a folder of its own"""
    for path in sorted(glob.glob(os.path.join(folder, "**", "results.json"), recursive=True)):
        with open(path, encoding="utf8") as f:
            played = json.load(f)
        yield from ((game, game_build(os.path.dirname(path), game)) for game in played)


def main(names, out=OUT):
    with open(os.path.join(TOOLS, "classes.json"), encoding="utf8") as f:
        types = json.load(f)
    rows = []
    if os.path.exists(out):
        with open(out, encoding="utf8", newline="") as f:
            rows = list(csv.DictReader(f))
    root = os.path.realpath(os.path.join(WORK, "games"))
    for folder in (os.path.realpath(os.path.join(root, name)) for name in names):   # its own spelling, however it was typed
        series = os.path.relpath(folder, root).replace("\\", "/").removeprefix("exp-")
        if series == ".":
            sys.exit("name the series' folders, not the folder that holds them all")
        played = [row(series, game, types, build) for game, build in games(folder)]
        if not played:
            sys.exit("no games in " + folder)
        if any(series.startswith(r["series"] + "/") for r in rows):
            sys.exit(series + " is part of a series that is in the table: collect that one")
        old = [r for r in rows if (r["series"] + "/").startswith(series + "/")]
        builds = {game_key(r): r["build"] for r in old if r.get("build")}
        for r in played:
            r["build"] = r["build"] or builds.get(game_key(r), "")
        rows = [r for r in rows if r not in old] + played
    with open(out, "w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, HEAD, restval="", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), "games in", out)


if __name__ == "__main__":
    main(sys.argv[1:])
