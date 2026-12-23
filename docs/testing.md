# Testing

How a Harrow result is judged, and the results so far. Newest rules win: where a rule changed, the change says when.

## What counts as beating an opponent

Harrow beats an opponent when one frozen version of it scores, over 60 games:

- 70% or more overall (42 of 60), **and**
- 60% or more on each map type (12 of 20).

The terms:

- 1v1, base-game units on both sides, the same Commander, economy 1.0, default lobby options.
- 20 Land, 20 Hybrid and 20 Orbital games: 10 maps of each type, each played from both seats.
- A game still running at 60 minutes of game time is a draw and counts half.
- The series is played once. If it fails, the result is reported, and a new series needs a changed version.
- The version is frozen and tagged before the first game. Development games never count.
- Games are played by `tools/play.py`, without a client, at 20 times normal speed. Three games in the real client follow, one for each map type.
  They check that the mod loads from the lobby and plays the same way, and they aren't counted.
- The opponents that decide it are Absurd and Queller AI's Q-Uber. Q-Gold and Q-Platinum are steps on the way.

**Changed 2026-12-23.** The first rule was 70% over 34 games, with nothing about map types. A version could pass it on Land games alone, and
series 1 did. The new rule was set before any counted game against Q-Uber.

## Maps

- Maps come from the community's seasonal 1v1 ladder. A map that featured in more seasons is preferred.
- Types: a map is **Orbital** when it has more than one body or a gas giant. Otherwise it is **Hybrid** when the ladder's Naval Aspect rating is
  5 or more, and **Land** when it is 2 or less. Hopper (4) counts as Hybrid.
- Left out: maps with neutral or hostile units already on them, because an AI can't capture neutrals (`play.py` refuses them); Mukden, whose
  second planet can't be landed on; and Headwind and Steps, where an AI's start point can be too far from metal in build 124757.
- `tools/pools.json` holds the pools. `dev` (Land 8, Hybrid 6, Orbital 6) is for development. `ladder4` (Land 10, Hybrid 4, Orbital 3) is for counted
  series and is never tuned on. It needs more Hybrid and Orbital maps before the next one.

## The runner

`tools/play.py` runs `server.exe --headless` with the AI code, options and personalities of a real match. At 20x, Q-Uber beat Absurd 15-2 over
17 maps (88%). The ratings from an earlier tournament in real clients predict 87%.

Don't run it unthrottled (`--speed 0`). In the one mirror match checked, the simulation outran the AI: 4 and 5 units after a minute, against 8 and 8
at speeds 3, 10 and 20. That is one game on one map, so treat it as provisional.

## Counted series

| # | Tag | Opponent | Result |
|---|---|---|---|
| 1 | `absurd-1` | Absurd | 24-10 over 34 games (70.6%). Land 19-1, Hybrid 3-5, Orbital 2-4. It met the rule of the time at the exact minimum. **It doesn't meet the present rule** |

Harrow was 11-6 from the first seat and 13-4 from the second. What this series showed map by map isn't used for tuning.

Client check for series 1 (not counted): The Marne won twice, Riddler and Aquilaris lost. The headless games on Riddler and Aquilaris were 4-0, so
these losses add to the doubt about Harrow on Hybrid and Orbital maps.

The version is the tree with the SHA-256 `dcc05daf1a97321c4a4f559c3e9413d32999808f3313b287bb917daf7601c2f9`, taken over the generated folder
(`personality.json` and `pa/`) with `find . -type f | LC_ALL=C sort | xargs -d '\n' sha256sum | sha256sum`.

## Development results

On the `dev` maps, with a draw at 40 minutes. A percentage counts a draw as half a win. [results.csv](results.csv) has one row for each game,
and `tools/collect.py` writes it.

Series v1 to v5 stopped each game after 15 to 17 minutes, so their draws are unfinished games. Those versions were compared by army and economy instead.

| Series | Opponent | Games | What was tested | Result |
|---|---|---|---|---|
| bank1 | Absurd | 20 | `absurd-1` | 17-3 |
| rungs | Q-Gold | 20 | `absurd-1`, one seat | 13-6-1. Land 7-1, Hybrid 2-4, Orbital 4-1-1 |
| rungs | Q-Platinum | 20 | `absurd-1`, one seat | 8-12. Land 5-3, Hybrid 2-4, Orbital 1-5 |
| u1 | Q-Uber | 20 | an early version | 1-16-3 |
| v1 to v5 | Q-Uber | - | single settings, one at a time | no setting helped by itself |
| p2 | Q-Platinum | 4 x 20 | earlier advanced factory; economy that follows the army ratio | 40%, 52%, 30%, 40%. The army ratio rule doesn't help |
| p3 | Q-Platinum | 2 x 40 | late-game outlets, orbital defence, ships when ahead on land | 45%, 46%. Both had a fault that stopped the Commander's advanced extractors |
| p4 | Q-Platinum | 2 x 40 | the same without the fault; with and without an early launch pad | without: 50% (Land 12/16, Hybrid 1/12, Orbital 7/12). With: 45% (12/16, 4/12, 2/12) |
| p5 | Q-Platinum | 4 x 40 | the p4 version plus nuclear launchers when metal is spare, and: more small raids; a leaner build (fewer early fabbers and towers); both; smaller attack groups | 25%, 36%, 24%, 46%. More raids are worse, and nothing beats p4's 50% |
| p6 | Q-Platinum | 4 x 40 | p4 a, and: inner bases first; earlier ships and fewer air fabbers; both and more land fabbers; a 45 s wait before each new base | 26%, 48%, 16%, 4%. Anything that slows expansion loses games |

What p4 showed:

- **Hybrid:** Harrow's basic extractors stop at 13 to 14 from 8 minutes, while Q-Platinum's go from 14 to 24.
- **All maps:** by 15 minutes Harrow has lost 14 to 19 fabbers, against 4 to 7. Total metal lost is about the same on both sides.
- **Islands:** Harrow's first naval factories make only ship fabbers until about 200 s.

The first explanation for the fabber losses was that a fabber takes the nearest base first and ten can go out at once, so lone fabbers return to a
raided base. **p6 refuted it:** filling inner bases first, with at most four extractor builds at once, saved no fabbers and lost games.

p5 didn't change the fabber losses: 11 to 18 in 15 minutes in every version, against 2 to 6 for Q-Platinum.

What each side spends by 8 minutes in p4 a (`tools/share.py`), in thousands of metal:

| Maps | Side | Total | Army | Advanced extractors | Defences | Air fabbers | Power |
|---|---|---|---|---|---|---|---|
| Hybrid | Harrow | 34.4 | 14.5 | 1.7 | 1.7 | 1.4 | 4.8 |
| Hybrid | Q-Platinum | 35.2 | 18.3 | 3.2 | 0.3 | 0.4 | 3.9 |
| Land | Harrow | 39.5 | 14.9 | 1.9 | 1.9 | 0.9 | 5.1 |
| Land | Q-Platinum | 33.5 | 16.7 | 4.0 | 0.1 | 0.3 | 3.2 |

## Settings of the recent versions

These are the arguments for `tools/build.py`. Anything not named keeps its default, and the defaults are `absurd-1`.

- **p4 a, the best so far against Q-Platinum:** `deep_rule=4 vfab=2 grid=2 umb=0.8 anti=1 sky=24 sink=2 late_cap=45 late=4 away=1 cross2=2 swim=2 sea_n=2 wet=1`
- **p4 b:** p4 a and `pad_mex=16 pad_fac=5 cannon=1 recon=2 sea2=1 sea_fab=4`
- **p5:** p4 a and `float_silo=2`, and then:
  - `c`, more small raids: `sortie=4`
  - `e`, leaner build: `fab_early=5 fab_max=8 air_fab=2 tower=0.08 pw_mex=0.45`
  - `es`: both
  - `d`, smaller attack groups: `att_min=7 att_mid=18 att_big=40`
- **p6:** p4 a, and then:
  - `s`, inner bases first: `mine_sort=FromMainBase mine_n=4`
  - `w`, earlier ships and fewer air fabbers: `sea_open=3 shore=6 dive=4 wet_fab=3`
  - `sw`: both, and `land_fab=7`
  - `x`, slower new bases: `exp_delay=45`
