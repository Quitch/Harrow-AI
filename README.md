# Harrow AI

An original skirmish AI for Planetary Annihilation: TITANS. **Work in progress: not released, and not yet at its goal.**

The goal is an AI that beats the game's own Absurd difficulty, and then Queller AI's Q-Uber, on every type of map. It was designed
from the [Queller AI documentation](https://github.com/Quitch/Queller-AI/tree/develop/docs), the game's unit specs and its own test games.
It doesn't copy AI files or values from the base game or from Queller. The project is also a test of that documentation: what was
missing or unclear is listed in [documentation gaps](docs/documentation-gaps.md).

## How it plays

It expands quickly, stays with basic factories for a long time, and attacks with massed tanks and bots. In systems with several planets
it raises a launch pad and a teleporter early, and settles the other planets through them.

## Where it stands

| Opponent | Land | Hybrid (land and sea) | Orbital (more than one planet) | Beaten? |
|---|---|---|---|---|
| Absurd | 19-1 | 3-5 | 2-4 | Not yet: 24-10 overall, but only on Land |
| Q-Gold | 7-1 | 2-4 | 4-1-1 | Development games only |
| Q-Platinum | 5-3 | 2-4 | 1-5 | Development games only |

These are the results of the version in this branch's `pa/`, tag `absurd-1`. Newer experiments are in [testing](docs/testing.md).

The plan: beat Absurd and Q-Uber on every map type with the base game's units, then add Legion, Bugs and Exiles, each by the same path.

## What is here

| Path | What it is |
|---|---|
| `modinfo.json`, `pa/`, `ui/` | The mod. `pa/ai_harrow/` is generated: change `tools/build.py`, not these files |
| `docs/testing.md` | How a result is judged, and every result so far |
| `docs/originality.md` | The rules for not copying, each AI file that was opened, and what watching the opponents led to |
| `docs/documentation-gaps.md` | What the Queller documentation didn't answer |
| `tools/` | The generator, a runner for AI v AI matches without a game client, and the scripts that score the results |
| `tests/` | Tests of the tools. They need neither the game nor `tools/local/` |

## Using the tools

You need Windows, the game with TITANS, Python 3.12 or later, Node, and checkouts of
[Queller-AI](https://github.com/Quitch/Queller-AI) and [AI-Bugfixes](https://github.com/Quitch/AI-Bugfixes). Run these in `tools/`:

```sh
python setup.py --queller <Queller-AI folder> --aibf <AI-Bugfixes folder>
python build.py ../work/v/mine tower=0.1          # generate a version with one setting changed
python lint.py ../work/v/mine                     # refuse a version that the docs say would misbehave
python play.py --a v/mine --b Absurd --maps "Alloy|Riptide" --jobs 2 --out try1
```

A match takes a few minutes for each game, and a series can run for hours. Other scripts that play or score games:

| Script | What it does |
|---|---|
| `milestone.py` | One version against one opponent on the development maps, 48 games for each map type |
| `fact.py` | A factorial: 16 versions, with each of up to eight changes on in half of them |
| `collect.py` | Writes `docs/results.csv` from the results of the series that you name |

The generator is `build.py`, with one module for each kind of list: `fabbers.py`, `factories.py`, `platoons.py`, and `races.py` for the factions.

Run the tests from the repo's folder with `python -m unittest discover -s tests -t .`

To play the faction mods too, add `--factions <folder with the mods' zips>` to `setup.py`, and end an entrant's name in `@legion`, `@bugs`, or `@exiles`.

`setup.py` makes `tools/local/`, which holds copies of the game's server scripts and of the opponents. They aren't covered by this
repo's licence, so they are never committed. Set `PA_DIR` if the game isn't in Steam's default folder.

## Licence

[MIT](LICENSE).
