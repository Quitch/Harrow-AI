# Harrow AI

An original skirmish AI for Planetary Annihilation: TITANS. **Work in progress: not released yet.**

The goal is an AI that beats the game's own Absurd difficulty, and then Queller AI's Q-Uber, on every type of map. With the base game's units it does both. It was designed
from the [Queller AI documentation](https://github.com/Quitch/Queller-AI/tree/develop/docs), the game's unit specs and its own test games.
It doesn't copy AI files or values from the base game or from Queller. The project is also a test of that documentation: what was
missing or unclear is listed in [documentation gaps](docs/documentation-gaps.md).

## How it plays

It expands quickly, stays with basic factories for a long time, and attacks with massed tanks and bots. In systems with several planets
it raises a launch pad early, sends a fabber to another planet by transport, and then sends the army through teleporters. When the enemy lives
on another planet, it keeps a smaller army at home and builds up its economy, and later sends Sparks over with unit cannons and orbital lasers with Avengers.

## Where it stands

Results of version m2d, which is in this branch's `pa/`, on 30 ladder maps that it wasn't tuned on. Each type is 10 maps from both seats, and a draw counts half:

| Opponent | Land | Hybrid (land and sea) | Orbital (more than one planet) | All 60 games |
|---|---|---|---|---|
| Absurd | **100%** | **90%** | **62%** | **84%** |
| Q-Uber | **85%** | **65%** | **62%** | **71%** |

An opponent counts as beaten from 70% overall and 60% on each map type, so both are, Q-Uber by half a game. The rules and every result are in
[testing](docs/testing.md).

Next: Legion, Bugs and Exiles, each by the same path.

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
| `milestone.py` | One version against one opponent on the development maps, 48 games for each map type, or the 60 counted games that decide a level |
| `fact.py` | A factorial: up to 32 versions, with each of up to 16 changes on in half of them |
| `duel.py` | A bench for units: groups that cost the same meet on open ground, and Harrow leads both |
| `early.py` | Fits the chance of a win on the state at ten minutes, so that `fact.py` can judge short games |
| `collect.py` | Writes `docs/results.csv` from the results of the series that you name |

The generator is `build.py`, with one module for each kind of list: `fabbers.py`, `factories.py`, `platoons.py`, and `races.py` for the factions.

Run the tests from the repo's folder with `python -m unittest discover -s tests -t .`

To play the faction mods too, add `--factions <folder with the mods' zips>` to `setup.py`, and end an entrant's name in `@legion`, `@bugs`, or `@exiles`.

`setup.py` makes `tools/local/`, which holds copies of the game's server scripts and of the opponents. They aren't covered by this
repo's licence, so they are never committed. Set `PA_DIR` if the game isn't in Steam's default folder.

## Licence

[MIT](LICENSE).
