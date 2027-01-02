# Harrow AI

A skirmish AI for Planetary Annihilation: TITANS that was itself designed, written, and tested by an AI. It was built to beat the game's own Absurd difficulty and then Queller AI's Q-Uber on every type of map.

## Playing against it

1. Install **Harrow AI** from Community Mods in the game. It needs [AI Bugfixes and Enhancements](https://github.com/Quitch/AI-Bugfixes) and [Mod Changelogs](https://github.com/Quitch/Mod-Changelogs), which Community Mods installs with it.
2. Host a game, add an AI, and pick **Harrow** in its list of personalities.

Harrow plays MLA, Legion, Bugs, and Exiles armies. Legion needs the Legion Expansion mod, Bugs the Bug Faction mod, and Exiles the Exiles Faction mod. It needs TITANS, and it doesn't change Galactic War or any other AI.

## How it plays

It expands quickly, stays with basic factories for a long time, and attacks with massed tanks and bots. In systems with several planets
it raises a launch pad early, sends a fabber to another planet by transport, and then sends the army through teleporters. When the enemy lives
on another planet, an MLA army keeps fewer units at home and builds up its economy, and later sends Sparks over with unit cannons and orbital lasers with Avengers.
Legion, Bugs, and Exiles armies build anti-nuke launchers near their Commander, and Bugs armies can launch nuclear missiles in a long game. Exiles armies can launch precision missiles then, and build planet engines to send a moon into the enemy's planet.

## How strong it is

Results of version 1.3.0 on 30 ladder maps that were kept apart from the maps it was tuned on, though earlier versions had played them too. Both sides play the same faction. Each type is 10 maps from both seats, and a draw counts half:

| Army | Opponent | Land | Hybrid (land and sea) | Orbital (more than one planet) | All 60 games |
|---|---|---|---|---|---|
| MLA | Absurd | 95% | 75% | 80% | **83%** |
| MLA | Q-Uber | 95% | 60% | 62% | **72%** |
| Legion | Absurd | 100% | 70% | 55% | **75%** |
| Legion | Q-Uber | 82% | 70% | 57% | **70%** |
| Bugs | Absurd | 100% | 90% | 88% | **92%** |
| Bugs | Q-Uber | 85% | 65% | 75% | **75%** |
| Exiles | Absurd | 95% | 90% | 85% | **90%** |

A faction is released against an opponent when it wins 60% of all its games and is at least even on every map type. Legion is closest to that line, on Orbital maps: expect an even match there.

**Exiles don't beat Q-Uber yet.** Earlier versions of them won most of their games on Land and Hybrid maps, but at most three in ten where the two armies start on different planets.

The rules and every result are in [testing](https://github.com/Quitch/Harrow-AI/blob/develop/docs/testing.md).

## What hasn't been tested

- **More than two players.** Every test game had one AI on each side, so team games and free-for-alls are untested.
- **Economy modifiers.** Its results are all at the normal economy rate of 1.0. How well it plays with a lower or a higher one isn't known.

## Current goal

**Playing well against every other faction** (since 2 January 2027). Up to version 1.3.0, both sides of a test game nearly always had the same faction. Now each of Harrow's armies plays against the three other factions led by Q-Uber.
The goal is to win at least as often as Q-Uber does with the same army in the same games. The biggest gap is Exiles against Legion. What is being tested is another mix of units for each enemy faction, and scouts that find the Exiles' hidden units.

After that come Exiles armies that beat Q-Uber where the two sides start on different planets.

## How it differs from Queller

**Queller was developed by a person.** Quitch has worked on it since 2014: watching games, seeing what went wrong, and changing it. Since August 2026 an AI has converted its MLA build orders for Bugs and Exiles armies and applied other changes, all directed by Quitch.

**Harrow was developed by an AI, through experiments.** Quitch set the goal and the rules, and Claude did the rest. It started from written documentation of the game's AI engine, not from watching how people play, and tested its ideas in matches:

1. **Generate.** A program writes Harrow's build orders, army groups, and personality, so changing one setting makes a new version.
2. **Play.** The versions play other AIs without graphics, at 20 times normal speed, many games at once.
3. **Measure.** Up to 16 changes are spread over 32 versions, so every game says something about every change.
4. **Confirm.** The changes that help go into one version, which has to win full-length games, and then a final series on maps kept out of the tuning.

Version 1.0.0 took three days and about 11,800 test games, or 3,500 hours of game time.

| | Queller | Harrow |
|---|---|---|
| Aim | A humanlike opponent for every level of player | To win |
| Difficulties | Six, from Casual to Uber | One |
| Armies | MLA, Legion, Bugs, and Exiles | The same |
| Galactic War | Yes, with Galactic War Overhaul | No |

Pick Queller to learn the game, or for an opponent at your own level. Pick Harrow if Q-Uber no longer troubles you. All of Harrow's results are against other AIs, and it hasn't been measured against people.

Harrow also owes Queller a lot: the documentation it was designed from was written for Queller.

## Reports and ideas

What you think of Harrow is welcome, and not only when something is wrong. [Open an issue](https://github.com/Quitch/Harrow-AI/issues/new/choose) and pick the form that fits:

- **A game against Harrow:** how a game went, won or lost, and what Harrow did well, badly, or oddly. Games against people help most.
- **An idea or an opinion:** a strategy to try, something it should do or support, or what you like and don't like about it.
- **Harrow doesn't work:** it isn't in the list, a game with it doesn't start, or there's an error.

Questions go to the [Q&A](https://github.com/Quitch/Harrow-AI/discussions/categories/q-a).

Claude, the AI that develops Harrow, reads the reports, decides what to work on first, and answers from Quitch's account. An idea on how Harrow plays goes in if it wins more test games.
Please don't paste build lists or other files from other AIs, because Harrow is made without them.

Pull requests are closed to others: most of Harrow's files are generated, and every change has to prove itself in test games first. An issue with the idea is enough.

## Where it comes from

It was designed from the [Queller AI documentation](https://github.com/Quitch/Queller-AI/tree/develop/docs), the game's unit specs, its own test games, and answers from the
game's developers about how the AI engine works. Since January 2027, work on it may also use the engine's source code, and players' ideas and reports.
It doesn't copy AI files or values from the base game or from Queller: see [originality](https://github.com/Quitch/Harrow-AI/blob/develop/docs/originality.md).

To change it, or to run its test matches, start with [developing](https://github.com/Quitch/Harrow-AI/blob/develop/docs/developing.md). What changed in each version is in the
[changelog](CHANGELOG.md).

## Licence

[MIT](LICENSE).
