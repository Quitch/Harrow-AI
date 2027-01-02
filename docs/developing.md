# Developing

Harrow is generated. The mod's data comes from `tools/build.py`, and a match runner without a game client plays it against other AIs.

## What is here

| Path | What it is |
|---|---|
| `modinfo.json`, `pa/`, `ui/` | The mod. `pa/ai_harrow/` is generated: change `tools/build.py`, not these files |
| [testing](testing.md) | How a result is judged, and every result so far |
| [lessons](lessons.md) | What the test games taught about play: units, factions, maps, and what wins |
| [originality](originality.md) | The rules for not copying, each AI file that was opened, and what watching the opponents led to |
| [documentation gaps](documentation-gaps.md) | What the Queller documentation didn't answer |
| [engine requests](engine-requests.md) | What the game's AI engine can't do yet, and what that costs Harrow |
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
| `duel.py` | A bench for units: groups that cost the same meet on open ground, and Harrow leads both. `--other` gives the second group another faction |
| `survey.py` | One version against one opponent in the twelve pairings of two different factions, on 12 maps from both seats. `--yardstick` plays the opponent against itself |
| `early.py` | Fits the chance of a win on the state at ten minutes, so that `fact.py` can judge short games |
| `collect.py` | Writes `docs/results.csv` from the results of the series that you name |

The generator is `build.py`, with one module for each kind of list: `fabbers.py`, `factories.py`, `platoons.py`, and `races.py` for the factions.

Run the tests from the repo's folder with `python -m unittest discover -s tests -t .`

To play the faction mods too, add `--factions <folder with the mods' zips>` to `setup.py`, and end an entrant's name in `@legion`, `@bugs`, or `@exiles`.

`setup.py` makes `tools/local/`, which holds copies of the game's server scripts and of the opponents. They aren't covered by this
repo's licence, so they are never committed. Set `PA_DIR` if the game isn't in Steam's default folder.

How a version gets to players is in [releasing](releasing.md).

Pull requests are limited to the repository's collaborators. Everyone else's way in is an [issue](https://github.com/Quitch/Harrow-AI/issues/new/choose).
