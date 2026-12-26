# Harrow AI

An original skirmish AI for Planetary Annihilation: TITANS, built to beat the game's own Absurd difficulty and then Queller AI's Q-Uber on every type of map.

## Playing against it

1. Get the mod from Community Mods in the game. Or take the zip from the [latest release](https://github.com/Quitch/Harrow-AI/releases/latest) and unpack it into
   `server_mods/com.pa.quitch.harrow/` in your Planetary Annihilation data folder.
2. Host a game, add an AI, and pick **Harrow** in its list of personalities.

Harrow plays MLA armies only so far. It doesn't know the units of Legion, Bugs, or Exiles yet. It needs TITANS, and it doesn't change Galactic War or any other AI.

## How it plays

It expands quickly, stays with basic factories for a long time, and attacks with massed tanks and bots. In systems with several planets
it raises a launch pad early, sends a fabber to another planet by transport, and then sends the army through teleporters. When the enemy lives
on another planet, it keeps a smaller army at home and builds up its economy, and later sends Sparks over with unit cannons and orbital lasers with Avengers.

## How strong it is

Results of version 1.0.0 on 30 ladder maps that were kept apart from the maps it was tuned on, though earlier versions had played them too. Each type is 10 maps from both seats, and a draw counts half:

| Opponent | Land | Hybrid (land and sea) | Orbital (more than one planet) | All 60 games |
|---|---|---|---|---|
| Absurd | **100%** | **90%** | **62%** | **84%** |
| Q-Uber | **85%** | **65%** | **62%** | **71%** |

The rules and every result are in [testing](https://github.com/Quitch/Harrow-AI/blob/develop/docs/testing.md).

## Where it comes from

It was designed from the [Queller AI documentation](https://github.com/Quitch/Queller-AI/tree/develop/docs), the game's unit specs, and its own test games.
It doesn't copy AI files or values from the base game or from Queller: see [originality](https://github.com/Quitch/Harrow-AI/blob/develop/docs/originality.md).

To change it, or to run its test matches, start with [developing](https://github.com/Quitch/Harrow-AI/blob/develop/docs/developing.md). What changed in each version is in the
[changelog](CHANGELOG.md).

## Licence

[MIT](LICENSE).
