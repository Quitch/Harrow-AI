# Testing

How a Harrow result is judged, and the results so far. Newest rules win: where a rule changed, the change says when.

## What counts as beating an opponent

**Set on 2027-01-01, from a proposal by the maintainer.** Harrow has eight targets: each of its four factions against Absurd, and against Queller AI's Q-Uber. Each target is measured on its own, both sides play the same faction, and reaching a step of one target is enough for a release.

| Step | Overall | Each map type | Games |
| --- | --- | --- | --- |
| 1 | 60% | 50% | 60 |
| 2 | 68% | 58% | 240 |
| 3 | 76% | 66% | 240 |
| 4 | 84% | 74% | 240 |
| 5 | 92% | 82% | 240 |

- **The bar rises for that target only.** A faction that holds step 1 against Absurd needs step 2 for its next release against Absurd. What it needs against Q-Uber doesn't change. After step 5 a target is only held.
- **Step 1 on a map type means "at least as good as the opponent".**
- **Why a map type asks for 10 points less.** An AI that really wins 72% on every map type passes step 2 nine times in ten. If each type had to reach 68% too, it would pass only every other time.
- **Why step 1 can do with 60 games and the others can't.** An AI that is only even with its opponent passes step 1 about one time in 17, and one that really wins 70% passes nine times in ten. From step 2 on the question is whether it's 8 points better, and 60 games have an error of about six.

The terms:

- 1v1, the same Commander, economy 1.0, default lobby options, and Absurd with AI Bugfixes, which Harrow requires.
- A third of the games on each map type: 10 maps of each type, from both seats. From step 2 on every map is played four times from each seat.
- A game still running at 60 minutes of game time is a draw and counts half.
- The step is named before the first game, and the version is frozen and tagged. Development games never count. A version that has passed step 1 may play on for a higher step, and its 60 games count there as long as nothing else has changed: the game's build, the faction's mod, the opponent, and AI Bugfixes. The tool checks the build: it refuses to go on with another one, and gives no verdict on games of two.
- A series is played once. If it fails, the result is reported, and a new series needs a changed version.
- A game that reaches the runner's limit of real time has no result, and is played again.
- Games are played by `tools/milestone.py --counted --step N`, without a client, at 20 times normal speed. Three games in the real client follow, one for each map type. They check that the mod loads from the lobby and plays the same way, and they aren't counted.

**Q-Platinum is an optional step on the way to Q-Uber,** for a faction that has passed Absurd and is stuck below Q-Uber: step 1, once, without a rising bar. Q-Gold isn't used. One early version for the base game's units played all three: 71% against Absurd, 68% against Q-Gold, and 40% against Q-Platinum, in 20 to 34 games each.

**Where the targets stand** (release 1.3.0, version `lbe1`, 60 games each on build 124763). In brackets is release 1.2.0 on build 124761:

| Faction | Absurd | Q-Uber |
| --- | --- | --- |
| MLA | 83%, weakest type 75%: step 4 (86%) | 72%, weakest type 60%: step 2 (72%) |
| Legion | 75%, weakest type 55%: step 1 (72%) | 70%, weakest type 57%: step 1 (73%) |
| Bugs | 92%, weakest type 88%: step 4 (87%) | 75%, weakest type 65%: step 3 (78%) |
| Exiles | 90%, weakest type 85%: step 1 | not passed yet |

Those above step 1 come from 60 games and not from 240, so they can be too high by luck. They have now held in two lots of 60 games, each on a build of its own.

### The re-check

A target's step has to be confirmed when something that it depends on has changed: the game's build, the faction's mod, the opponent, AI Bugfixes, or Harrow's own entries for that faction. Without that, a change that helps against one opponent could cost the other target and nobody would see it.

- **When:** before the faction's next release, and not after every change.
- **How:** 60 games on the `accept` maps, with `tools/milestone.py --recheck <label> --step N`. The step holds if the score reaches what the step asks for, less one standard error, overall and for each map type.
- **If it fails,** the target falls back to the highest step that the same games still reach, by the same rule. That can be none. The other targets keep their steps.
- **If Harrow's own change is what made it fail,** the release waits, because the cause is in the change.

The standard error is the part of a result that is luck. It's measured from games that the same version played more than once on the same map from the same seat:

| Opponent | One game lies from its mean by | 60 games | 20 games of one type |
| --- | --- | --- | --- |
| Absurd (88 maps and seats) | 0.31 | 4.0 points | 6.9 points |
| Q-Uber (772 maps and seats, no Land) | 0.41 | 5.3 points | 9.2 points |

Between two equal AIs that only ever win or lose by luck it would be 0.5. So against Q-Uber most of a result is still luck, and a fabber that gets stuck on its way to another planet can decide a game. As such faults are fixed, results should repeat more often, the error falls, and the re-check gets stricter by itself. These figures are worked out again when a new build has enough repeated games.

**The rules before this one.** Up to 2026-12-23 it was 70% over 34 games, and then 70% of 60 games with 60% on each map type, for both opponents together and with one version. Improvement releases were to come after every faction had passed, with 240 games against Q-Uber for the new version and for the previous release. That let one weak pair of faction and opponent hold back everything else. For a few hours on 2026-12-26 the goals were to rise by five points with each release, and that was dropped because 60 games can't tell such steps apart. 240 games can tell steps of eight.

## Improvements

- **What a round works on.** The target that is closest to a release, or the weakest map type of one.
- **Changes are chosen by A/B series,** and the games that chose a change never count.

**Cross-faction play** (set on 2026-12-26). From the round after a faction's first release on, its release cycle includes games against the other factions, and the changes that they call for:

1. A survey: all 12 pairings of two different factions, Harrow against Q-Uber.
2. The yardstick for a pairing is what Q-Uber gets with the same faction against the same opponent, because the factions aren't equally strong.
3. For each pairing where Harrow falls short, the cause is looked for in the games and in the unit specs: anything that one faction has and the other has no answer to by default. One example is the Exiles' Gremlin (`stalker.json`),
   which only units with mine vision see. The base game has some, such as the Skitter, and Harrow builds none of them. The search isn't limited to that kind of case.
4. An answer that is only for one enemy faction can wait until a unit of that faction has been seen (`HaveSeenEnemyUnits` with the faction's marker type).

**The first survey, written before its first game** (2027-01-02). All four factions have had their first release, so it's due: `tools/survey.py v/lbe1`, build 124763, against Queller v5.30.2.

- **Games:** 12 development maps from both seats, up to 60 minutes, a draw after that: Canyon, Castle, Haze, and Rotunda (Land), Fractured Islands, Shard, Riptide, and Skaro (Hybrid), Hemlock and Basilica (Orbital, shared starts), and Pax and Monday Night (Orbital, separate starts). That's 24 games for each of the 12 pairings, and 24 for each of the six pairs of factions with Q-Uber on both sides, which are the yardstick for both directions. 432 games in all.
- **Read:** Harrow's score less the yardstick. One pairing's difference has a standard error of about 14 points, so 24 games only find big holes. With equal factions Harrow is 20 to 25 points above the even score.
- **Second look:** every pairing with a difference below 10 points is played once more (`--rounds 2`, its yardstick too).
- **Worked on:** the pairings whose difference over 48 games is below zero, and if there are none, the two lowest. Legion and the Exiles are already weak against Q-Uber's same faction where the starting planets are separate. So a low score of theirs on those maps is first compared with that one.

**What the survey shows of the Exiles' Gremlin, and series me1** (written on 2027-01-02, before me1's first game). After the survey's first 23 games of each pairing, against Q-Uber's Exiles:

| Harrow's faction | Games with six Gremlins or more: won | Games without one: won | Metal in Gremlins by 1,000 s | Share of it that Harrow destroyed | Share that Q-Uber destroyed with the same faction |
|---|---|---|---|---|---|
| Base game | 2 of 14 | 6 of 8 | 5,957 | 15% | 21% |
| Legion | 0 of 15 | 3 of 6 | 7,130 | 5% | 18% |
| Bugs | 3 of 13 | 7 of 7 | | | |

The first Gremlin is there at 750 to 870 s (median of the games that have one or not). Longer games have more of them, so a part of this is only that long games are lost more often. But no other unit of an opponent lives so well against Harrow.
At 600 s the same army, income, and number of fabbers promise Legion 46% against the Exiles, and it scored 17%. For the base game it's 50% and 32%. In the pairings without the Exiles the difference is between +13 and -10 points.

`mine_eyes=0.08` is an answer that waits for the Exiles: once one of their mobile units has been seen and 14 extractors stand, land scouts are kept up to 8% of the land army, at least four. Two of them scout alone, and the others go with the attack groups.
All of them have mine vision: the Skitter within 200, Legion's Investigator within 150, and the Bugs' Runner within 160. The Exiles have their Meerkats, so it's off for them. Against the other factions nothing changes.

- **`me1`** is `p3` with `mine_eyes=0.08 exiles.mine_eyes=0`. It plays the survey's games of the base game, Legion, and the Bugs against Q-Uber's Exiles, 12 maps from both seats, twice: 144 games. `p3` plays the same ones.
- **Goes in** when the three pairings together are 2 standard errors above `p3` (one is about 6 points), and none of them is more than one below it.
- **Also read:** the share of the Gremlins that is destroyed.

**An army for each enemy faction, and series cf1** (written on 2027-01-02, before its first game). Until now a faction's army was the same against every enemy, and it was chosen in games against its own faction. `tools/duel.py --other` lets groups of two factions that cost the same meet,
so the mixes met the army that Q-Uber has at 700 s in the survey. 4,000 metal on each side, 10 fights for each row, and the figure is the share of the metal that is left, from +1 (ours) to -1 (theirs):

| Exiles' army | Against Legion | Against the Bugs | Against the base game |
|---|---|---|---|
| Now: Bolts, Cans, Meerkats, Tins, and a few Hunters | +0.33 | +0.03 | -0.49 |
| Bolts only | +0.68 | +0.20 | +0.02 |
| 80% Bolts, 20% Cans | +0.58 | +0.20 | -0.33 |
| 80% Bolts, 20% Tins | +0.52 | +0.15 | +0.02 |
| 60% Bolts, 40% Cans | +0.44 | +0.12 | -0.26 |

The Meerkat is there to see mines, and only the Exiles have mines. The same bench for the others, without a change for now: Legion's army beat each of its units alone against all three enemies. The base game's was as good as any mix, except against Legion, where 70% Ants and 30% Drifters got +0.49 and the army of now +0.27.
The Bugs did better with Belchers and Needlers only, by 0.1 to 0.35. Neither is among the survey's weak pairings.

- **`cf1`** is `p3` with other armies for the Exiles, from the moment that they have seen a unit of the enemy faction: no Meerkats and one bot factory for five tank factories (`exiles.v_<enemy>.heavy=0.2`, 0.55 otherwise), whose bots are Tins against the base game and Cans against Legion and the Bugs. Against other Exiles nothing changes.
- It plays the survey's games of the Exiles against Q-Uber's Legion, Bugs, and base game, 12 maps from both seats, twice: 144 games. `p3` plays the same ones.
- **Goes in** when the three pairings together are 1 standard error above `p3` (about 6 points), and none of them is more than one below it. One is enough here because the bench already tells the armies apart.

**The first report from a game against a person** ([#49](https://github.com/Quitch/Harrow-AI/issues/49), 2027-01-02). A strong ladder player beat version 1.2.0 on The Marne, MLA against MLA, with Harrow at an economy rate of 1.6. Five points: a third of its economy unspent, nothing advanced, nearly the whole army on one path and weak raids,
too little anti-air for the player's Bumblebees, and anti-air towers in the base too early. First looks, before any change, on The Marne and five Land maps from both seats, 12 games each:

- `i49-bomb`: `p3` against `bomb`, which is `p3` with `air_more=0.7 air_mex=2` and early bombers in groups (`sting=30 sting_n=6`). It was meant to mass bombers, and didn't: it kept one air factory, as `p3` does. On land the entry for more air factories (priority 815) never got its turn,
  because the entries for land factories (868) want the same room at all times. So `p3`'s 5 wins of 12 say nothing about bombers, and earlier series that changed `air_more` on land tested next to nothing.
- `i49-rain1`: the same look with `rain1`, `p3` with `air_more=0.6 air_more_pri=870 rain=12`. The new option `air_more_pri` puts air factories ahead of land factories. Stopped after five games (`p3` won three), because it had two air factories, as `p3` has. The entry asks for room, fewer than 0.3 factories for each extractor,
  and there is never any: banked metal buys factories up to 0.6 from the first minutes on, and that entry only knows land factories. So `fac_per_mex` and `air_more` both do next to nothing on land.
- `i49-rain2`: the same look with `rain2`, which is `rain1` with `air_bank=1`, so that banked metal buys air factories too. `p3` should win clearly. If it doesn't, the answer to bombers needs work, and `rain2` is the opponent to work with.
  **`p3` won four of twelve.** So the report is right about aircraft too. At 960 and 1,080 s `rain2` had six air factories, and `p3` two or three. It had 10 and 19 bombers and 11 and 15 fighters, against 3 of each. Part of it is that `rain2` has a use for metal that `p3` leaves in the store (below).
- `i49-eco16` and `i49-eco10`: `p3` against Q-Uber with both at a rate of 1.6 and of 1.0, for 1,500 s. What is read is the metal that its extractors gave and the share of it that became units.

**At a rate of 1.6 the report is right.** After ten games Harrow had turned 83% of the metal into units at 300 s, 71% at 600, 62% at 900, and 59% at 1,080, and Q-Uber 82%, 93%, 81%, and 83%. Harrow had no advanced unit before 1,080 s, when Q-Uber had 135.
Both follow from counting extractors. An extractor gives 11 metal a second there, not seven, but still brings 0.3 factories, or 0.6 with metal in store, and with one planet the count stops at 16. The first advanced factory waits for 40 extractors.

**Series fl** tests an answer that doesn't name a rate: when the store is half full and the income is more than 1.1 times what every factory and fabber could use at once (`PotentialMetalEfficiency`), more factories come, however few extractors there are. `fl1` is `p3` with `flood=0.5`.
`fl2` also starts the first advanced factory then, from ten basic ones on (`flood_adv=10`). Both play `p3` on the six maps above from both seats, twice, to 2,400 s: 24 games each at 1.6.

- The one with the higher score goes on if it has 55% or more, and if it turns at least ten points more of its metal into units at 900 s than `p3` does. It then plays 24 more at 1.6 and 48 at 1.0.
- **Goes in** with 60% or more over its 48 games at 1.6, and 45% or more over the 48 at 1.0, where the new entries should hardly ever act.

Series fl was stopped after six games (`p3` won five). The new versions had as many factories as `p3`, 16 and 17 at 480 s, so they tested nothing: every factory and fabber at full work would use about what comes in. But they don't work all the time.

**Where the metal stays** (probe entries for Harrow's own stores, `probe=2`; `p3` against Q-Uber on the same maps; the share of checks with the store more than 95% full and, for comparison, with more than half of the energy store):

| Seconds | 300 | 420 | 540 | 600 | 660 | 720 | 780 | 840 | 900 | 960 |
|---|---|---|---|---|---|---|---|---|---|---|
| Metal, rate 1.6 | 34 | 71 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 94 |
| Energy, rate 1.6 | 94 | 100 | 100 | 100 | 100 | 100 | 100 | 90 | 83 | 91 |
| Metal, rate 1.0 | 0 | 2 | 21 | 36 | 48 | 47 | 37 | 60 | 68 | 77 |
| Energy, rate 1.0 | 70 | 78 | 93 | 87 | 88 | 80 | 82 | 86 | 100 | 100 |

So power isn't what is short. And the metal runs over **at the normal rate too**, only later: about half of the time from 11 minutes on, and two thirds from 14. Six games for each rate, none of them lost.

**Series fd1 and fd2** ask what to spend it on. The trigger is now a store more than 90% full, with energy in store (`flood=0.9`). Four changes, each on in half of eight versions, against Q-Uber on the eight Land maps of the development pool:

| Change | Settings |
|---|---|
| `works`: three more basic factories at a time, up to 45 | `flood_n=3` |
| `adv`: the first advanced factory, from eight basic ones on | `flood_adv=8` |
| `hands`: up to 16 land fabbers, in place of eight | `flood_fab=16` |
| `air`: banked metal buys air factories too, up to a third of all factories | `air_bank=1 air_more_pri=870` |

fd1 plays at a rate of 1.0, every version on every map from both seats: 128 games. fd2 plays at 1.6, 64 games. Both stop at 2,400 s, or when one side is worth twice the other for two minutes. The lead is read at 900, 1,080, and 1,260 s, because the store is full only from about 660 s on.

- A change goes on if its effect on the score and on the lead is above zero with both series together, and one of the two by 1.5 standard errors or more.
- What goes on is put together in one version. **It goes in** if it has more points than `p3` over 96 whole games each against Q-Uber at 1.0 (Land, Hybrid, and Orbital alike), and isn't more than one standard error behind on any map type.

**Result** (128 games of fd1, 64 of fd2; the lead in natural logarithms of the standing metal):

| Change | Score at 1.0 | Lead at 1.0 | Score at 1.6 | Lead at 1.6 |
|---|---|---|---|---|
| `works` | +4% ±8 | +0.01 ±0.17 | **+23% ±11** | **+0.63 ±0.26** |
| `adv` | -18% ±8 | -0.35 ±0.17 | -36% ±10 | -0.80 ±0.25 |
| `hands` | -9% ±8 | -0.13 ±0.17 | +5% ±11 | +0.32 ±0.27 |
| `air` | -21% ±8 | -0.40 ±0.16 | -5% ±11 | -0.01 ±0.27 |

- **Only `works` goes on.** With it Harrow has 25 factories at 780 s at 1.6, in place of 17, and turns 86% of its metal into units by 900 s, in place of 73%.
- **An early advanced factory costs games even when the metal for it lies around,** and most of all at 1.6. So a player who sees no advanced units from Harrow sees a choice that has won its games, not an oversight. Whether the advanced factory should come once there are many basic ones is open.
- At 1.0 there is little to win on Land: the version without any of the four, which is `p3`, won 15 of its 16 games. `i49-eco10` says the same, 10 of 12. At 1.6 `p3` has 10 of 20 in both series together.

**Series fw** (written before its first game, and it replaces the last rule above, which asked for more points at a rate where the change has no work to do). `fw1` is `p3` with `flood=0.9`, as tested. `fw2` also has `flood_eff=0.9`: the income has to be 0.9 times what every factory and fabber at full work would use.
By unit counts that is so from about 500 s on at 1.6, and hardly ever at 1.0. Both and `p3` play Q-Uber at 1.6 on the eight Land and eight Hybrid development maps from both seats, 32 games each.

- The one with more points goes on, if it is at least 1.5 standard errors (about 17 points) above `p3`. Within one game of each other, `fw2` goes on, because it changes less at 1.0.
- **It goes in** if it then isn't more than one standard error behind `p3` over 96 whole games each against Q-Uber at 1.0, 32 for each map type, and not more than one behind on any type.

**Series an1: an answer to bombers** (written before its first game). Every version plays `rain2` at 1.0 on the eight Land maps, 64 games to 2,400 s. The engine sends free fighters against aircraft at a base, and gives free anti-air vehicles no order, so two of the four changes are about fighters.
The tests on enemy aircraft divide their health by the damage a second of Harrow's anti-air. Harrow's limit of 4 was never reached before a game was lost: the median was 0.2 to 0.7 against Q-Uber, and 0.4 to 4 against `rain2`.

| Change | Settings |
|---|---|
| `answer`: up to three air factories while that ratio is above 0.8 | `air_answer=3 air_answer_r=0.8` |
| `sky`: fighters before anything else, and more anti-air vehicles, from a ratio of 1 on, and still more from 2.5 on | `aa_ratio=1 aa_panic=2.5` |
| `kites`: up to 16 fighters once enemy aircraft have been seen, in place of eight | `duel_n=16` |
| `flak`: twice as many anti-air towers | `flak=0.2` |

- A change goes on if its effect on the score and the lead is above zero, and one of the two by 1.5 standard errors or more. What goes on then plays Q-Uber at 1.0 beside `p3` under the same rule as series fw: not more than one standard error behind.

## Later: other economy rates, and more than two players

Suggested by Quitch on 2026-12-28, for when every faction has passed and the big gains are made. Until then the readme says that neither has been tested.

- **Economy rates** ([#25](https://github.com/Quitch/Harrow-AI/issues/25)). Every counted game is at a rate of 1.0. Queller's readme goes up to 1.6, as a challenge for top players, and Galactic War Overhaul gives AIs about 0.3 to 10.
  Harrow mostly counts extractors, not income, to decide how many factories and power plants it needs and when to go for advanced ones. So at other rates those numbers may be wrong, in both directions.
- **Free-for-alls** ([#26](https://github.com/Quitch/Harrow-AI/issues/26)). The pools here were chosen for 1v1, so the maps have to be picked by how many players they are made for, and `tools/play.py` needs more than two armies and a score for them. The question is whether Harrow has to behave differently with several enemies.

## Milestones

A pull request into `develop` is raised each time a faction first does one of these against Absurd or Q-Uber:

- **Map type:** scores 60% or more on one map type, over 48 games on the development maps of that type, from both seats: 24 Land maps once,
  12 Hybrid maps twice, and 8 Orbital maps three times (`tools/milestone.py`).
- **Step:** passes a step by the whole rule above. Only this counts as beating the opponent.

One version carries each pull request.
A type's milestone uses the development maps because the `accept` maps are only unseen once. A version that is really even with its opponent
would still reach 60% about one time in ten.

## Maps

- Maps come from the community's seasonal 1v1 ladder. A map that featured in more seasons is preferred.
- Types: a map is **Orbital** when it has more than one body or a gas giant. Otherwise it is **Hybrid** when the ladder's Naval Aspect rating is
  4 (the sheet's "Land Focus Hybrid") or more, and **Land** when it is 2 or less. Two maps rated 3 ("Important"), Canals and Angel's Causeway,
  count as Hybrid to reach ten.
- Left out: maps with neutral or hostile units already on them, because an AI can't capture neutrals (`play.py` refuses them); Mukden, whose
  second planet can't be landed on; and Headwind and Steps, where an AI's start point can be too far from metal in build 124757.
- **Changed 2026-12-24:** two seasons are enough. That adds 40 Land maps, and 4 rated 3 that join the Hybrid development maps. It adds no Orbital
  map: all 15 usable ones with two or more seasons were in a pool already. Three `accept` maps have one season: Basin, Clutch, and Current.
- `tools/pools.json` holds the pools. `dev` (Land 8, Hybrid 6, Orbital 6) is for development. `accept` (10 of each) is for counted series and is
  never tuned on. The series before 2026-12-24 used `ladder4`, whose 17 maps are all in `accept`.
  `land_reserve` holds 24 Land maps that nothing uses yet, for a second counted series.
- **Added 2026-12-25:** `space2`, eight Orbital maps that come with the game and aren't on the ladder's list: Annihilator System, Styx, Zaphod System, Gaf System,
  Monday Night System, Pax, Piratical System, and Demon's Den System. They were picked by their structure only (several bodies, and more than one with starting areas), because the
  ladder has no Orbital maps left. They are for development, and never for a milestone or a counted series.

## Game builds

`docs/results.csv` names the game build of every game. Up to 2026-12-25 that was 124757, and from 2026-12-26 until 14:00 UTC on 2026-12-28 it was 124758. Until 23:00 UTC on 2026-12-31 it was 124761, and since then it has been 124763. All of them come from Steam's `labs` branch.

**Build 124762** came out on 2026-12-30 while series shb was running, and the counts stay on 124761, from a copy of it. No file in an AI folder differs between the two. The server program and the scripts for the end of a battle do, so a version plays a short check on the newer build before its release.
In shb the 13 games that ended before the update stand. Eight others were under way or ended within a minute of it. They were set aside and played again. The time of the update decided which, not the score: two of the eight had ended, one won and one lost.

**Build 124763 needs a new baseline.** It came out on 2026-12-31 while series gt1 and sc2 were running. By the developers' notes it changes how units aim, so results from it can't be compared directly with earlier ones. This is how it's brought in, written before any result of the two series was read:

- gt1 and sc2 end on the copy of 124761. Their versions are compared with each other, and all of those games are on one build. Their fitted score decides by its marks as written.
- Everything after them is played on 124763: Legion's gate and its counted series, or the Exiles if Legion is parked. (It is, see the reading of gt1 and sc2.) The gate is there to say how the counted series will go, so both need the same build.
- No score from 124761 is put together with one from 124763. That includes a gate: it's 64 games on 124763, or it isn't played.
- A fitted score from 124761 may not hold on 124763, and the gate is where that would show. It's still played once.
- By a comparison of the two copies, no file in an AI folder and no map differs. The terrain files lose some lighting values. One unit figure differs: the side guns of the Ares can pitch 45 degrees instead of 15. `server.exe` and three server scripts differ too, so the runner needs the scripts of 124763 (see the slip below).

**Build 124761 is a new start for the counts.** By the developers' notes, an AI now starts where the metal is best within its Commander's reach, a base checks each metal spot against the building that would go there, a spot with the AI's own advanced extractor counts as taken, and units cross only to a planet with a teleporter.
No unit figure changed. Both sides get those changes, but how much each gains is unknown, so no earlier count is carried over: every faction in a release plays both of its counted series on the build that the release is made for.
A copy of 124758 is kept to play the same games on both builds.

One slip in the runner itself: from 124758 on it used the server scripts of 124757 with the new `server.exe`. One difference touches a match: `landing.js` hands out the landing zones in turn, and 124757 starts from the other end of the list. With an even number of zones on a planet the two armies then have each other's zones. Every map is played from both seats, so the totals stand.

**What 124761 changed for Harrow** isn't settled. Before the counted series every faction played both opponents once on Haze and once on Basilica. Harrow won 15 of the 16, and no log had a fault. After that the same games, map for map and seat for seat, compare like this:

| Games against Q-Uber | On 124758 | On 124761 |
|---|---|---|
| MLA, 39 Land and Hybrid games, no change in its own entries | 74% (`m2d`), 76% (`l5`) | 72% (`lb7`) |
| Legion, 96 Land and Hybrid games, two changes between the versions | 78% (`l5`) | 85% (`lb7`) |

At 300, 600, and 900 s the armies and fabbers of both sides differ little. Harrow's extractors at 300 s are 1.4 more than `l5` had for the base game (±0.6), and 1.1 fewer for Legion on Land maps (±0.4), with 2.1 fewer at 600 s (±1.0).

**Legion's Orbital games are worse:** 24 of 48 (50%) with `lb7` on 124761, where the same 48 games gave `l5` 30 (62%) on 124758. The difference has a standard error of about ten points. Harrow has 37.5 extractors at 900 s against 42.9 (5.4 fewer, ±2.3). That can be the build, the version, or chance, so a control plays `l5` on 124761, in the same 48 games.

How the control is read (written on 2026-12-28 at 16:50 UTC, before its first game): the scores can't decide, because the gap is as wide as their error. So Harrow's extractors at 600, 900, and 1,200 s count first, game against game.

- They stay as low as `lb7`'s: it's the build, and `lb7`'s changes stay in question only by what the series on 124758 said.
- They go back to what `l5` had on 124758: it's the version. Then `lb6` with Legion plays them too, before a setting goes, because `lb7` also has the shared entries for scouts and crossings that came with the Bugs.
- In between: chance is the likeliest reason, and Legion's level on Orbital maps is about 55 to 60%.

Whatever the control says, a version that is really at 60% misses a mark of 60% about half the time. So Legion needs a real gain on Orbital maps, and a series on 124761 looks for one, with the two changes of `lb7` among its factors.

Until that series shows what they are worth on 124761, `guard_all=45` and `radar_mex=99` are out of Legion's settings again (`races.json`), because a version that loses a milestone isn't merged. They stay in the tag `lb7`, whose counted series for MLA and the Bugs don't depend on them. The control waits until the counted series of the Bugs leave it room, and it isn't needed to start the series.

That series, fl9, is played: `guard_all=45` is back in Legion's settings, and `radar_mex=99` stays out ("Series fl9", below).

**Do the Bugs' entries cost Legion games?** (written on 2026-12-28 at 20:10 UTC, before the first game of the test had ended). The series on 124761, fl9, has Legion at 72% on these eight maps after 118 games, and at 78% in the 29 games with both changes of `lb7`. So neither the build nor
the two changes explain the 50% of `lb7`. What is left is chance (the gap is 2.7 standard errors), or the tree: `lb7` was built with the Bugs (`races=legion+bugs`), and fl9 and the series before it without them. By 900 s Legion had 36 extractors in `lb7`'s games and 43 in fl9's.
No entry of Legion's reads differently in the two trees, but one with the Bugs has 105 more entries for fabbers and factories, one more for attacks, and 52 more unit names.

So the next version is played twice on the eight Orbital maps, 48 games each at the same time: `lb8`, the tree with the Bugs, and `lb8l`, the same without them. Both have `guard_all=45` as the only change to the released Legion.

- `lb8l` ahead by more than two standard errors, in extractors at 900 s or in the score: the Bugs' entries cost Legion something. No version is counted until the cause is found.
- Otherwise the gap of `lb7` was chance, and the games of `lb8` are its milestone.

**They don't.** `lb8` has 29 of 48 points (60%: 26 won, 16 lost, 6 drawn), and `lb8l` 29.5 (61%: 28, 17, 3). At 900 s Legion has 42.5 extractors with the Bugs' entries and 39.2 without them, ±2.6 each. So `lb8` holds the Orbital milestone, by the smallest margin there is: one draw less and it would have missed it.
Six of the 96 games were stopped for memory at first and played again. With `lb7`'s 50% and fl9's 71%, Legion's level on these maps is about 62% ("All of Legion's Orbital games together", below).

## The runner

`tools/play.py` runs `server.exe --headless` with the AI code, options and personalities of a real match. At 20x, Q-Uber beat Absurd 15-2 over
17 maps (88%). The ratings from an earlier tournament in real clients predict 87%.

Don't run it unthrottled (`--speed 0`). In the one mirror match checked, the simulation outran the AI: 4 and 5 units after a minute, against 8 and 8
at speeds 3, 10 and 20. That is one game on one map, so treat it as provisional.

A server on an Orbital map can grow to 4.5 GB. With `HARROW_FREE=6` in the environment, `play.py` starts a game only while 6 GB of memory are free, and 6 more for each game that a runner with this variable started in the last minute. `HARROW_CLAIM=1.5` makes that 1.5 GB for each. `duel.py` doesn't wait.

## Counted series

**Absurd with AI Bugfixes, from series 8 on.** Harrow requires that mod since 2026-12-27, so a player always meets stock's Absurd with its repairs, and every later series is played that way. It changes stock's AI files and some Exiles units, and nothing that an MLA, Legion, or Bugs army of Harrow's reads. The series against
Absurd up to here were played without it, and those against Q-Uber with it. The next release that includes MLA and Legion first checks both against Absurd with the mod, 60 games each.

| # | Tag | Opponent | Result |
|---|---|---|---|
| 1 | `absurd-1` | Absurd | 24-10 over 34 games (70.6%). Land 19-1, Hybrid 3-5, Orbital 2-4. It met the rule of the time at the exact minimum. **It doesn't meet the present rule** |
| 2 | `m2c` | Q-Uber (Queller-AI `5f4c3607`) | 38-22 over 60 games (63%). Land 18-2, Hybrid 14-6, Orbital 6-14. **Failed**, 2026-12-25: 70% overall and 60% on Orbital were needed |
| 3 | `m2d` | Q-Uber (Queller-AI `5f4c3607`) | 42-17-1 over 60 games (71%). Land 17-3, Hybrid 13-7, Orbital 12-7-1. **Beaten**, 2026-12-26 |
| 4 | `m2d` | Absurd | 50-9-1 over 60 games (84%). Land 20-0, Hybrid 18-2, Orbital 12-7-1. **Beaten**, 2026-12-26 |
| 5 | `l5`, Legion on both sides | Q-Uber (Queller-AI `5f4c3607`) | 45-12-3 over 60 games (78%). Land 18-2, Hybrid 16-4, Orbital 11-6-3. **Beaten**, 2026-12-27 |
| 6 | `l5`, Legion on both sides | Absurd | 42-11-7 over 60 games (76%). Land 20-0, Hybrid 12-6-2, Orbital 10-5-5. **Beaten**, 2026-12-27 |
| 7 | `b4`, Bugs on both sides | Q-Uber (Queller-AI `5f4c3607`) | 41-13-5 over 59 games (74%). Land 16-4, Hybrid 17-3, Orbital 8-6-5. **Failed**, 2026-12-27: 60% on Orbital was needed, and it has 55% |
| 8 | `b6`, Bugs on both sides | Q-Uber (Queller-AI `5f4c3607`) | 49-10-1 over 60 games (82%). Land 18-2, Hybrid 18-2, Orbital 13-6-1. **Beaten**, 2026-12-28 |
| 9 | `b6`, Bugs on both sides | Absurd with AI Bugfixes 3.1.4 | 53-5-2 over 60 games (90%). Land 19-1, Hybrid 19-1, Orbital 15-3-2. **Beaten**, 2026-12-28 |
| 10 | `lb7`, MLA on both sides, build 124761 | Q-Uber (Queller-AI `5f4c3607`) | 43-16-1 over 60 games (72%). Land 15-5, Hybrid 13-7, Orbital 15-4-1. **Beaten**, 2026-12-28 |
| 11 | `lb7`, MLA on both sides, build 124761 | Absurd with AI Bugfixes 3.1.4 | 51-8-1 over 60 games (86%). Land 20-0, Hybrid 16-3-1, Orbital 15-5. **Beaten**, 2026-12-28 |
| 12 | `lb7`, Bugs on both sides, build 124761 | Q-Uber (Queller-AI `5f4c3607`) | 45-12-3 over 60 games (78%). Land 18-2, Hybrid 15-5, Orbital 12-5-3. **Beaten**, 2026-12-28 |
| 13 | `lb7`, Bugs on both sides, build 124761 | Absurd with AI Bugfixes 3.1.4 | 52-8 over 60 games (87%). Land 20-0, Hybrid 16-4, Orbital 16-4. **Beaten**, 2026-12-28 |
| 14 | `lb8`, Legion on both sides, build 124761 | Q-Uber (Queller-AI `5f4c3607`) | 43-15-2 over 60 games (73%). Land 18-2, Hybrid 16-4, Orbital 9-9-2. **Failed**, 2026-12-29: 60% on Orbital was needed, and it has 50% |
| 15 | `lb8`, Legion on both sides, build 124761 | Absurd with AI Bugfixes 3.1.4 | 42-15-3 over 60 games (72%). Land 18-2, Hybrid 15-5, Orbital 9-8-3. **Failed**, 2026-12-29: 60% on Orbital was needed, and it has 52% |
| 16 | `lb15`, Legion on both sides, build 124761 | Q-Uber (Queller-AI `5f4c3607`) | 6-8-6 over the 20 Orbital games (45%). **Failed**, 2026-12-30: 60% was needed. Land and Hybrid weren't played |
| 17 | `lb15`, Legion on both sides, build 124761 | Absurd with AI Bugfixes 3.1.4 | 8-6-5 over 19 Orbital games (55%). **Failed**, 2026-12-30: 60% was needed, and a win in the 20th, which ran out of memory, would have given 58%. Land and Hybrid weren't played |
| 18 | `lbe1`, Exiles on both sides, build 124763 | Absurd with AI Bugfixes 3.1.4 | 54-6 over 60 games (90%). Land 19-1, Hybrid 18-2, Orbital 17-3. **Step 1 passed**, 2027-01-01 |
| 19 | `lbe1`, MLA on both sides, build 124763 | Absurd with AI Bugfixes 3.1.4 | 49-9-2 over 60 games (83%). Land 19-1, Hybrid 15-5, Orbital 15-3-2. **Re-check: step 4 holds**, 2027-01-01 |
| 20 | `lbe1`, Bugs on both sides, build 124763 | Absurd with AI Bugfixes 3.1.4 | 55-4-1 over 60 games (92%). Land 20-0, Hybrid 18-2, Orbital 17-2-1. **Re-check: step 4 holds**, 2027-01-01 |
| 21 | `lbe1`, Legion on both sides, build 124763 | Absurd with AI Bugfixes 3.1.4 | 43-13-4 over 60 games (75%). Land 20-0, Hybrid 14-6, Orbital 9-7-4. **Re-check: step 1 holds**, 2027-01-01 |
| 22 | `lbe1`, MLA on both sides, build 124763 | Q-Uber (Queller 5.30.2) | 43-16-1 over 60 games (72%). Land 19-1, Hybrid 12-8, Orbital 12-7-1. **Re-check: step 2 holds**, 2027-01-01 |
| 23 | `lbe1`, Bugs on both sides, build 124763 | Q-Uber (Queller 5.30.2) | 44-14-2 over 60 games (75%). Land 17-3, Hybrid 13-7, Orbital 14-4-2. **Re-check: step 3 holds**, 2027-01-02. It needed 70.7% |
| 24 | `lbe1`, Legion on both sides, build 124763 | Q-Uber (Queller 5.30.2) | 40-16-4 over 60 games (70%). Land 16-3-1, Hybrid 14-6, Orbital 10-7-3. **Re-check: step 1 holds**, 2027-01-02 |

**Series 10 to 15, on build 124761.** One frozen version, `lb7`, plays MLA, Legion, and Bugs against both opponents, 60 games each. Its opponents' files are the ones of series 8 and 9 (Queller v5.30.2 and AI Bugfixes 3.1.4), except that the Legion mod is now release 1.35.2, whose transfers need a teleporter. That is one file, and only stock's AI reads it. The two series of each faction decide for that faction alone, by the rule above. If Legion needs another change, its two series start again, and the others stand as long as the new tree differs in Legion's entries only.

**How MLA's two series are read** (written on 2026-12-28 at 14:50 UTC, when MLA had 22 points from 32 games against Q-Uber and none against Absurd). No entry for MLA's own fabbers, Commander, or factories has changed since `m2d`, which beat both opponents. What differs are the lists of units that all armies share, and conditions of the attack groups that name the other factions' units (see "The base-game army in a version with Legion"). `l5` had most of that already and scored the same. So for MLA these series test the build and hardly the version. (This reason said "the same files" at first, which was wrong. The rule below is as it was written.) An AI that is really at 71% scores under 70% in four such series of ten.
So MLA holds its level unless one of the two series is clearly worse, by more than two standard errors, than those versions scored before: 71% against Q-Uber (twice, with `m2d` and `l5`) and 92% against Absurd with AI Bugfixes (`lb6`). The scores that a release names are the ones of these new series, whatever they are, and if one is under 70% the release says so.
Legion's files changed and the Bugs have no release yet, so both have to pass the full rule.
MLA holds its level: 72% against Q-Uber, and 86% against Absurd, where the standard error is about 4.5 points. Both also meet the full rule for a level.
**Series 14 and 15 are Legion's, with `lb8`** (written on 2026-12-28 at 23:10 UTC, before their first game). `lb7`'s Legion missed its Orbital milestone, so its counted series weren't played. `lb8` differs from `lb7` in one entry of Legion's, "Harrow Lg Radar Field", so series 10 to 13 stand for it. Both series have to meet the full rule: 70% overall and 60% on each map type.
The Orbital games go first, because Legion's level there is close to the mark. If a series can't reach the mark any more, it stops there and counts as failed.
**After series 14** (written on 2026-12-29 at 00:14 UTC). 10 of 20 is within one standard error of Legion's level of about 62%, so it says nothing new about `lb8`. It does say that the version was frozen too early: at 62% a series of 20 games reaches 12 points about six times in ten, and two of them in a row about one time in three.

- **Both series are played to the end,** 60 games each, although 14 has failed and stays failed. The scores are needed for the release.
- **`v1.2.0` doesn't wait for Legion any more.** The Bugs have passed, and holding them back protects nobody. `v1.1.0` already has this Legion, without the two entries for anti-nukes, and those are worth +14% ±4.5 over three series. The release says that Legion missed the mark on Orbital maps, with its scores. The condition is that `lb8` holds its Hybrid milestone, which is still being played. It did, with 75%, and `v1.2.0-lb8` was published on 2026-12-29. Its zip won one game in the real client with each faction: MLA against Q-Uber, and Legion and the Bugs against Absurd.
- **Legion's next counted series** need a version with about 70% on the eight Orbital development maps over at least 130 games (±4%). At a true 70% both series pass about three times in four.

**Series 16 and 17 are Legion's again, with `lb15`** (written on 2026-12-30 at 00:10 UTC, before their first game). `lb15` differs from `lb8` in Legion's entries only, so series 10 to 13 stand for it. The opponents' files are the ones of series 10 to 15, which are still the newest releases (Queller v5.30.2, AI Bugfixes 3.1.4, and Legion 1.35.2). Both series have to meet the full rule: 70% overall and 60% on each map type.

- They start only if `lb15` holds its Land and Hybrid milestones and its audit finds no copying.
- The Orbital games of both go first. If a series can't reach the mark any more, it stops there and counts as failed.
- The condition of series 14 for a new try, about 70% over at least 130 Orbital games, isn't met to the letter: the games with both changes are 64, at 77% ±5.5. The rule of series fl13 was written later and decides.

**Series 16 and 17: `lb15` fails on Orbital maps against both.** 45% against Q-Uber and 55% against Absurd, with 11 of the 39 games undecided after an hour. One Orbital game against Absurd was stopped for memory and not replayed, because 60% was out of reach.

**Where the armies start decides Legion's Orbital games.** All counted Orbital games so far, by whether both armies start on the same planet (won-lost-drawn, both opponents and all versions together; read from the logs by a script that prints totals only):

| Army | On the same planet | On different planets |
|---|---|---|
| Legion | 61-42-9, 58% | **0-6-21, 39%** |
| Bugs | 54-21-4, 71% | 10-3-7, 68% |
| MLA | 69-25-2, 73% | 14-6-4, 67% |

- **Legion has never won a counted game from a planet of its own.** MLA and the Bugs win more than half of theirs. In a counted series four of the 20 Orbital games are of that kind.
- **Legion's development games couldn't show it.** On the eight maps of `space` both armies start on one planet: in all 128 games of fl13, and in all 48 of the Exiles' milestone. It's the lesson of [series 2](#separate-starting-planets) again. MLA learned it on `space2`, and Legion, the Bugs, and the Exiles never played there before today.
- **It isn't the whole gap.** With both armies on one planet, `lb8` and `lb15` have 32-27-5 (54%) in counted games, where `lb15`'s settings had 77% in fl13. That 77% was the best of four cells of the series that chose the settings, so it was partly luck.

**The conditions for the next counted series of any faction** (written on 2026-12-30 at 03:15 UTC, before there is a version for it):

- The Orbital milestone is played on `space` and `space2`, 16 maps, twice from both seats: 64 games, 60% or more, and at least 50% in the games with separate starts.
- It's a fresh run of the frozen version. Games of the series that chose its settings don't count for it.
- For Legion, which has now failed twice, the mark is 65%, so that a version that is only just at 60% doesn't go again.
- None of these is waived later. (They still hold under the rules of 2027-01-01, which changed what a counted series asks for and not what comes before one.)

SHA-256 of `lbe1` `42bb9a35921c9c4e6c9dbbd593e289cecaa24fe63468820f206e40142b7c7c84`, for `build.py races=legion+bugs+exiles seers=1 rover_n=3` at the tag `lbe1`.
SHA-256 of `lb15` `06d56e2bed6106fe3a6cea0e8e447512155f3bf8bca11dfdf76a72a90f49b519`, for `build.py races=legion+bugs` at the tag `lb15`.
SHA-256 of `lb8` `2d562ee6ed53d970f356beb29886eb9e462c29b500958e61357cfa0e9ac3d6a6`, for `build.py races=legion+bugs` at the tag `lb8`.
SHA-256 of `lb7` `a20425efb9434876b239a93149a2f0bcd9bf15a3c73e042393957f5581bf303d`, for `build.py races=legion+bugs` at the tag `lb7`.

In series 1 Harrow was 11-6 from the first seat and 13-4 from the second. What a counted series shows map by map isn't used for tuning.

Client check for series 1 (not counted): The Marne won twice, Riddler and Aquilaris lost. The headless games on Riddler and Aquilaris were 4-0, so
these losses add to the doubt about Harrow on Hybrid and Orbital maps.

The version is the tree with the SHA-256 `dcc05daf1a97321c4a4f559c3e9413d32999808f3313b287bb917daf7601c2f9`, taken over the generated folder
(`personality.json` and `pa/`) with `find . -type f | LC_ALL=C sort | xargs -d '\n' sha256sum | sha256sum`.

**Series 2.** Orbital maps lost it: 30%, against 66% on the development maps. The [baseline on separate starts](#separate-starting-planets) shows why. SHA-256 of `m2c`
`b1122c5e6e229dc446a57a5fcf8a708e3d1a3ed54e4971ae059cfdf3a8b5fa7d`, taken in the same way.

**Series 3 and 4.** Both were played with the same frozen version, in one night, and none of the 120 games was void.

- **Q-Uber is beaten by a narrow margin.** 42 points of 60 were needed and `m2d` has 42.5. Orbital has 12.5, where 12 were needed. An AI that is really at 71% would fail such a series more than a third of the time.
- **More games say the same.** On development maps the settings of `m2d` have 62 points in 78 games against Q-Uber (79%): 22-2 on Land, 17-7 on Hybrid, 14-1-1 on Orbital maps with a shared home
  planet, and 7-4-3 on those with separate ones.
- **The maps weren't new.** Series 1 used 17 of them, and series 2 all 30. Nothing was tuned on what they showed map by map. But the total of series 2 (Orbital 30%) is
  why the work since then went into systems with separate home planets.
- **Orbital stays the weak type** against both opponents, with the same 12-7-1.

SHA-256 of `m2d` `21c57339815686fd78153be0032870bffe85528aed67fb05ae8010658dfda7fb`.

**In the real client** (2026-12-26, not counted), `m2d` played three maps against each opponent, one of each type, from both seats. It won all twelve. The
personality and AI folder of both armies were read from every running game.

| Opponent | Maps (Land, Hybrid, Orbital) | Won | Length of the games |
|---|---|---|---|
| Absurd | Bulkhead, Aquilaris, Snowball | 6 of 6 | 935–1,250 s |
| Q-Uber | Echo, Nogolia, Snowball | 6 of 6 | 763–1,180 s |

**Series 5 and 6: Legion.** One frozen version, `l5`, played both. Legion beat Q-Uber by more than the base-game army did (78% against 71%), and Absurd by less (76% against 84%).
Orbital has 12.5 of 20 against both opponents, where 12 were needed, so it is the weak type here too.

SHA-256 of `l5` `ec4aa1ecd21607f0324c5bb6eed55253cd87b9ee894e6ad1f4290b8414f3e716`.

**Series 7: the Bugs fail on Orbital maps.** `b4` was played from the tree `lb4` (`build.py races=legion+bugs`). It passes the total and two of the three types, but Orbital has 10.5 points of 19 games. The twentieth game used up its hour of real time
undecided, at 3,420 s of game time. Even a win there would give 11.5, and 12 are needed. So the series stopped, and the Bugs aren't released yet. The series against Absurd had 27 wins in 27 games when it stopped (19 on Land, 8 on Hybrid). It doesn't count,
because one version has to play both.

How long a game lasts decides these games. On the 20 Orbital maps of the three armies' series against Q-Uber:

| Army | Won before 30 minutes | Won after 30 minutes |
|---|---|---|
| Base game (`m2d`) | 5 | 7, between 34 and 41 minutes |
| Legion (`l5`) | 11 | none |
| Bugs (`b4`) | 8 | none |

The base game has unit cannons, which end a game from another planet. The Bugs have none, and their orbital laser needs a research building that Harrow doesn't raise. [What the development games show](#the-bugs-long-games) is the starting point for the next version.

**Series 8 and 9: the Bugs beat both.** `b6` was played from the tree `lb6` (`build.py races=legion+bugs` at the tag `b6`). What `b4` lacked has changed: of its 13 Orbital wins against Q-Uber, four came after 30 minutes, where `b4` had none, and one
game was undecided instead of five. Those are the games that the unit limit, the transports to a planet that the enemy holds, and the nuclear launchers were made for. Which of them won the games isn't known.

SHA-256 of `lb6` `4ae938838adce37eeb2e978c7c09bf1034ddf8977b8a3002dd56aada9ca4ac00`.

**The Bugs in the real client** (2026-12-28, not counted): three maps against each opponent, one of each type, from both seats. `lb6` won 11 of 12.

| Opponent | Maps (Land, Hybrid, Orbital) | Won | Length of the games |
|---|---|---|---|
| Absurd with AI Bugfixes | Bulkhead, Aquilaris, Snowball | 6 of 6 | 858–1,455 s |
| Q-Uber | Echo, Nogolia, Snowball | 5 of 6: 2, 1, 2 | 758–1,720 s |

**MLA and Legion against Absurd with AI Bugfixes** (2026-12-28, checks before the next release, and not counted series). The bars, set before the first game, are those of a counted series: 70% overall and 60% of each type. Both armies were played with `lb6`.

| Army | Won-lost-drawn | Land | Hybrid | Orbital | All |
|---|---|---|---|---|---|
| MLA | 55-4-1 | 100% | 85% | 92% | **92%** |
| Legion | 38-15-7 | 90% | 62% | 55% | **69%** |

**Legion misses the bar on Orbital maps, so the release waits.** It has 11 points of 20 there, and 12 are needed. In series 6, without the mod, Legion had 12.5. The mod isn't the likely cause:

- The games that cost the points are the same kind in both series: after 60 minutes five Orbital games were undecided there and six are here, all with Legion far ahead, and in ten of those eleven it has about 4,000 mobile units, which is its own limit (`unit_cap`). From there on it can't build a fabber or a transport any more, so it can't go to an enemy on a planet that it hasn't reached.
- What differs is one and a half points, which is no more than chance.
- It's the fault that `b6` cures for the Bugs with a limit on the land army and transports to a planet that the enemy holds. Legion doesn't have those settings yet. Series fl7 tests them on development maps, and the version after it plays both opponents again.

MLA had 62% on Orbital maps in series 4, and has 92% here. That's about two standard errors, and nothing in its files explains it.

**The base-game army in a version with Legion.** `l5` isn't the same as `m2d` for a base-game army: its unit lists and some conditions of its attack groups also name Legion's units. So `l5` replays the 60 base-game games
against Q-Uber before it is released. This is a check, not a counted series. `m2d` had 71%, with a standard error of six points. Set before the first game: `l5` goes out with 36 points or more. Below that the cause is looked for first.

`l5` has **42.5 points (71%)**, as many as `m2d`: 41-16-3, with Land 17-3, Hybrid 13-6-1, and Orbital 11-7-2. Legion's files weren't installed on that server, so this also shows that the version works without them. Eleven of the 60 games
had no result the first time, most of them because the computer ran out of memory, and were played again.

**Legion in the real client** (2026-12-27, not counted): three maps against each opponent, one of each type, from both seats. `l5` won 9 of 12. The personality and AI folder of both armies were read from every running game. In the lobby, "Random"
offers Harrow to an AI with a Legion Commander.

| Opponent | Maps (Land, Hybrid, Orbital) | Won | Length of the games |
|---|---|---|---|
| Absurd | Bulkhead, Aquilaris, Snowball | 4 of 6: 1, 1, 2 | 903–2,419 s |
| Q-Uber | Echo, Nogolia, Snowball | 5 of 6: 2, 2, 1 | 847–1,954 s |

**Legion against the base game** (2026-12-27, not counted): the first two of the 12 pairings of the cross-faction survey, up to 3,600 s, both seats of Canyon, Castle, Haze, and Rotunda (Land), Fractured Islands, Shard, Riptide, and Skaro (Hybrid), and Roc, Hemlock,
EVAK, and Basilica (Orbital). Three games of each Harrow row have no result.

| Pairing | Harrow (`l5`) against Q-Uber | Q-Uber in Harrow's place |
|---|---|---|
| Legion against the base game | 14-7, 67% | 11-13, 46% |
| The base game against Legion | 16-5, 76% | 13-11, 54% |

So Harrow does better than Q-Uber with either army by more than 20 points, and nothing in this pairing stops it. With Legion it lost both games on Riptide and Hemlock, and with the base game both on Basilica, where Q-Uber's base-game army lost both to
Legion as well.

## Milestone results

48 games on the development maps of a type, from both seats, with a draw at 60 minutes. A type is a milestone from 60%.

| Version | Opponent | Type | Won-lost-drawn | Score | Milestone |
|---|---|---|---|---|---|
| m1 | Absurd | Land | 44-3-1 | 93% | Yes, 2026-12-24 |
| m1 | Absurd | Hybrid | 45-2-1 | 95% | Yes, 2026-12-24 |
| m1 | Absurd | Orbital | 36-10-2 | 77% | Yes, 2026-12-24 |
| m1 | Q-Uber | Land | 29-18-1 | 61% | Yes, 2026-12-24 |
| m1 | Q-Uber | Hybrid | 31-17 | 65% | Yes, 2026-12-24 |
| m2a | Q-Uber | Orbital | 29-18-1 | 61% | Yes, 2026-12-24. m2b carries it into `develop` |
| m2b | Absurd | Land | 48-0 | 100% | Yes, 2026-12-25 |
| m2b | Absurd | Hybrid | 45-2-1 | 95% | Yes, 2026-12-25 |
| m2b | Absurd | Orbital | 33-11-4 | 73% | Yes, 2026-12-25 |
| m2b | Q-Uber | Land | 36-12 | 75% | Yes, 2026-12-25 |
| m2b | Q-Uber | Hybrid | 30-18 | 62% | Yes, 2026-12-25 |
| m2b | Q-Uber | Orbital | 31-15-2 | 67% | Yes, 2026-12-25 |
| m2c | Q-Uber | Land | 40-8 | 83% | Held |
| m2c | Q-Uber | Hybrid | 35-13 | 73% | Held |
| m2c | Q-Uber | Orbital | 31-16 of 47 | 66% | Held. One game reached the runner's limit and wasn't played again |

With a faction, both sides play it:

| Version | Faction | Opponent | Type | Won-lost-drawn | Score | Milestone |
|---|---|---|---|---|---|---|
| b2 | Bugs | Q-Uber | Land | 39-9 | 81% | Yes, 2026-12-26 |
| b3 | Bugs | Q-Uber | Land | 38-10 | 79% | Held |
| b3 | Bugs | Q-Uber | Hybrid | 37-11 | 77% | Yes, 2026-12-26 |
| b4 | Bugs | Q-Uber | Orbital | 29-16-3 | 64% | Yes, 2026-12-27 |
| b4 | Bugs | Q-Uber | Land | 44-4 | 92% | Held |
| b4 | Bugs | Q-Uber | Hybrid | 38-10 | 79% | Held |
| b6 | Bugs | Q-Uber | Orbital | 35-13 | 73% | Held |
| b6 | Bugs | Q-Uber | Land | 40-8 | 83% | Held |
| b6 | Bugs | Q-Uber | Hybrid | 41-7 | 85% | Held |
| e14 | Exiles | Q-Uber | Hybrid | 30-18 | 62% | Yes, 2026-12-28 |
| e14 | Exiles | Q-Uber | Land | 29-18-1 | 61% | Yes, 2026-12-28 |
| e15 | Exiles | Q-Uber | Hybrid | 31-17 | 65% | Held |
| a5 | Exiles | Q-Uber | Land | 36-9-1 of 46 | 79% | Held, on 124761. Two games had no result |
| a5 | Exiles | Q-Uber | Hybrid | 25-22-1 | 53% | **Not held**, on 124761 |
| a8 | Exiles | Q-Uber | Hybrid | 27-19-2 | 58% | **Not held**, on 124761 |
| a11 | Exiles | Q-Uber | Hybrid | 32-16 | 67% | Held, on 124761 |
| a11 | Exiles | Q-Uber | Land | 42-6 | 88% | Held, on 124761 |
| a12 | Exiles | Q-Uber | Orbital | 28-18-2 | 60% | Yes, 2026-12-29, by the exact minimum |
| g7 | Exiles | Absurd | Land | 42-4-2 | 90% | Yes, 2027-01-01, on 124763 |
| lbe1 | Exiles | Absurd | Orbital | 51-8-5 of 64 | 84% | Yes, 2027-01-01, on 124763, 16 maps |
| l3 | Legion | Q-Uber | Land | 42-6 | 88% | Yes, 2026-12-26 |
| l3 | Legion | Q-Uber | Hybrid | 34-14 | 71% | Yes, 2026-12-26 |
| l5 | Legion | Q-Uber | Orbital | 28-16-4 | 62% | Yes, 2026-12-26 |
| l5 | Legion | Q-Uber | Land | 41-7 | 85% | Held |
| l5 | Legion | Q-Uber | Hybrid | 34-14 | 71% | Held |
| lb7 | Legion | Q-Uber | Land | 41-7 | 85% | Held, on 124761 |
| lb7 | Legion | Q-Uber | Hybrid | 41-7 | 85% | Held, on 124761 |
| lb7 | Legion | Q-Uber | Orbital | 23-23-2 | 50% | **Not held**, on 124761 |
| lb8 | Legion | Q-Uber | Land | 43-5 | 90% | Held, on 124761 |
| lb8 | Legion | Q-Uber | Hybrid | 36-12 | 75% | Held, on 124761 |
| lb8 | Legion | Q-Uber | Orbital | 26-16-6 | 60% | Held by the exact minimum, on 124761 |
| lb15 | Legion | Q-Uber | Land | 45-3 | 94% | Held, on 124761 |
| lb15 | Legion | Q-Uber | Hybrid | 38-10 | 79% | Held, on 124761 |

- **b6** is b5 with the four changes for games that are won but don't end: a limit on the land army of a planet, transports to a planet that the enemy holds, nuclear launchers, and anti-nukes (`army_top=700 ferry_won=3 silo=8 silo_mex=40 guard_all=45`).
  It scores 81% over the 144 games. None is undecided, where b4 left three Orbital games open, and Orbital has 73% where b4 had 64%. Its weakest map is Riptide, where it lost all four: the Bugs open there with two air factories and hardly any ships, and Q-Uber has 10 to 18 thousand metal of ships at ten minutes.
  For the counted series it's in one tree with l5 (`lb6`, `build.py races=legion+bugs` at the tag `b6`, SHA-256 `4ae938838adce37eeb2e978c7c09bf1034ddf8977b8a3002dd56aada9ca4ac00`). Against l5 that tree has the Bugs' own entries and unit names more, "Strike" for the Bugs' launchers, and three differences in entries that all armies share:
  the scouts' two entries have another priority, which decides nothing because nothing else takes scouts, and the two entries for crossing ask whether the Commander is the Bugs'. So a base-game or Legion army plays as in l5.
- **b5** is b4 with the changes that series fb6 found on Orbital maps: units cross only to a planet that matters more (`cross_in=1`), less in orbit (`umb=0 umb_max=0 umb_mex=30 sky=6`), fewer ships (`sea_max=2 sea_share=0.25`), and fewer support units early (`core=0.25`).
- **b4** is b3 with the changes that series fb5 found on Orbital maps: no radars (`radar_mex=99`), no quiet home (`quiet=0`), Legion's settings for orbit (`umb_com=2 umb=0.1 sky=24`), and more air fabbers and power (`air_fab=5 pw_mex=0.7`).
  It scores 78% over the 144 games. Its weakest maps are Duelist System (half a point of six), Riptide, and Meso (one of four each). Seven Orbital games had no result the first time, because the computer ran out of memory, and were played again.
  Tree SHA-256 `88a4b4247e6ba1643d2ae4968ef910a0ab238d1cea8d0be695d829d180f214d6` for `build.py races=legion+bugs`. That tree is l5 with 153 entries more (70 for fabbers, 31 for factories, and 52 unit names), all of them the Bugs' own. Nothing that a base-game or
  Legion army reads is different, so what l5 has shown for them still holds.
- **l5** is l3 with five changes from series fl2 to fl6, all found on Orbital maps: the first advanced factory counts the extractors of every planet (`adv_all=28`), fewer Umbrellas and Avengers
  (`umb_com=2 umb=0.1 sky=24`), more air fabbers and power (`air_fab=5 pw_mex=0.7`), and no quiet home (`quiet=0`). It scores 73% over the 144 games. Its weakest maps are Riptide (one of four) and
  EVAK-TWO (2.5 of six). Tree SHA-256 `ec4aa1ecd21607f0324c5bb6eed55253cd87b9ee894e6ad1f4290b8414f3e716` for `build.py races=legion`.

- **m2b** is m2a with the four changes that screen s2 found, and a factory limit of its own for systems with one planet. It holds all six milestones, so it is the
  version in `develop`. Against Q-Uber it scored 68% over the 144 games. SHA-256 `9897da8beb21e04d05c75e3b0a69d65231e4a882189c5dacf477105feb1b4207`.
- **Its weakest maps against Q-Uber:** both games lost on Maginot, Devil's Causeway, and Blitz (Land), one of four won on Gargantuan (Hybrid), and one of six on EVAK
  (Orbital).
- **m2a** is orb4's base with the teleporter first on a new planet, and with the army that leaves 1.5 units for each extractor behind. In orb4, the games with those
  settings and without lasers or extra scouts went 6 of 8. That picked the version, and these 48 games are new ones. By map: Basilica 5 of 6; EVAK-TWO, Hemlock, Roc,
  Experiencia, and Scarred Sands 4; Duelist System 2.5; EVAK 2. SHA-256 `3a257ca7854828003f9f9617e046acf5dbe4d3708d1211c878cf946a95634833`.

Notes on m1:

- **Q-Uber on Land is close to the mark.** 60% of 48 games is 29 points, and m1 has 29.5. Chance alone moves such a score by 7% either way.
- **Weakest maps:** both games lost on Demi-Mirum against Absurd, and on Haze, Hyde, Undergrowth, and Demi-Mirum against Q-Uber. Of the four games on each
  Hybrid map against Q-Uber, Harrow won one on Pacific and one on Clutch II. On EVAK, an Orbital map with 16 metal spots
  for each side, Harrow lost all six games against Absurd.
- **Five games were drawn,** and Harrow was ahead in all of them. Against Absurd (Devil's Causeway, Clutch II, and EVAK-TWO twice) its army was worth 2.6 to
  over 100 times the enemy's at the end. On Clutch II it had 4,353 units and nearly a million metal of army, against an enemy with 24 units, 14 of them
  ships. Its setting for the most units is 4,000, so it may have had no room left for ships of its own. Against Q-Uber on Fluviaat it was 3.1 times ahead after
  an even game.
- **One Orbital game was played twice.** The first try, on Roc, reached the runner's limit of an hour of real time at minute 57, so it had no result.
- **A known fault, found in review after the games:** on a map with three planets, "Step Follow" can hold one land fabber for nothing. Its tests ask for any
  empty planet and for two teleporters anywhere, so it also passes while the empty planet has no teleporter. In a debug game on Basilica the task held its one
  place from 500 s to the end at 1,100 s, and on Experiencia for most of the time from 240 s. The version stays as it was played, and the next Orbital series
  tests leaving the entry out.
- **The version** is the tree with the SHA-256 `b91ca116dea87cac77432e2da23003697da711129ccef8468712f342696f82b2`, taken as described above. The present
  `build.py` writes the same entries in the same order for every builder, but leaves out map keys that nothing uses, so its files have another hash.
- **The opponent** is Q-Uber as it was before [Queller-AI #451](https://github.com/Quitch/Queller-AI/pull/451), which changes how it sends armies through
  teleporters. That has no effect on Land and Hybrid maps, which have one planet.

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
| p7 | Q-Platinum | 192, factorial | p4 a on the 12 Hybrid and Orbital `dev` maps, with five changes each on in half the versions | 32% overall. Fewer towers +12% (±6), advanced factory later +10%, small fleets +7%, fewer air fabbers -3%, Commander builds advanced extractors -4% (Orbital -16%) |
| p8h | Q-Platinum | 128, factorial | p7's better settings on 8 Hybrid maps (the 6 in `dev`, Pacific, and Meso), with five changes each on in half the versions | 50% overall. Ships sooner +18% (±8), advanced factory later still +18%, the rest within 2% of nothing. With both: 22 of 32 |
| p8o | Q-Platinum | 256, factorial | p7's better settings on 8 Orbital maps, both seats, with eight orbital changes each on in half the versions | 48% overall. Unit cannons and a scout satellite once the land is won +11% (±5). Nothing else clearly helps |
| p9g | Q-Uber | 256, factorial, draw at 20 minutes | p8h's better settings on 16 Land and Hybrid maps, one seat, with eight changes each on in half the versions | 98-52, with 106 games unfinished (59%). Advanced factory later still +16% (±4), larger attack groups -9% |
| p10o | Q-Platinum | 95 of 256, stopped | p8o's settings with unit cannons and no raiding groups, both seats, with eight changes each on in half the versions. Basilica, EVAK-TWO, and Hemlock only | 56%. No change stands out from chance (±9%). Stopped early to move to a base with faster crossings |
| p10g | Q-Uber | 256, factorial, draw at 35 minutes | p9g's better settings on 16 Land and Hybrid maps, one seat, with eight changes each on in half the versions | 46% overall. Going advanced sooner -11% to -12% (±6), more factories -11%. Fewer fabbers on a full planet, a lower `neural_data_mod`, and more Sparks +3% to +5% |
| p11o | Q-Platinum | 256, factorial | 8 Orbital maps, both seats, with eight changes each on in half the versions | 59% overall. Home teleporter with the launch pad +10% (±5), early launch pad +7%. With both: 67% of 64 |

What p4 showed:

- **Hybrid:** Harrow's basic extractors stop at 13 to 14 from 8 minutes, while Q-Platinum's go from 14 to 24.
- **All maps:** by 15 minutes Harrow has lost 14 to 19 fabbers, against 4 to 7. Total metal lost is about the same on both sides.
- **Islands:** Harrow's first naval factories make only ship fabbers until about 200 s.

The first explanation for the fabber losses was that a fabber takes the nearest base first and ten can go out at once, so lone fabbers return to a
raided base. **p6 refuted it:** filling inner bases first, with at most four extractor builds at once, saved no fabbers and lost games.

p5 didn't change the fabber losses: 11 to 18 in 15 minutes in every version, against 2 to 6 for Q-Platinum.

What each side spends by 8 minutes in p4 a, in thousands of metal:

| Maps | Side | Total | Army | Advanced extractors | Defences | Air fabbers | Power |
|---|---|---|---|---|---|---|---|
| Hybrid | Harrow | 34.4 | 14.5 | 1.7 | 1.7 | 1.4 | 4.8 |
| Hybrid | Q-Platinum | 35.2 | 18.3 | 3.2 | 0.3 | 0.4 | 3.9 |
| Land | Harrow | 39.5 | 14.9 | 1.9 | 1.9 | 0.9 | 5.1 |
| Land | Q-Platinum | 33.5 | 16.7 | 4.0 | 0.1 | 0.3 | 3.2 |

### Eight recorded games

p4 a played Q-Platinum on Fractured Islands, Riptide, Bayrange, and Skaro, from both seats, in the real client on 2026-12-23. The recorder took every
unit's position each 25 s, to 16 minutes. It showed:

- **Small groups of ships kill Harrow's outer extractors and factories.** On the two island maps an enemy ship was the nearest unit for 118 of the 152
  extractors, fabbers, factories, and towers that Harrow lost by 12 minutes. Q-Platinum keeps two or three such groups out from about 200 s.
- **Harrow's ships stay home until there are eight,** then leave as one group and are lost near the enemy base.
- **Q-Platinum ends up with about twice the income.** By 15 minutes it has 19 to 36 basic and 3 to 14 advanced extractors. Harrow has 2 to 19 and 0 to 6.
- **Harrow builds factories that it can't feed.** On Skaro it had 13 factories on 9 extractors at five minutes, against 6 on 12.
- **Ships rarely stop out of reach.** PA's developers described a bug that can do this (G31 in [documentation-gaps.md](documentation-gaps.md)). A script
  found a warship standing still, away from its factories, with no enemy in weapon range, in 24 of 1,358 readings for Harrow and 52 of 2,404 for Q-Platinum.

### Series p7

`tools/fact.py` plays a factorial: each change is on in half of the 16 versions, so all 192 games count for every change. Changes in the score, with one
standard error:

| Change | All | Hybrid | Orbital |
|---|---|---|---|
| Fewer towers | +12% ±6 | +19% ±8 | +5% ±8 |
| Advanced factory only from 14 extractors | +10% ±6 | +19% ±8 | +1% ±8 |
| Groups of 2 or 3 ships | +7% ±6 | +12% ±8 | +1% ±8 |
| Fewer air fabbers | -3% ±6 | -4% ±8 | -1% ±8 |
| Commander builds advanced extractors early | -4% ±6 | +8% ±8 | -16% ±8 |

With the first two on, Harrow won 12 of 24 Hybrid games, where p4 a had won 1 of 12.

**How the games were lost:**

- **Hybrid:** 63 of 69 losses were plain defeats, by ships or by land armies.
- **Orbital:** in 26 of 55 losses Harrow's standing army was as large as the enemy's, or many times larger, when its Commander died. Harrow had won the
  first planet and couldn't reach the others. In most of them Q-Platinum had 40 to 240 thousand metal in orbit (up to 139 Avengers
  and 19 orbital lasers) and up to 13 nuclear launchers, and Harrow had next to nothing in orbit.
- On **Roc**, Q-Platinum put a Halley on an asteroid and flew it into the home planet. All three of Harrow's losses there ended that way.
- Q-Platinum's first base on another planet came at 390 to 510 s in most games, and Harrow's at 510 to 930 s.

### Series p8h

The same method on the Hybrid maps. The second measure, the *lead*, is the natural logarithm of Harrow's standing metal over the enemy's, averaged at 11 and
13 minutes and cut off at ±1.5. In p7 it correlated 0.5 to 0.7 with winning. It separates versions with fewer games than the score does.

| Change | Score | Lead |
|---|---|---|
| Naval factory from 6 extractors, when there are 2 factories | +18% ±8 | +0.15 ±0.11 |
| Advanced factory only from 20 extractors, not 14 | +18% ±8 | +0.15 ±0.11 |
| Fewer power plants for each extractor | +2% ±8 | +0.10 ±0.11 |
| More frigates and submarines | +1% ±8 | +0.01 ±0.11 |
| Fewer factories for each extractor | -1% ±8 | -0.05 ±0.11 |

Harrow is weakest on the maps with the most water: 3 of 16 on Pacific, 5 on Riptide, and 7 on Fractured Islands, against 9 to 12 on the other five.

### Four recorded Orbital games

A version with an orbital programme (`orb3`) played Q-Platinum on Basilica and EVAK-TWO, from both seats, in the real client on 2026-12-24. It lost three and
drew one. The recorder showed:

- **Q-Platinum's Commander leaves through a teleporter** at about 830 s, and stays on its second planet with 0.2 to 2.6 thousand metal of army
  for ten minutes. Harrow had 18 to 84 thousand at home, and often a finished teleporter on that same planet.
- **Harrow's army didn't cross.** Attack groups took the units in twelves, so the pool never reached the sixteen that a crossing asked for.
- **Harrow's new bases stalled.** No land fabber followed the orbital fabber that built the teleporter.
- **Later finding, 2026-12-24:** "Crossing Free", the entry that sends an army without a request, can never work (G28 in
  [documentation-gaps.md](documentation-gaps.md)). Every version from p4 a to p11o has it. In a debug game its conditions passed about ten times a second. Each
  pass probably takes 6 to 60 units out of the pool for a platoon that disbands at once. What that costs isn't measured.
- **Harrow's Commander never leaves home,** and a ground army killed it there.

### Series p8o

Eight changes on eight Orbital maps, both seats, 256 games. The lead at 11 and 13 minutes comes before most of these changes act, so the score counts here.

| Change | Score | Lead |
|---|---|---|
| Two unit cannons and a scout satellite, once the land is won | +11% ±5 | +0.03 ±0.06 |
| An orbital factory and six orbital lasers | +4% ±5 | +0.05 ±0.06 |
| Less land production, once the land is won | +2% ±5 | +0.04 ±0.06 |
| Expeditions of 10 units through finished teleporters | +2% ±5 | -0.08 ±0.06 |
| The Commander may leave through a teleporter | 0% ±5 | +0.01 ±0.06 |
| Land fabbers follow the orbital fabber | -2% ±5 | +0.04 ±0.06 |
| A second launch pad and 30 Avengers | -3% ±5 | +0.03 ±0.06 |
| Launch pad from 12 extractors, not 20 | -3% ±5 | -0.15 ±0.06 |

By map: Roc 88%, Scarred Sands 70%, Duelist System 61%, Experiencia 45%, Hemlock 42%, Basilica 38%, EVAK-TWO 38%, EVAK 6%.

- **Harrow wins the first planet and can't spend the win.** In the 60 draws its land army averaged 418 thousand metal against 65. In 31 of the 102 losses it
  was more than 1.5 times the enemy's when the Commander died. In those 31 the enemy had nuclear launchers (27) or at least three heavy orbital units (26).
- **It built almost none of what it had switched on.** At 25 minutes an average game had 0.1 to 0.3 orbital factories and under one orbital laser, because each
  entry waited for stored metal that the land factories had already spent.
- **EVAK starts each side with 16 metal spots.** Harrow's launch pad waits for 12 to 20 extractors, so it stayed at 9 to 13 while Q-Platinum settled the second
  planet and had 19 extractors at 11 minutes and 32 at 15.

### Series p9g

The first long series against Q-Uber: 8 Land and 8 Hybrid maps, one seat for each version and map, stopped at 20 minutes. Of the 150 games that ended by then
Harrow won 98. The other 106 count as half, and in them Harrow was a little behind on average, so a longer limit may lower the score.

| Change | Score | Lead | Land | Hybrid |
|---|---|---|---|---|
| Advanced factory only from 28 extractors, not 20 | +16% ±4 | +0.19 ±0.07 | +16% | +16% |
| No raiding groups | +5% ±4 | +0.06 ±0.07 | +8% | +3% |
| Less basic power for each extractor | -1% ±4 | -0.07 ±0.07 | 0% | -2% |
| No gun towers, fewer flak towers | -2% ±4 | -0.03 ±0.07 | -9% | +5% |
| No bombers, fewer air factories | -2% ±4 | -0.02 ±0.07 | -8% | +5% |
| Naval factories sooner and more of them | -3% ±4 | -0.01 ±0.07 | +5% | -11% |
| More fabbers | -4% ±4 | -0.09 ±0.07 | -11% | +3% |
| Attack groups from 20 and 40 units, not 12 and 28 | -9% ±4 | -0.16 ±0.07 | -12% | -6% |

- **Each step away from advanced factories has helped:** 14 extractors, then 20, then 28. With 28, Harrow has 17 thousand metal of land army at 12 minutes against
  Q-Uber's 7.8. From about 18 minutes Q-Uber's advanced extractors outgrow it, so the next question is when to go advanced after all.
- **Pacific is the weak map:** 1-12. The others run from 41% to 94%.

### Series p10o, and how early the launch pad comes

Stopped after 95 of 256 games, when three of the eight maps were all but complete. Effects on the score (±9%): advanced factory from 28 extractors, not 20, +7%;
an early launch pad +6%; orbital factories and lasers +4%; less land production once the land is won +2%; anti-nukes 0%; Avengers -6%; five unit cannons, not
two, -8%; nuclear launchers -12%.

**It was stopped for a reason that turned out to be wrong.** In three recorded games the home planet's teleporter came at 360 s, at 600 s, and never, and the
condition on Harrow's home entry was blamed. Probes then showed that this condition passes in time (G32 in [documentation-gaps.md](documentation-gaps.md)).
What decides it is the launch pad. Games with two or more finished teleporters, on the same three maps:

| Version | At 7 minutes | At 10 minutes | Q-Platinum at 10 minutes |
|---|---|---|---|
| p10o without the early pad (46 games) | 0% | 7% | 52% |
| p10o with it (47 games) | 57% | 94% | 74% |

The early pad costs army at 11 and 13 minutes (lead -0.37 ±0.09), and the score didn't show a clear gain in 95 games. Series p11o, on all eight maps, tests it again
with a higher priority for the home teleporter in every version.

### Series p11o

All eight Orbital maps, both seats, 255 games that count. The score is the measure, because most of these changes act after 13 minutes.

| Change | Score | Lead |
|---|---|---|
| Home teleporter raised with the launch pad | +10% ±5 | -0.04 ±0.07 |
| Early launch pad | +7% ±5 | -0.39 ±0.06 |
| Less land production, once the land is won | -1% ±5 | +0.04 ±0.07 |
| Two orbital fabbers may travel at once | -2% ±5 | +0.01 ±0.07 |
| Fewer factories | -3% ±5 | -0.04 ±0.07 |
| Three land fabbers follow the orbital fabber, not one | -3% ±5 | +0.05 ±0.07 |
| More advanced fabbers and advanced extractors | -6% ±5 | -0.03 ±0.07 |
| Two launch pads | -8% ±5 | -0.06 ±0.07 |

- **With the first two, Harrow scored 67% of 64 games:** Scarred Sands 100%, Basilica 94%, EVAK-TWO 88%, Roc 88%, Duelist System 71%, Experiencia 62%, Hemlock 38%,
  EVAK 0%.
- **EVAK and Hemlock are lost on the ground,** on the first planet, before the others matter. EVAK has 16 metal spots for each side. At five minutes Harrow has more
  fabbers there than Q-Platinum (8 against 5), and fewer factories (4 against 6) and less army. The early pad widens that gap.
- **None of these versions could send an army without a request** (G28). The next version drops the entry that tried to.

### Series p10g

The 16 Land and Hybrid maps of p9g against Q-Uber, one seat for each version and map, to 35 minutes: 112-135, with 9 draws.

| Change | Score | Lead | Land | Hybrid |
|---|---|---|---|---|
| Fabbers stop at five while the planet has no room to expand | +5% ±6 | +0.08 ±0.07 | +5% | +5% |
| `neural_data_mod` 1.0, not 1.5 | +4% ±6 | +0.05 ±0.07 | +2% | +7% |
| More Sparks, fewer grenadiers and Infernos | +3% ±6 | 0.00 ±0.07 | +5% | +1% |
| Attack groups from 8 and 20 units, not 12 and 28 | -5% ±6 | -0.01 ±0.07 | +5% | -15% |
| Advanced factory when metal is stored | -11% ±6 | -0.10 ±0.07 | -20% | -2% |
| Advanced factory when the army is well ahead | -11% ±6 | -0.05 ±0.07 | -5% | -16% |
| Advanced factory when no metal spot is free | -12% ±6 | -0.06 ±0.07 | -14% | -10% |
| More factories for each extractor | -11% ±6 | -0.27 ±0.07 | -20% | -1% |

- **Every way of going advanced sooner loses games,** as in the three series before it. The rule stays at 28 extractors.
- **The five bad changes hide the base.** A fit of all eight puts the version without any of them at 64%, and with the first three at 76%. Such a fit flatters the
  settings that it picks, so the milestone games are the test.
- **Pacific is lost every time:** 0 of 16. Outreach is won 15 times of 16, and the others run from 25% to 62%.

### Series q2

Settings of m1, plus a fix for fabbers that asked for the same metal spot again and again (G33 in [documentation-gaps.md](documentation-gaps.md)), against Q-Uber,
to 35 minutes. **Stopped after 192 of 384 games:** 13 Land maps, two of them not complete, and no Hybrid map. Answers from PA's developers had shown that Harrow's
squads were set up wrongly, so the next series starts from there. The score wasn't the reason to stop. It was 116-62 with 13 draws (64%), and one game had no
result. The opponents were Queller AI at `54133a68` and AI-Bugfixes at `7fb847b`.

| Change | Score | Lead |
|---|---|---|
| Attack groups from 3 units, not 12 | +16% ±6 | +0.06 ±0.07 |
| Several fabbers build extractors around one place together | +13% ±6 | +0.09 ±0.07 |
| Groups also attack an enemy that is somewhat stronger | +10% ±6 | +0.06 ±0.07 |
| Advanced extractors come before advanced tanks | +7% ±6 | +0.11 ±0.07 |
| Advanced factory only from 34 extractors, not 28 | +6% ±6 | -0.02 ±0.07 |
| All of a big army leaves at once when it is twice the enemy's | +5% ±6 | +0.02 ±0.07 |
| Ships first on a planet without land | +3% ±6 | -0.02 ±0.07 |
| More bots, fewer tanks | -8% ±6 | -0.13 ±0.07 |

- **The version with the first four and nothing else won 9.5 of 10.** Those four are the base of the next series.
- **Small groups help now, and didn't before.** In p10g, groups from 8 units cost 5%. The developers' answers explain it: a threat at any base takes the whole pool
  once a second, so a build that waits for 12 units in the pool seldom sees them.
- **Demi-Mirum (3 of 15) and Hyde (8 of 16) have a lake.** Harrow put 7 to 9 thousand metal into ships there by 12 minutes and 20 to 24 by 17 minutes, half of its
  army, and Q-Uber about one. The ships had nobody to fight. The entry behind it is "Swim Works", which takes an enemy that is beaten on land to be on
  the water. The next series tests a limit on ships that wait.

### Series q3

The four winners of q2 in every version, against Q-Uber, on 12 Land and 12 Hybrid maps, to 35 minutes. 384 games: 257-113 with 14 draws, **69%**.
Land 74%, Hybrid 64%. The opponents were Queller AI at `5f4c3607` and AI-Bugfixes at `33a5833`.

From this series on, a game on a map with one planet ends early when one side has been worth twice the other for two minutes, after the first ten. In 495 earlier
games on such maps that side won 339 of the 340 that weren't drawn. On Orbital maps it won only 171 of 186, so games there play on.

| Change | All | Land | Hybrid |
|---|---|---|---|
| Tanks attack directly, and don't hold at the squad's average range | +7% ±4 | +17% ±6 | -2% ±6 |
| Fewer early fabbers, air fabbers, and scouts | +6% ±4 | +15% ±6 | -2% ±6 |
| Bots in a squad of their own that sidesteps | +2% ±4 | -2% ±6 | +5% ±6 |
| No extractor builds at bases with an enemy near | +2% ±4 | +6% ±6 | -3% ±6 |
| Ships only up to a tenth of the land army, unless the enemy has a navy | +1% ±4 | +3% ±6 | -1% ±6 |
| Anti-air in the squad `Defense`, not `Escort` | +1% ±4 | +7% ±6 | -6% ±6 |
| An attack build that counts the army on the planet, not in the pool | -1% ±4 | +1% ±6 | -2% ±6 |
| Fewer fabbers while the enemy's army is stronger | -1% ±4 | -3% ±6 | +1% ±6 |

- **With the first two and without the third, Harrow won 22 of 24 Land games.** The first two are in every later version.
- **The ship limit is for lakes.** On Demi-Mirum and Hyde, the versions with it scored 47% more than those without (32 games, ±17%). It stays too.
- **Long games are the weak spot.** Of the decided games that ended before 20 minutes Harrow won 216 of 273, and of the later ones 41 of 97. Its units are worth
  about 130 metal each from start to end, and Q-Uber's go from 145 to 300.
- **Pacific was lost 15 times of 16,** and Fractured Islands and Riptide were weak (5.5 and 6 of 16). On planets without room for land factories Harrow opened with an
  air factory, and Q-Uber with a naval one.

### Ships first on water: series pac1 to pac3, and wet4

- **pac1** (Pacific, 16 games): "ships first" was on in 8 games, but only 2 of them opened with a naval factory. Those were the only wins. An advanced naval factory from 14
  extractors lost all 8 of its games.
- **pac2** (8 games): a first repair didn't hold. 6 of 8 opened with an air factory, and one game was won.
- **pac3** (16 games): 11 won. 11 of the 12 that opened with a naval factory, and none of the other 4. The causes are G36 and G37 in
  [documentation-gaps.md](documentation-gaps.md).
- **wet4** (Fractured Islands, Riptide, and Pacific, both seats, 48 games), with those causes repaired. Ships first: **+42% ±12** (lead +0.86 ±0.21). It won
  8 of 8 on Fractured Islands, 6 of 8 on Riptide, and 3 of 8 on Pacific, against 4, 2, and 1. Fewer air fabbers and scouts, and naval factories closer together, made no
  difference.

### Series orb1

The same base on the eight Orbital maps, against Q-Uber, to 40 minutes. 128 games: 57-54 with 17 draws, **51%**.

| Change | Score | Lead |
|---|---|---|
| No second fabber through a teleporter that doesn't ask whether the target has one (`step2=0`) | +9% ±8 | +0.15 ±0.08 |
| Fewer Umbrellas | +7% ±8 | +0.17 ±0.08 |
| A pad also when no metal spot is left at home, only if the enemy there is weaker | +7% ±8 | +0.05 ±0.08 |
| No extractor builds at bases with an enemy near | +4% ±8 | -0.03 ±0.08 |
| Advanced factories also from the 16th factory | +1% ±8 | -0.01 ±0.08 |
| Anti-air in the squad `Defense` | -7% ±8 | -0.11 ±0.08 |
| More factories where no metal spot is left | -9% ±8 | -0.08 ±0.08 |
| Bots in a squad of their own that sidesteps | -9% ±8 | -0.09 ±0.08 |

The first two are in every later version. No setting explains the maps: Basilica 3.5 and EVAK 4 of 16, EVAK-TWO 12 and Roc 10.5. Of the decided games,
Harrow won 26 of the 36 that ended before 20 minutes, and 31 of the 75 later ones.

**Six recorded client games** (Hemlock, EVAK, and Basilica, every unit's position every 25 s) showed why:

- **Q-Uber is on the next planet minutes before Harrow.** On Basilica its pad stood at about 60 s, and an orbital transport had put a fabber on another planet by
  145 s. Harrow's pad stood after 180 s, and it sent an orbital fabber, which costs 1300 and got there at 300 to 410 s. A transport costs 200.
- **Harrow won the three games in which it held another planet when Q-Uber's Commander came there.** In the two losses and the draw it never got a hold.
- **Its army never crossed.** On Basilica 200 to 700 units stood on the first planet while Q-Uber had 50 to 100 extractors on the others. The cause is G39 in
  [documentation-gaps.md](documentation-gaps.md).

### Series sh1: short games with transports

128 games to 800 s on the eight Orbital maps, against Q-Uber, to set up a full-length series. Every version had transports, an army that crosses in small groups, and the
two changes that orb1 kept. Only the lead is read, because few games end in that time.

| Change | Lead |
|---|---|
| Fewer factories for each extractor (0.3, or 0.6 when metal is banked) | +0.20 ±0.09 |
| The pad after 6 extractors and 2 factories, not 3 and 1 | +0.16 ±0.09 |
| No orbital fabber | +0.12 ±0.09 |
| No extractor builds at bases with an enemy near | +0.02 ±0.09 |
| The home teleporter at once, not after 8 extractors | -0.03 ±0.09 |
| More fabbers | -0.06 ±0.09 |
| More fabbers through the teleporters | -0.12 ±0.09 |
| The army doesn't cross in small groups | -0.15 ±0.09 |

At 13 minutes Harrow had 42 extractors on Basilica and Q-Uber 42, where they had 29 and 49 in orb1. On Hemlock it was 29 and 30, not 22 and 25. On Duelist System it was
12 and 29, not 20 and 18. The lead over all maps was no better than in orb1, so only full-length games can say whether transports win more.

### Series orb2: full-length games with transports

Eight changes on the eight Orbital maps against Q-Uber, 40 minutes at most. Stopped at 64 of 128 games, when two changes were clearly bad and the next version
was ready. Every version had transports, small crossing groups, and the later pad of sh1.

| Change | Score | Lead |
|---|---|---|
| No orbital fabber | +13% ±12 | +0.17 ±0.08 |
| No extractor builds at bases with an enemy near | +5% ±12 | -0.05 ±0.08 |
| Fewer factories for each extractor (0.3, or 0.6 when metal is banked) | +4% ±12 | -0.02 ±0.08 |
| The army doesn't cross in small groups | +1% ±12 | -0.11 ±0.08 |
| The army crosses only when the home planet is safer | 0% ±12 | -0.07 ±0.08 |
| Advanced factory from 20 extractors, not 28 | -6% ±12 | -0.07 ±0.08 |
| Attack groups wait until they are a quarter of the army | -23% ±12 | -0.12 ±0.08 |
| Two launch pads that make Avengers | -40% ±11 | -0.18 ±0.08 |

With neither of the last two, Harrow won 11 of 16. With both it won 1 of 16.

**How it lost:** in 14 of the 37 losses Harrow's land army was at least 1.5 times the enemy's when its Commander died.

### Eight recorded games with transports

In the client against Q-Uber, 2026-12-24. The first four ended at 25 minutes at most, the other four at 30.

| Map | Results |
|---|---|
| Duelist System | won at 619 s and 1,043 s |
| EVAK | won at 958 s, drew far ahead |
| Basilica | won at 1,025 s, lost at 1,457 s |
| Hemlock | won at 825 s, lost at 1,512 s |

- **Lasers were there at the end of the lost Basilica game,** the first at about 940 s, and three kill a Commander in about 17 seconds. This page first said that lasers
  beat Harrow at home. That was wrong: by then Q-Uber had 124 thousand metal of land army on Harrow's home planet, and Harrow had 20 thousand.
- **On other planets Harrow keeps losing its first base,** and without a teleporter there its army can't follow. The game opens a request for land units only where the
  enemy outnumbers Harrow or has a Commander, so a planet with 17 enemy extractors and four Dox asks for nothing.

### Why the army stayed at home: scouts that never land, and bases without a teleporter

Series orb3 was stopped after 15 of 128 games, 2026-12-24, because debug games looked much better than it did. Two checks on Basilica against Q-Uber followed:

- **Debug entries and debug logging don't change the result.** The same version with and without each won 2 of 17.
- **The debug games had been lucky.** The versions that won four of four there won 4.5 of 16 when they were played again. One to four debug games only show
  whether a mechanism works, and they aren't counted.

The logs did show what holds Harrow back on Basilica. It wins its home planet at 480 to 700 s, and then its army grows to 90 thousand metal with nothing to fight:

- **Its one scout satellite was in space for most of every recorded game.** Any planet could send it on to the next planet that asked for scouts. So nobody saw
  the enemy Commander on the other planet, and the game never opened the request that lets an army cross. With three satellites, sent only from the planet
  with Harrow's Commander, planets asked for units during most of the time from 360 s on (`recon=3 eyes_stay=1`).
- **The fabber that landed there built extractors and a factory first,** and seldom lived to build the teleporter. With the teleporter first, by a tank fabber,
  there was one on another planet at 420 to 480 s in all four debug games, and in one of them more than 40 units had crossed by 600 s (`gate_first=1 ferry_tank=1`).

### Series orb4: teleporter first, scouts that stay, and lasers

Eight changes on the eight Orbital maps against Q-Uber, 128 games to 40 minutes. The figures are from 125 of them; the other three finished later and are in results.csv.
Harrow won 54%.

| Change | Score | Lead |
|---|---|---|
| The teleporter is the first building on a new planet | +11% ±8 | +0.08 ±0.09 |
| The army crosses only while 1.5 units for each extractor stay behind | +10% ±8 | +0.14 ±0.09 |
| Land production rests while home is won and no planet asks for units | +6% ±9 | 0.00 ±0.09 |
| Umbrellas round the Commander | -1% ±9 | -0.05 ±0.09 |
| Only tank fabbers take a transport | -1% ±9 | -0.08 ±0.09 |
| At most 6 Avengers, not 24 | -2% ±9 | +0.05 ±0.09 |
| An orbital factory and lasers | -6% ±9 | -0.08 ±0.09 |
| Three scout satellites that stay where they land | -13% ±8 | -0.06 ±0.09 |

- **By map, against orb1:** Basilica 11 of 16 (3.5 in orb1) and EVAK 8 (4), but Experiencia 4 of 14 (10 of 16) and Roc 6.5 (10.5). The rest are about level.
- **The teleporter build had a fault that this series still has.** Only one could be under way in the whole game, so with fabbers on two planets the second one went
  without. Letting three be under way was no cure, because the limit isn't for one planet: in three of four recorded games Harrow then had two or three on one planet.
- **Lasers cost most on Roc,** where Harrow won 1 of 8 with them and 5.5 of 8 without: they were bought while the home planet was still fought over.
- **Better scouts may hurt because they work.** With a planet asking all the time, the army left home in groups of three.

### Eight more recorded games

In the client against Q-Uber, 2026-12-24, with lasers, satellites that stay, and (in the second four) an army that gathers before it crosses.

| Map | Results |
|---|---|
| Basilica | drew, lost at 1,392 s |
| EVAK | drew, won at 1,452 s |
| Experiencia | won at 889 s, lost at 1,162 s |
| Roc | won at 1,117 s, lost at 1,202 s |

Series orb5, which tested the same settings, was stopped after 11 of 128 games, because its version had the fault of two or three teleporters on a planet.

**The losses are lost at home, on the ground.** This table has the land army on the planet of Harrow's Commander, in thousands of metal, Q-Uber's first:

| Game | 540 s | 900 s | At the end |
|---|---|---|---|
| Experiencia, lost | 9 v 2 | 37 v 12 | 113 v 4 |
| Roc, lost | 11 v 15 | 14 v 25 | 52 v 24 |
| Basilica, lost | 10 v 4 | 14 v 19 | 91 v 29 |
| Hemlock, lost (earlier set) | 7 v 6 | 20 v 6 | 89 v 7 |
| EVAK, lost (earlier set) | 6 v 5 | 17 v 1 | 25 v 0 |

Harrow was ahead there at 660 s in 8 of the 11 recorded Orbital games that it won. The lasers, the scouts, and the crossings of the last three series all worked on what comes later.

### Ten minutes decide most games

`tools/early.py` fits the result of a game on its state at 600 s: the ratio of extractors, army, factories, advanced factories, aircraft, metal used, power, and
fabbers. On maps that it wasn't fitted on, it puts a won and a lost game in the right order 93% of the time on Land and Hybrid maps (383 games of q3), and 82% on
Orbital maps (318 games of orb1, orb2, and orb4). At 780 s it is 95% and 87%. Extractors weigh most on Orbital maps, the army on the others.

So a series can stop its games at 640 s and read the chance of a win instead of the score. That takes about a quarter of the computing time, and the chance varies
less from game to game. It can't judge a change that works later, so a change that is kept still has to win full-length games. `tools/fact.py` now plays up to 16 changes in
32 versions, without mixing a change with a pair of others.

### Where Harrow's metal goes in the first ten minutes

Harrow earns about 10% more metal than Q-Uber until 540 s, in series q3 and in orb4. But at 540 s finished units hold 86% of what it earned, against 90 to 91% for
Q-Uber. Nine debug games, on maps of all three types, logged what it had stored:

- **No energy, from 180 to 300 s.** At 240 s it had energy stored in only 33% of the checks, and energy covered 90% of the demand in 20%. On Experiencia it had none for
  most of the time from 180 to 540 s, on Hemlock from 240 to 480 s, and on EVAK from 420 to 600 s.
- **Metal thrown away, from 300 s.** The store was more than 95% full in 38% of the checks at 300 s, and in 22 to 35% until 540 s.

The rules have a cause for each. Power stops at 0.9 plants for each extractor even when no energy is left, and only one more factory at a time goes up when metal is
banked. Harrow also has more to feed: 9 fabbers at 240 s, where Q-Uber has 5.4, on as many power plants. A fabber draws 64 to 89 energy for each metal that it
spends, and a bot or tank factory 25.

In 22 recorded Orbital games, Harrow's Commander was building in 61% of the samples from 120 to 240 s, and Q-Uber's in 89%. From 240 to 420 s Harrow's was on an
Umbrella in 21% of the samples and on a power plant in 16%.

### Screen s2: 16 changes to the opening

768 games of 640 s against Q-Uber on 24 development maps, each scored with the chance of a win that its state at 600 s gives. The base was m2a, the version that
reached the Orbital milestone. Each number is the change in that chance, in points, with one standard error of about 2.1 (4.0 on Hybrid, 3.4 on Land, 3.5 on
Orbital maps). The base itself stood at 62%: 57% on Hybrid, 75% on Land, and 55% on Orbital maps.

| Change | All | Hybrid | Land | Orbital | Settings |
|---|---|---|---|---|---|
| A tank factory first | **+6.9** | +11.3 | +5.4 | +4.1 | `first=tank` |
| The Commander builds no advanced extractors | **+6.4** | +2.5 | +13.3 | +3.3 | `deep_com=0` |
| More factories on banked metal, sooner | **+4.9** | +6.4 | +7.0 | +1.3 | `late_m=0.4 late_mex=8` |
| Idle builders assist only with half the energy store full | +3.6 | -0.9 | +6.2 | +5.4 | `lend=0.5` |
| Fabbers stay away from raiders | +1.6 | +6.4 | -3.1 | +1.5 | `calm=250` |
| More factories for each extractor | +0.7 | **+9.5** | +0.8 | **-8.1** | `fac_per_mex=0.45` |
| Fewer radars | -0.4 | +0.6 | -2.7 | +0.9 | `radar_mex=99` |
| Fewer land fabbers | -1.1 | -3.0 | +0.9 | -1.1 | `fab_early=3 fab_free=3` |
| A higher cap on power plants | -1.3 | -1.2 | -1.6 | -1.0 | `pw_cap=2 bal_cap=1.6` |
| Umbrellas only once lasers are seen | -2.3 | -5.9 | -0.9 | +0.1 | `umb_late=1` |
| A later launch pad | -2.3 | -0.8 | -2.2 | -3.9 | `pad_soon=10 pad_sf=3` |
| The Commander builds power when energy is short | -2.4 | -1.2 | -1.1 | -4.8 | `com_pow=0.5` |
| Fewer air fabbers | -3.8 | -4.7 | -0.4 | -6.2 | `air_fab=1 dive=3` |
| More factories while metal is banked | -5.9 | -5.9 | -10.4 | -1.4 | `fac_hot=0.9` |
| Power that follows the number of builders | -8.1 | -8.4 | -5.4 | -10.5 | `pw_work=0.75` |
| Three factories at a time on banked metal | -8.1 | -13.0 | -6.7 | -4.5 | `bank_n=3` |

- **More power is not the cure for the empty energy store.** Each of the three ways to build more of it lost, or did nothing. Changes that use less energy won.
- **The number of factories depends on the number of planets.** More of them helped on Hybrid maps and hurt on Orbital maps, so `fac_alone` now sets a limit of its own
  for systems with one planet.
- **Noise is as large as the table says.** Changes that can't matter on Hybrid maps, such as the launch pad and the Umbrellas, still show up to 6 points there.

An earlier screen, s1, was stopped after 102 games to make room for this one. Nothing in it was clear (errors of 4.8 points).

The new base, **m2b**, is m2a with the first four changes and `fac_alone=0.45`.

### Eight recorded openings of m2b

Eight openings to 660 s, in the real client, on Experiencia, Haze, Hemlock, and Skaro. Fabbers and factories were as busy as Q-Uber's. The Commander was not:

| Time, s | Harrow: building | walking | still | Q-Uber: building | walking | still |
|---|---|---|---|---|---|---|
| 120 to 240 | 53% | 31% | 16% | 81% | 9% | 9% |
| 240 to 360 | 55% | 32% | 13% | 79% | 18% | 3% |
| 360 to 480 | 49% | 37% | 14% | 74% | 20% | 6% |
| 480 to 600 | 27% | 39% | 34% | 71% | 20% | 10% |

It walks because each entry takes the site nearest to the main base, not to the builder. It stands still because its extractor entry ends at 8 extractors and its power
entries at their caps, and because it assists only with energy banked. Three options now deal with that: `com_near`, `com_mine`, and `lend_com`.
Eight more openings on the same maps, with all three on (45, 20, and 0.1), changed little: 53%, 67%, 35%, and 42% building in the same four periods.

### Screen s3: 16 more changes, on m2b

The same 768 games as s2, with m2b as the base. It stood at 73%: 69% on Hybrid, 84% on Land, and 67% on Orbital maps, against 57%, 75%, and 55% for m2a. One
standard error is 1.9 points, and no change passed 1.5 of them. So m2b stays as it is for full-length games.

| Change | All | Hybrid | Land | Orbital | Settings |
|---|---|---|---|---|---|
| Attack with 5 units, not 3 | +2.2 | +6.0 | +0.2 | +0.4 | `att_min=5` |
| Fewer fabbers on extractors at a time | +1.7 | -0.6 | -0.4 | +6.1 | `mine_n=6` |
| More Infernos | +1.4 | +4.4 | -1.8 | +1.7 | `inferno=0.35` |
| More Sparks | +0.9 | +5.0 | -1.8 | -0.6 | `spark=0.9` |
| Fewer air factories | +0.6 | +2.7 | -1.8 | +0.9 | `air_more=0.2` |
| Attack stronger enemies too | +0.6 | -1.7 | 0.0 | +3.6 | `beh_band=1.6 beh_host=3` |
| More land fabbers | -0.1 | +0.1 | -0.4 | +0.2 | `fab_early=5 fab_free=5` |
| Idle builders assist only with the energy store nearly full | -0.2 | +1.7 | +0.9 | -3.3 | `lend=0.9` |
| Still more factories with one planet | -0.3 | -0.8 | -3.7 | +3.6 | `fac_alone=0.6` |
| Less power | -0.6 | +0.6 | -4.2 | +1.7 | `pw_mex=0.42 pw_cap=0.7` |
| Fewer factories on banked metal | -1.1 | -2.1 | -1.3 | +0.3 | `fac_hot=0.45` |
| Two power plants in the opening, not three | -1.4 | -1.8 | -0.6 | -1.7 | `open_pw=2` |
| More bots | -2.4 | -5.5 | +0.9 | -2.6 | `heavy=0.6` |
| A lower `neural_data_mod` | -2.6 | -2.4 | -0.4 | -5.0 | `neural=0.7` |
| More towers | -2.6 | -0.5 | -2.6 | -4.7 | `tower=0.1` |
| Late factories at 25% metal | -2.6 | -3.1 | +2.1 | -6.8 | `late_m=0.25` |

### The middle game: why m2b loses long games

In the 144 games against Q-Uber, m2b won 81 of the 90 that ended within 20 minutes, and 17 of the 54 longer ones:

| Length | Land | Hybrid | Orbital |
|---|---|---|---|
| Up to 15 minutes | 11 of 12 | 12 of 12 | 13 of 14 |
| 15 to 20 minutes | 22 of 26 | 12 of 15 | 11 of 11 |
| Longer | 3 of 10 | 6 of 21 | 8 of 23, a draw counted as half |

In 23 of the 45 losses its army was worth more than 1.2 times Q-Uber's at 15 minutes. So it leads, doesn't finish, and is outgrown.

- **It has no advanced economy.** The rule waits for 28 extractors, and raids keep it near 20. In the lost games on Clutch II, Kelvin, and Skaro it had no
  advanced factory until 20 minutes or later, and no advanced extractors. Q-Uber had 5 to 11 advanced extractors by 16 minutes, and spent about 1.3 to 1.5 times
  as much metal by 24.
- **Even when the rule passes, the factory comes late.** In a debug game on Skaro only two fabbers could start it, and both were away on `AreaBuild` rounds of extractors
  for about two minutes. With two helpers it then took about five minutes to build.
- **It never has more than about 9 fabbers.** Q-Uber has 13 to 16 by 15 minutes.

Five options deal with that: `age`, `mine_tank`, `adv_lo`, `deep_com` from the tenth factory on, and a higher `fab_max`. Their screen stops games at 25 minutes. The state
then, with the income of both sides added, puts a won and a lost game in the right order 98% of the time on Land and Hybrid maps, and 94% on Orbital maps (games that were
still on, 91 and 171).

The long losses on Land and Hybrid maps look alike. Both sides are level at 10 minutes. From 10 to 15 minutes Q-Uber then puts 12 thousand metal in extractors, and
Harrow 3 thousand. Neither side wastes metal (92 to 95% of it is spent), and both lose about as much. Harrow's income stays at 170 to 215 metal a second from 11
minutes on, while Q-Uber's reaches 240 to 270 at 18.

### Screen s6: 16 changes to the middle game

768 games on the 24 development maps, stopped at 25 minutes, with m2b as the base (without entries that can never pass). A game that had ended counts as won or lost, and one
that was still on with the chance that its state gives. One standard error is 3.2 points for all maps, and 5.3 to 5.8 for one type.

| Change | All | Hybrid | Land | Orbital | Settings |
|---|---|---|---|---|---|
| Extra factories on banked metal stop at 16 factories, not 45 | +4.0 | +7.8 | +7.9 | -3.8 | `late_cap=16` |
| Ships only up to 4% of the land army on lakes | +3.5 | +5.4 | +6.0 | -1.0 | `lake=0.04` |
| The Commander builds near itself, and always has something to do | +3.2 | **+10.2** | +0.1 | -0.8 | `com_near=45 com_mine=20 lend_com=0.1` |
| Bombers attack in groups of 10, not 20 | +1.0 | -1.5 | -0.7 | +5.2 | `rain=10` |
| Attack with 5 units, not 3 | +0.9 | -0.6 | -1.3 | +4.8 | `att_min=5` |
| Up to 14 fabbers | +0.5 | -0.3 | +5.8 | -4.0 | `fab_max=14` |
| Fabbers stay away from raiders | -0.5 | -5.3 | +4.3 | -0.5 | `calm=250` |
| Half as many advanced fabbers | -0.8 | +0.3 | +1.1 | -3.6 | `hands2=2` |
| More towers | -1.7 | -5.1 | +2.0 | -2.1 | `tower=0.12` |
| An advanced factory from the 12th factory on, whatever the extractors | -2.9 | -4.4 | -1.0 | -3.4 | `age=12` |
| The middle attack group forms at 16 units, not 28 | -3.0 | -9.8 | +10.0 | -9.1 | `att_mid=16` |
| The Commander builds advanced extractors from the 12th factory on | -3.6 | -7.5 | -1.3 | -1.8 | `deep_com=12` |
| At least five helpers on an advanced factory | -4.8 | -7.4 | -2.9 | -4.2 | `adv_lo=5` |
| Fewer fabbers on extractors at a time | -5.3 | -4.9 | -7.0 | -4.0 | `mine_n=6` |
| A tank fabber stays free of `AreaBuild` | **-6.7** | -4.4 | -2.5 | -13.3 | `mine_tank=1` |
| Advanced factories from 16 extractors, not 28 | **-19.6** | -18.9 | -22.5 | -17.3 | `adv_mex=16` |

- **An earlier advanced economy loses.** All five options for it lost, and the one that brings it soonest lost most. Q-Uber's advanced extractors in long games are
  a result of its lead, or Harrow can't afford them while it still attacks.
- **Three changes go into the next version for one-planet maps:** `late_cap`, `lake`, and the Commander's three.
- `mine_n=6` gained 1.7 points in s3 and lost 5.3 here, and `att_mid` helps on Land maps as much as it hurts on the others. So a result below about 6 points
  needs a second look.

Screen s5 was the same list and isn't counted: it ran with the runner's `--adj 1`, which ends a game at about 11 minutes in favour of the side that is ahead.

### Slow openings on some starts

By map and seat, the metal that Harrow has spent at 240 s, over what Q-Uber has, runs from 0.74 to 1.48 in s6. Where it is below 0.95, Harrow wins little: none of 16 games
on Meso from the first seat, and 7.5 of 32 on Bayrange.

- **Meso, first seat:** the first site with room for a tank factory is 128 units away, so the factory stands at about 64 s, and Q-Uber's, 50 units away, at 37 s. Entries that
  ask for a site near the Commander must have a higher priority than the plain one: with the same priority the AI picks one at random. That raised 0.74 to 0.86 to 0.91.
- **Bayrange:** a tank factory has no room at the start and a bot factory has, but Harrow asked for an air factory next. With the bot factory as the second choice, two openings
  stood at 0.94 and 1.08, against 0.91 and 0.94 before.
- **Elsewhere a nearer site changes nothing:** one opening from each seat of the 16 Land and Hybrid maps came out at -0.02 on average.

The options are `open_near` and `open_alt`, and screen s7 plays them in full games.

### On water maps, land units have nothing to shoot at

On Riptide, from the second seat, Harrow won 2 of 16 games of s6. At 900 s it held 12 thousand metal of land units there and 3 of ships, and Q-Uber no land units and 21 of
ships. Two options deal with that: `dry` stops land production past a guard while the enemy's navy is the stronger one and it has almost no land army, and
`sea_max` with `sea_share` allows more naval factories.

### Long Orbital games: the Commander dies at home while Harrow holds other planets

m2b won 31 of its 48 Orbital games against Q-Uber, the last of them at 1538 s. Of the 15 that it lost, 10 ended with 13 or more of its factories standing, and in 6 its
land army was the larger one, for example 389 thousand metal against 62 on Basilica. Seven ended without a launch pad.

Four games on EVAK and EVAK-TWO were recorded in the client, with every unit's planet (`state-orblong`), and four more were logged with probes:

- **The home planet falls on the ground.** In both recorded losses, on EVAK, Q-Uber's land army there grew to 30 to 41 thousand metal, against less than 3 of Harrow's, and stood
  round Harrow's Commander when it died. In one of them Harrow had 29 extractors and 16 factories on a second planet that the enemy had almost left.
- **Q-Uber's Commander changes planets.** It moved in all four games, and was on all three planets in two of them. Harrow's never left home: no entry moved it.
- **A lost pad doesn't come back.** Its entry asks for a planet without Harrow's presence, and once every planet is held there is none. Then there are no more Avengers.
- **The last planet stays closed.** On EVAK, Harrow's fabber lands there after Q-Uber has settled, and dies or builds nothing. Without a teleporter there no army can follow.

Four options deal with that, all off by default: `com_away` moves the Commander through a teleporter while `WantCommanderOffPlanetByTeleporter` is true and the enemy's army is
that many times Harrow's, `pad_back`, `umb_com`, and `ferry_2`, which sends an advanced fabber across. In eight debug games with `com_away=1.2 pad_back=1 umb_com=6`, four of
them with `ferry_2=1`, Harrow won 6 and drew 2 at 40 minutes, on EVAK, EVAK-TWO, and Basilica, where m2b won 9 of 18.

### Series o7: eight changes to long Orbital games

128 whole games on the eight Orbital development maps against Q-Uber, one seat for each version and map. All 16 versions together won 67%. One standard error is 7.3 points,
so only the largest effects say much.

| Change | Score | Settings |
|---|---|---|
| Up to 48 Avengers, not 24 | +9.7 | `sky=48` |
| The Commander leaves a home that is being lost | +5.9 | `com_away=1.2` |
| Land units stay home below 0.75 for each extractor, not 1.5 | +3.5 | `cross_keep=0.75` |
| A lost launch pad comes back | +2.8 | `pad_back=1` |
| Up to six Umbrellas near the Commander | +0.3 | `umb_com=6` |
| Attack with 5 units, not 3 | -0.3 | `att_min=5` |
| An advanced fabber crosses too | **-9.7** | `ferry_2=1` |
| Four transports, not two | **-12.2** | `ferry=4` |

- **EVAK is the weak map:** 2 of 16. The others run from 10 of 16 to 15 of 16.
- **There a land army doesn't decide the game.** Of 17 games on EVAK and EVAK-TWO in which Harrow had at least 2.5 times the enemy's land army at 20 minutes, it lost 13.
  In one it had 232 thousand metal of land units against 53 at 30 minutes, and lost 3 minutes later.
- **Harrow never has an advanced factory on EVAK.** The entry asks for 28 extractors on one planet, and the planets there have 32, 40, and 27 metal spots, with an enemy on
  them too. So it gets no unit cannon and no advanced tanks, while Q-Uber has 4 to 14 advanced factories. The option `poor` opens the advanced factories where a
  builder finds no free metal spot, and on a planet that is won.

### Screen s7: 16 changes on Land and Hybrid maps

512 games on the 16 Land and Hybrid development maps, stopped at 25 minutes, with m2b as the base. Harrow stood at 75% over all versions: 66% on Hybrid maps and 84% on Land.
One standard error is 3.5 points for all maps, 5.5 for Hybrid, and 4.3 for Land. Six changes are second looks at s6.

| Change | All | Hybrid | Land | In s6, Hybrid and Land | Settings |
|---|---|---|---|---|---|
| Fabbers stay away from raiders | +6.8 | **+10.5** | +3.1 | -5.3, +4.3 | `calm=250` |
| Advanced factories from 40 extractors, not 28 | +5.1 | +7.0 | +3.2 | | `adv_mex=40` |
| The middle attack group forms at 16 units, not 28 | +3.7 | +4.0 | +3.5 | -9.8, +10.0 | `att_mid=16` |
| Extra factories on banked metal stop at 16 factories, not 45 | +2.7 | -0.5 | +5.9 | +7.8, +7.9 | `late_cap=16` |
| Nothing: a mistake kept `dry` off | +2.1 | +6.4 | -2.2 | | `dry=0.35` |
| Fewer advanced fabbers on extractors at a time | +1.4 | +0.4 | +2.4 | | `deep_n=3` |
| The Commander builds near itself, and always has something to do | +0.7 | -1.4 | +2.8 | +10.2, +0.1 | `com_near=45 com_mine=20 lend_com=0.1` |
| The middle group attacks an enemy up to 1.2 times as strong, not 2 times | +0.5 | -2.0 | +3.0 | | `beh_host=1.2` |
| Fewer air factories | -0.4 | +0.4 | -1.2 | | `air_more=0.2` |
| At most 18 factories from income, not 26 | -0.6 | -0.4 | -0.8 | | `fac_max=18` |
| Up to 14 fabbers | -1.2 | +4.2 | -6.6 | -0.3, +5.8 | `fab_max=14` |
| Up to nine naval factories | -2.2 | -0.4 | -4.1 | | `sea_max=9 sea_share=0.7` |
| Ships only up to 4% of the land army on lakes | -3.3 | -4.9 | -1.8 | +5.4, +6.0 | `lake=0.04` |
| More fabbers on extractors at a time | -7.0 | -5.7 | -8.2 | | `mine_n=14` |
| More Infernos | -7.5 | -4.2 | -10.8 | | `inferno=0.35` |
| The first factory near the Commander, bots where tanks have no room | **-10.8** | -8.4 | -13.3 | | `open_near=90 open_alt=1` |

- **The nearer first factory loses,** on 12 of the 16 maps. It brings the factory forward on Meso, and Meso itself lost 19 points (±23). The cause isn't known.
- **Each step away from advanced factories has helped again:** 14, 20, 28, and now 40 extractors.
- **`dry` did nothing here.** `build.py` cut its 0.35 to 0, because its default was a whole number, so both halves of the games are the same version. The figures in that
  row are chance, and a measure of it: among them is +44 on Bayrange, with an error of ±13. So an effect on one map says little, however large. `build.py` now
  refuses such a setting. No earlier series had one.
- `mine_n` is best at 10: 6 lost 5.3 points in s6, and 14 loses 7.0.

**The next version, m2c,** takes what helped in one screen and didn't hurt in the other: `calm`, the Commander's three, and from o7 `sky`, `com_away`, and `pad_back`. The
limits of 16 factories and 40 extractors count only where there is no other planet (`late_one`, `adv_one`), because on Orbital maps they lost or weren't tested.

### Gas giants

Of the ladder's Orbital maps five have a gas giant, and three of those are in the `accept` pool. The development pool `space` has none, and m2b has no entry for one. m2b
won 8 of 8 on Ribbon and Superbowl, where the enemy shares the only other planet: those games ended after 13 to 20 minutes, before a gas giant pays. The option `gas` sends an
orbital fabber there to build Jigs. In four test games the first stood at about 9 to 10 minutes.

### Separate starting planets

m2c against Q-Uber on `space2` and on the two gas giant maps Ribbon and Superbowl, from both seats, 20 games. The logs give the planet on which each army starts:

| Start | Maps | Won-lost |
|---|---|---|
| Both on one planet | Styx, Ribbon, Superbowl | 6-0 |
| Each on its own planet | Annihilator, Zaphod, Gaf, Monday Night, Pax, Piratical, Demon's Den | **0-14** |

- **Harrow arms for a battle that doesn't happen.** At 480 to 720 s it has 14 to 50 thousand metal of land army and Q-Uber has 1 to 10. That army can't leave: the enemy's planet
  has no teleporter that it can use. Harrow gets to 40 to 60 extractors and almost no advanced ones, because it asks for 28 on one planet first.
- **Q-Uber wins from orbit.** Its first advanced factory stands at about 500 s and its orbital factory at about 700. Orbital lasers follow from 690 to 840 s with 20 to 50 Avengers, and
  4 to 20 lasers kill the Commander at 1068 to 2345 s.
- **The development pool hid this.** In almost all games on `space` both armies start on one planet.

What was tried on the seven maps, on 2026-12-25:

| Change | Settings | Result |
|---|---|---|
| A raid: an orbital fabber raises a teleporter on the enemy's planet | `raid=3 raid_army=20 raid_mex=10` | 1-9, and 0-2 with `cross_calm=1`, then stopped. The teleporter stands at 640 to 1400 s, and hardly any army comes through |
| Umbrellas that see an enemy who comes from space | `umb_sky=1 umb_com=4` | needed (m2c built none in 14 games), not enough: about 1-8 with two settings, then stopped |
| A quiet home: while the enemy lives elsewhere, no more land army than holds the planet, and more fabbers, extractors, and ferries | `quiet=0.15 rest_army=15 rest_fac=5 rest_mex=0.6 quiet_fab=36 quiet_mine=14 far_mine=16 quiet_adv=20 ferry=4` | income at 950 s 752 metal a second, against 402 for m2c and 650 for Q-Uber |
| The same with an orbital factory, lasers, and Avengers | `yard=1 yard_max=6 lasers=40 laser_go=10 escort=3` | about half of the games won, up from 0-14. Most wins come from the larger economy, not from the lasers |

**Why the lasers fail, first look.** In recordings 20 to 40 orbital lasers hover for 5 to 10 minutes over the enemy's planet, 200 to 1,300 from the Commander, and enemy fighters shoot them. A test
bench found the cause: a copy of the runner in which a script puts chosen units on the map. Twelve lasers and 40 Avengers over the enemy's planet killed the Commander in none
of about 24 games, and with two land fabbers of Harrow's on the ground near them in 10 of 12 games. Why isn't known ([gap G44](documentation-gaps.md)). Harrow's own strike force, sent from home against four Umbrellas and 20 fighters, killed the Commander in 2 of 12 games within ten minutes.

**A nuclear strike needs no base there.** One missile takes 10,890 of a Commander's 12,500 health, so two at once kill it, and in 50 games on these maps Q-Uber almost never had an
anti-nuke. On the bench two launchers put at Harrow's home at 290 s killed the Commander by 900 s in 6 of 12 games, and in 10 of the 12 the first strike took 31 to 45 structures. Both missiles must be
ready at the same moment, or the first goes alone ([gap G45](documentation-gaps.md)).

**In whole games the launchers lose** (`nuke=2` or `nuke=4 nuke_mex=30`, seven games each, and `nuke=4` without the orbital factory): 3-18, where the same version without them had won
6 of 15. The first launcher stands at 755 to 1230 s, so the first strike comes after 1,100 s, and by then Q-Uber has an anti-nuke in 18 of 21 games. The metal for them is missing elsewhere.

**Where the growth stops.** From 300 to 600 s the store of 1,500 metal is over 30% full in most checks while 60 to 70% of the fabbers and the Commander have nothing to build, and from 700 s on
metal is short. Harrow's third advanced extractor stands at 901 s (median of 33 games), Q-Uber's at 661. With the Commander on advanced extractors at a quiet home (`quiet_com=10`)
income at 960 s was 710 and 653, against 561 and 613 without (seven games each, to 1,000 s).

**Unit cannons raid well and don't decide games.** On the bench, three cannons at Harrow's home at 290 s that fire 16 Sparks a load killed the Commander by 900 s in 3 of 6 games. With Slammers or
Dox they killed it in none of 6 each, with a fabber in each load in 2 of 6 (Sparks) and 1 of 6 (Slammers), and without cannons it died in 1 of 6. In whole games (series c1, seven each) three cannons,
six cannons with fabbers, and six cannons with `quiet_adv=12` won 2 each: 6 of 21. The first cannon stands at 690 to 990 s.

**A teleporter on the enemy's planet and 60 Sparks at home at 400 s aren't enough either:** 2 kills of 18 by 800 s, at 440 and 513 s, and none of 6 with three scouts that show where the Commander is. In
some games the far teleporter is lost before the army comes, in some the army goes to a third planet, and in the rest 40 or more arrive and die. Whole games have neither at 400 s. With 200 land units
at home at 700 s and a teleporter 400 from the enemy Commander, no game of 6 was won by 1,000 s, and with ten lasers, 20 Avengers, and that teleporter one of 6. So this wasn't built.

**How Harrow dies there.** Eight recorded games of `d2` (the quiet home with cannons, more Umbrellas round the Commander, and an anti-nuke). In all three losses looked at, an orbital
fabber of Q-Uber's raised a teleporter on Harrow's home planet, 450 to 850 from the Commander, and 75 to 750 land units came through it. Q-Uber tries this all the time: 32 such teleporters in seven games,
the first at 280 to 630 s. Most fall before anything comes. Harrow has 60 to 100 land units at home and starts for the teleporter within 15 s of seeing it, but they need two minutes to cross the planet
([gap G48](documentation-gaps.md)). Its Avengers kill an orbital fabber within 30 to 60 s, and the teleporter takes 22 s to build. Harrow's own wins in these games came from orbital lasers, once
an orbital fabber of its own stood on the enemy's planet.

**More Umbrellas against such landings** (`umb_net=16 umb_gap=200 sky_free=4`, series e1, seven games each, one of them stopped early): 2 wins of 7, and the same version without them 2 of 7.

**Why the lasers fail, second look.** With `probe=1` and `debug` on, the AI's own tests show what it sees over the enemy's planet. In the games where 12 lasers hover, their main base there is Active,
their group forms and disbands at each check, and `CanAttackWithPoolUnits` hardly ever passes: for a moment in all eight logged games with a kill, and in eight of the other 28. The cause isn't known. One idea was wrong: that the
AI had put its base at the planet's centre, as it does by mistake where every spot is under threat. From the centre every structure is one radius away, so counts within growing ranges would all jump at the radius. In 12
games on six maps they rise step by step from 200 to 550, on planets with a radius of 250 to 510: the base stands on the ground.

What a script put on the ground 13 to 15 s before the lasers, for 12 lasers and 30 Avengers over the enemy's planet:

| At | What came first | Commanders killed |
|---|---|---|
| 200 s | nothing | 3 of 30 |
| 200 s | two land fabbers | 9 of 24 |
| 200 s | nothing, with Avengers in the laser group | 1 of 6 |
| 200 s | two land fabbers, with Avengers in the laser group | 2 of 6 |
| 200 s | nothing, with the task `Nuke`, `Scout`, `OrbitalRecon`, `Patrol`, or `GiveUp` in place of `OrbitalLaserAttack` | 0, 0, 0, 1, and 0 of 6 |
| 700 s | nothing | 0 of 6, twice |
| 700 s | three fabbers | 1 of 6, twice |
| 700 s | a teleporter | 0 of 6, twice |
| 700 s | three solar arrays | 1 of 6, then 0 of 6 |
| 700 s | a bot factory | 1 of 6 |
| 700 s | two power plants | 0 of 6 |
| 700 s | a teleporter and fabbers | 1 of 6 |
| 700 s, far side of the planet | nothing, three fabbers, a teleporter with fabbers, a teleporter with two orbital fabbers | 0, 0, 0, and 2 of 6 |

So fabbers on the ground help at 200 s and hardly at 700, when Q-Uber has fighters and Umbrellas. In the first runs of 700 s the script put them down after the lasers, in the second before.

**Most lasers never get to the enemy's Commander.** In six whole games with these probes to 1,700 s (two wins and four draws) they answer the request of a third planet first and stay there: on
Piratical 39 of them stood idle over a third planet. The option `onward` sends lasers on from such a planet once `onward` of them are in the pool. With `onward=1` nearly all
of them reach the enemy's Commander, and it changes nothing: no win in six games (three losses), against none in six without (two losses). 8 to 24 lasers stay over that planet for minutes and
are shot down. In one game on Zaphod Harrow had twice Q-Uber's extractors, lost 84 thousand metal of lasers, and didn't finish. `onward` is off.

**Screen s8** (112 games to 1,500 s on the seven maps, each a mix of eight changes to the quiet home): one map counts as one block, and a game still open at 1,560 s counts half. The base has no orbital factory and no
cannons.

| Change | Settings | Score | Income against Q-Uber's | Wins with, without |
|---|---|---|---|---|
| Unit cannons | `quiet_cannon=6 volley=spark cannon_all=12` | +0.11 ±0.05 | +14% ±19 | 5, 0 |
| The first advanced factory after 12 extractors, not 20 | `quiet_adv=12` | +0.05 ±0.05 | +23% ±19 | 4, 1 |
| Avengers go when any enemy orbital unit is known | `sky_free=4` | 0.00 ±0.05 | -28% ±19 | 2, 3 |
| Smaller groups cross | `cross_keep=0.4 cross_go=12 cross_home=30` | -0.02 ±0.05 | +1% ±19 | 3, 2 |
| An Umbrella net | `umb_net=16 umb_com=6 umb_gap=200` | -0.04 ±0.05 | -29% ±19 | 1, 4 |
| A larger army at the quiet home | `rest_army=40 rest_mex=1.2` | -0.05 ±0.05 | -14% ±19 | 2, 3 |
| An orbital factory | `yard=1` | -0.05 ±0.05 | -26% ±19 | 1, 4 |
| More fabbers on extractors | `quiet_mine=24 far_mine=28` | -0.07 ±0.05 | -41% ±19 | 2, 3 |

Of the 112 games Harrow lost 35 and won 5 within 1,500 s. In all losses that were looked at Q-Uber has two to a hundred times Harrow's land army when the Commander dies, and at least one teleporter. Annihilator is the
worst map (10 of 16 lost).

**Bombers against a teleporter on the home planet.** On the bench, an enemy teleporter was put on Harrow's home planet at 800 s, 750 from its Commander, with 100 extra tanks at Q-Uber's home. Six maps each:

| Harrow also gets, 15 s earlier | Seconds until the teleporter fell (six maps) | Lost by 1,200 s |
|---|---|---|
| nothing | 10, 93, 112, 245, 328, 358 | 1 |
| 12 bombers (too few to start: the attack asked for 20) | 10, 63, 84, 107, 108, 235 | 0 |
| 24 bombers | 10, 11, 24, 34, 102, and one game not finished | 0 |
| 3 orbital lasers | 53, 63, 104, 110, 147, over 398 | 0 |

Harrow builds no bombers at a quiet home. The options `quiet_bombs=14` and `rain_home=6` keep 14 there, and they attack from six on. With them, and nothing extra, the teleporter fell after 11, 22, 32, 53, 137,
and 474 s (one loss by 1,300 s).

**The same is why Harrow's own teleporters fail.** One put on Q-Uber's planet at 900 s, 800 from its Commander, with 200 more tanks at Harrow's home, fell within 21 s in four of six games, and
after 43 and 176 s in the others. In the samples Q-Uber has 12 bombers at 600 s and 32 at 1,080 (means of 74 games). Two or four Anchors over the teleporter live for 200 s and more, but the teleporter still falls after 42 s (median of 12).

**Whole games with these options** (to 3,600 s with the counted draw rule, seven maps, both seats, all stopped early because the logs showed a fault in the base that they share):

| Series | Settings on top of the quiet home | Won-lost |
|---|---|---|
| t1 | `quiet_adv=12 quiet_bombs=14`, without cannons, with cannons, with cannons and `yard=1 yard_mex=40` | 0-4, 1-2, 2-1 |
| t2 | with `rest_bank=0.4` as well: cannons, cannons and yard, and those with `quiet_fab=22` | 0-3, 3-3, 1-4 |
| t3 | with `rest_bank=0.4 umb_rich=16 sky_rich=120 cannon_rich=12` as well, yard at 40 extractors, the same with a raid once 150 land units stand at home, yard at 25 | 4-5, 4-5, 2-7 |

- **t1: metal unused.** From about 1,080 s on Harrow spent 27 to 60% of the metal that it made, and Q-Uber 65 to 80%: the caps of the quiet home stopped factories and units while the store was full. `rest_bank` lifts them.
- **t2: too few defences.** Harrow died with 700 to 3,300 idle land units at home, four Umbrellas, and up to 48 Avengers against 2 to 24 lasers and up to 16 Omegas. The `_rich` options build more of them from banked metal.
- **t3: too early.** On Monday Night Harrow built 17 Umbrellas with nine extractors, since a store of 1,500 metal is soon 40% full. `rich_mex` lets banked metal go to them only from so many extractors on.

**The pause at 16 extractors, and its cause.** In all 11 debug games on five maps Harrow founds no new base on its home planet for 105 to 191 s, somewhere between 137 and 467 s, and builds next to no extractor in that time. Q-Uber
has no such pause. Tests that only log, for each check of a fabber and each base, showed why, in four games on Gaf and Zaphod: in the pause one of 15 to 19 bases has an open metal spot (two to five of 16 in one game), and the fabbers can
reach it. But they are at work on power, factories, the first advanced factory, and Umbrellas, whose builds stood above the extractors. As long as a base has half of its spots free the
AI founds no other, so one spot that nobody takes stops the growth of the whole planet ([gap G51](documentation-gaps.md)). In the eight recordings of `d2` Harrow's fabbers spend 9 to 13% of their time on extractors from 240 to 420 s, and 17
to 32% on power. Q-Uber's spend 13 to 31% on extractors.

Short games on the seven maps from both seats (14 each, to 560 s; the first two rows are 6 games on three maps, to 520 s). Extractors, means:

| Version | at 330 s | at 450 s | at 510 s | Q-Uber at 510 s | Longest pause |
|---|---|---|---|---|---|
| the base of t3 | 13.8 | 16.7 | 21.5 | 26.3 | 116 s |
| the same with `mine_area=0`, `quiet_mine=0 far_mine=0`, `ferry=0`, `lend_n=1` | 13.3 to 14.5 | 16.7 to 17.5 | 19.8 to 22.8 | 23 to 28.3 | 126 to 159 s |
| `rich_mex=40` | 16.4 | 21.2 | 25.6 | 29.3 | 148 s |
| `rich_mex=40 umb_mex=16` | 16.1 | 21.9 | 28.0 | 28.1 | 142 s |
| **`rich_mex=40 umb_mex=16 mine_up=60`** | 18.8 | 31.5 | **38.7** | 26.4 | 72 s |
| the same with `quiet_adv=20` | 19.1 | 32.1 | 37.4 | 27.1 | 66 s |
| m2c | 17.5 | 25.8 | 30.4 | 27.8 | 118 s |

`mine_up=60` puts the extractor builds above factories, Umbrellas, and launch pads, and below the power emergencies.

**Whole games with this economy** (series t4: t3's settings with `yard_mex=40 rich_mex=40 umb_mex=16 mine_up=60`, seven maps, both seats, to 3,600 s): 4-8. Two of the 14 games are void, because one side's
Commander never got an order. Harrow has the larger economy at 600 s in nearly all of them, and still loses. On Gaf it lost at 1,872 s with 201 extractors, 2,900 land units, and 40 lasers against 21 extractors and 440 land units. Two
recorded games of the same version show what its lasers do. On Monday Night and Demon's Den they get to the enemy's planet in groups of 5 to 23 and the enemy's Commander lives on. The one on Demon's Den was read more closely: they hover
885 to 1,211 from the Commander from 1,047 s to the end of the reading at 1,529 s, and are shot down. The land army stays at home.

Three changes that were meant to make the early economy cheaper were to be tested in a series to 930 s: extra launch pads only from 40 extractors on (`pads_mex=40`), fewer fabbers for each extractor (`quiet_fab_r`), and few Avengers
at first (`sky_mex`, `sky_lo`). The series was stopped during the first of them, so none of them is measured. All are off.

On Land and Hybrid maps `mine_up=60` doesn't help: m2c with it won 13 of 16 and 12 of 16 against Q-Uber, and m2c without it 15 of 16 on Land.

**Planet engines end these games.** The Queller docs report from the engine's source that the AI flies a planet by itself once it holds the thrust. Two bench games on 2026-12-25, one of each kind, agree: a script gave Harrow two Halleys
on Zaphod's moon at 302 s, and Q-Uber's Commander was dead at 328 s. On Pax two Halleys on Harrow's own home planet at 700 s did the same by 730 s, and Harrow's own Commander lived, so it must have
left first. How it left wasn't read. A Halley costs 40,000 metal, and a planet needs one to five of them (`required_thrust_to_move`). Q-Uber built none in 50 games on these maps.

So Harrow has options for them, off by default:

- `halley=N`: from N extractors on every planet together, on a planet that can be moved and has neither Commander, an advanced factory, a crew of `halley_crew` advanced fabbers, `halley_basic` basic ones, and the engines. One
  planet at a time. A wall, built only at a quiet home, tells the other planets that the enemy lives elsewhere: no test sees that from there.
- `halley_home=N`: the same at home, from N extractors there on, if Harrow also holds another planet. The Commander leaves when the engines are done.
- `halley_works=N`: the advanced factory at such a home from N extractors on. `halley_save=1`: no lasers, cannons, or land units for other planets while an engine is under way.

First whole games: Medea won at 1,279 s and EVAK-TWO at 1,513 s, each at once after the last engine. On Pax the second engine wasn't done when Harrow lost at 1,361 s.

**Engines on eight maps** (series h6-a: t4's settings with `halley=30 halley_home=20 halley_save=1 halley_works=14 halley_basic=12 halley_crew=3`; Pax, Medea, EVAK-TWO, Styx, Marshall's Artifice, Zaphod, Monday Night,
and Piratical, both seats, to 3,600 s): 6-9, one game not finished. The control without engines was stopped after nine games, 5-3 and one not finished, because the PC ran out of memory.

- **Engines on a third planet win.** Three of these games, and three of the five before them, were won 13 to 160 s after the last engine stood. In all six it stood on an asteroid, a moon, or a third planet.
- **A planet that hits the wrong target costs the game.** On Medea and Monday Night Harrow launched its own home while nothing of its own had seen the enemy Commander for minutes. The planet flew into the enemy's economy, the
  Commander was elsewhere, and Harrow lost both games later. No game was won with engines at home, so the next tests leave `halley_home` out. `halley_see=1`, not tested, holds the engines at home back until the enemy Commander's
  planet is known.
- **Q-Uber builds engines too,** in four of these games, first at 1,800 to 2,671 s.

**Harrow's Commander dies alone.** Seven recorded losses on separate starts (four of t4's version, three of `d2`) were read for their last minute:

| What was near the Commander | Losses |
|---|---|
| An army that came through a teleporter | 3 |
| 15 to 22 Slammers from unit cannons, and nothing of Harrow's | 2 |
| Nothing, as with nuclear missiles | 2 |

No Commander died to orbital lasers. In the two games with Slammers it stood 700 to 750 from its start, where it was building an advanced extractor, with no Umbrella within 200. The [Queller docs](https://github.com/Quitch/Queller-AI/blob/develop/docs/ai-engine.md#unitcannon)
say that a unit cannon doesn't aim at a place within 200 of a known Umbrella. So `quiet_com_hi=30` keeps the Commander from extractors once there are 30 on its planet. In four recorded games with it (Gaf and Zaphod, both
seats) the Commander stayed within 260 of its start until its home was hit, and Harrow won two, lost one, and drew one at 2,700 s.

**Often no anti-nuke stands near it.** In the lost one of those games, and in 9 of 23 earlier games in which Q-Uber had two launchers, Harrow had no anti-nuke for minutes or at all. A debug log on Piratical shows why: the test for
a place fails, because the entry wants one within 90 of the Commander and the home is full. An anti-nuke reaches 300. `anti_wide=1` takes a place within 200 too, and `anti_n=2` builds a second one.

**Most of Harrow's transports are lost.** In seven games with a debug log Harrow founded a base 30 to 130 times on planets that Q-Uber held, its home included, and gave a planet up 1 to 22 times. Each time a transport and a
fabber, 350 to 400 metal, are gone. Options: `ferry_safe=N` (only planets that pass the safe-planet test until Harrow has N extractors) and `ferry_tank=1` (tank fabbers, which raise a teleporter in 91 s, not in 143).

**How soon the other planets are settled.** Short games on the seven maps from both seats, to 615 s, with the version that later became the base of screen s10. Its first extractor away from home stands at 451 s and its first teleporter there at 504 s
(medians of 14 games), and it has 46.9 extractors at 600 s against 34.7. With `gas_any=1`, which also lets a lone orbital fabber settle planets, it has 44.9 against 39.0 (12 games), so that stays off. Three more variants were planned and not
played, because the series slowed the screen beside it.

**Unit cannons decide most of the recorded wins.** In four of six recorded wins on these maps Sparks from Harrow's cannons stand within 150 of Q-Uber's Commander when it dies, and in two nothing does. Harrow has 4 to 19 cannons late in a
game, and one costs only 5,600 metal in TITANS. By the unit specs 16 Slammers do 5,760 damage a second, 16 Sparks 1,280, and a Commander has 12,500 health.

On the bench a script put six cannons at Harrow's home at 700 s, on Annihilator, Zaphod, Gaf, Monday Night, Pax, and Demon's Den, and the game went on to 1,300 s. Q-Uber's Commander died in 4 of 6 games with Slammers and 1 of 6 with
Sparks when each cannon fires alone, and in 1 of 6 and 2 of 6 when three fire together (`volley_n=3`). At 290 s Sparks had been the better load.

**Screen s10: eight changes in whole games** (16 versions, the seven maps with separate starts, one seat each, 112 games to 3,000 s, 2026-12-25). The base is t4's version with `quiet_com_hi=30 anti_n=2 anti_wide=1`. All versions together
scored 37%, and the base itself won 1 of 7.

| Change | Settings | Win chance |
|---|---|---|
| The home teleporter as soon as the launch pad stands | `gate_any=2` | +13% ±9 |
| More unit cannons | `quiet_cannon=12 cannon_rich=40` | +10% ±9 |
| Slammers in the cannons, not Sparks | `volley=slam` | +8% ±9 |
| Transports only to safe planets below 80 extractors | `ferry_safe=80` | +6% ±9 |
| Tank fabbers in the transports | `ferry_tank=1` | +5% ±9 |
| Engines on a third planet | `halley=30 halley_save=1 halley_basic=12 halley_crew=3` | -6% ±9 |
| Fewer Avengers and Umbrellas | `sky_rich=0 umb_rich=6` | -10% ±9 |
| 12 orbital lasers, not 40 | `lasers=12` | -19% ±9 |

The version with the first, second, third, and fifth change won 5 of 7, the most of the 16.

How the loser's Commander died, from the unit counts every 30 s:

| | Harrow's 64 losses | Q-Uber's 35 losses |
|---|---|---|
| Overrun: fewer than 60% of its most extractors left | 26 | 10 |
| A strike: 20 or more structures lost in the last minute | 12 | 0 |
| Alone: neither, and the economy stands | 26 | 25 |

So well over half of Harrow's losses come while its economy is whole, and often larger than Q-Uber's. From 1,200 s on Harrow also leaves 25 to 34% of its metal unspent (77 to 83% spent before, 75% from 1,200 to 1,500 s, 66% after). Q-Uber spends 67 and 62%.

**What twelve cannons do from 1,000 s on.** A bench game on each of Zaphod, Gaf, Monday Night, Pax, Piratical, and Demon's Den: a script puts 12 cannons and eight advanced power plants at Harrow's home at 1,000 s, and the game goes on to 1,700 s.

| Load, and cannons that fire together | Q-Uber's Commander dead by 1,700 s | Q-Uber's extractors at 1,000 and 1,690 s (means of the games that lasted) |
|---|---|---|
| Sparks, each cannon alone | 1 of 6 | 62 and 57 |
| Slammers, each alone | 1 of 6 | 90 and 146 |
| Sparks, six together | 2 of 6 | 77 and 163 |
| Slammers, six together | 0 of 6 | 85 and 131 |

Few loads reach the Commander, which fits the rule that a cannon doesn't aim within 200 of a known Umbrella: Q-Uber has 2 to 19 of them. But single loads of Sparks, 1,300 to 1,750 of them a game, stop Q-Uber's growth, and Harrow then
has 94 to 208 extractors at the end of the five games that lasted. A load of Sparks costs 1,680 metal and takes a cannon's own build arm 37 s, a load of Slammers 8,000 and 178 s. So the next version keeps the Sparks, fired alone, and has more
cannons sooner.

**Series u: more cannons in whole games.** The seven maps with separate starts, both seats, to 3,600 s, 2026-12-25. Both versions are s10's base with `gate_any=2 ferry_tank=1 ferry_safe=80`:

| Version | Settings | Won-lost-drawn | Score |
|---|---|---|---|
| u1 | `quiet_cannon=12 cannon_rich=40 cannon_crews=3` | 7-4-3 | 61% |
| u2 | `quiet_cannon=24 cannon_rich=60 cannon_crews=5` | 7-5-2 | 57% |

Together that is 59% over 28 games, against 37% for the versions of s10. Harrow has 10 to 103 cannons at the end of most games. The worst map is Demon's Den (1 of 4), then Pax (1 win and a draw of 4). In two of the five draws Harrow ends far ahead (230 extractors
against 20 on Pax, 301 against 80 on Monday Night) and can't finish.

**What orbital lasers need on the ground.** 12 lasers and 40 Avengers put over Q-Uber's home at 200 s, on six maps, with one thing of Harrow's on the ground beside them. Q-Uber's Commander died in:

| Nothing | Two fabbers | Two scouts | Two power plants | Two Dox |
|---|---|---|---|---|
| 1 of 6 | 4 of 6 | 4 of 6 | 3 of 6 | 1 of 6 |

That fits the developers' answer that a group in orbit needs something with economic value on the ground there ([gap G49](documentation-gaps.md)).

**Fabbers that help a cannon** (`volley_help=6 volley_min=2`, the bench with twelve cannons at 1,000 s): 0.156 Sparks a second for each cannon against 0.154 without, six games each. No gain, so it stays off. A cannon's own build arm could load
0.43 a second, so something else holds them up.

**The lead at 16 minutes decides.** In the 23 games of series u with a winner, by who had more extractors:

| At | Harrow ahead: won | Harrow behind: won |
|---|---|---|
| 480 s | 12 of 18 | 2 of 5 |
| 720 s | 11 of 15 | 3 of 8 |
| 960 s | **12 of 13** | **2 of 10** |
| 1,200 s | 13 of 16 | 1 of 7 |

Harrow leads until about 700 s and then loses the lead to advanced extractors. Means of the 28 games:

| At | Harrow: extractors, advanced ones, advanced fabbers, metal a second | Q-Uber |
|---|---|---|
| 600 s | 43, 2.0, 0.9, 346 | 34, 2.6, 1.7, 295 |
| 720 s | 53, 3.0, 2.7, 436 | 44, 6.4, 2.5, 420 |
| 900 s | 69, 5.7, 5.0, 584 | 56, 12.6, 4.4, 589 |
| 1,080 s | 80, 14.2, 6.4, 778 | 61, 19.1, 5.9, 714 |

From 600 to 900 s Harrow puts 5% of its metal into advanced extractors, 9% into cannons, 6% into lasers, and 8% into Avengers. An advanced extractor costs 1,600 metal and brings 14 a second, so it pays for itself in 115 s.
`deep_first`, `quiet_hands2`, and `guns_deep` put it first.

**Advanced extractors first** (series d1: u1 and three changes, the seven maps, both seats, 14 games each to 980 s, 2026-12-26). Means at 960 s:

| Change to u1 | Extractors | Advanced ones | Metal a second | Q-Uber's metal in the same games |
|---|---|---|---|---|
| none | 62 | 7.5 | 560 | 672 |
| `deep_first=16` | 76 | 15.9 | 772 | 619 |
| **`deep_first=16 quiet_hands2=8`** | 88 | 16.9 | **874** | 586 |
| the same with `guns_deep=12` | 79 | 16.4 | 801 | 586 |

Holding cannons and lasers back until 12 advanced extractors stand adds nothing, so `guns_deep` stays off.

Six more versions to 1,100 s (series d2 and d3, 11 to 14 games each) change little beyond that: a higher limit (`deep_first=40`), more advanced fabbers (`quiet_hands2=12`), or the first advanced factory from 8 extractors on. Asking for that
factory above the extractors (`quiet_heavy=12` or `8`) brings it only 30 to 60 s sooner and costs 15 to 20 basic extractors at 960 s. Fewer Avengers early (`sky_mex=40 sky_lo=12`) looked best, with 83 extractors against 55.

**The better economy didn't win whole games** (series v1, the seven maps, both seats, to 3,600 s, stopped after 20 of 28 games):

| Version | Won-lost-drawn |
|---|---|
| u1 with `deep_first=16 quiet_hands2=8` | 3-7 |
| the same with a scout in each cannon load (`volley_eye=1`) | 4-5-1 |

u1 alone had 7-4-3. The state at 960 s still decides: over the 42 games of series u and v1 with a winner, the ratio of the two sides' extractors and of their metal at 960 s picks the winner in 90%. But the mean of
14 games moves by a third from series to series, so 14 short games can't tell such versions apart. What goes with winning, within the same map, is seen at 600 s already:

| At 600 s, means | Won | Lost |
|---|---|---|
| Q-Uber's extractors | 32.6 | 41.0 |
| Harrow's teleporters | 2.1 | 1.4 |
| Harrow's basic land factories | 8.9 | 5.8 |
| Harrow's land army | 60 | 41 |
| Transports built and still flying | 2.7 | 3.6 |

So the fight for the planets in between looks more important than the home economy. Harrow's launch pad stands at 217 s and its first teleporter at 366 (medians), Q-Uber's at 160 and 279.

**Screen s11: eight changes to the first 16 minutes** (on u1, the seven maps, both seats, 16 combinations, 224 games to 1,000 s, 2026-12-26). Each game is scored by the chance to win that its state at 960 s gives, fitted on the
42 whole games of series u and v1. The mean is 58%, and the error of each effect is ±4.3 points.

| Change | Settings | Points |
|---|---|---|
| Boat | `ferry=2` | +1.1 |
| Go | `cross_home=20 cross_keep=0.5` | 0.0 |
| Deep | `deep_first=16 quiet_hands2=8` | -0.3 |
| Early | `pad_soon=3 pad_pri=930` | -1.6 |
| Bomb | `quiet_bombs=28` | -1.9 |
| Army | `rest_army=40 rest_fac=10` | -2.1 |
| Sky | `sky_mex=40 sky_lo=12` | -2.4 |
| Help | `gate_help=8` | -3.8 |

None of them matters, so all stay off. Deep brings 18% ±6 more metal a second and 5% fewer extractors, and neither the score nor the whole games of v1 gain by it. Sky, the best of the 14-game series d3, is a loser here.
The score can't see what a change does after 960 s.

What does differ is the start. Harrow's extractors over Q-Uber's at 960 s are 0.76 on Zaphod from the second seat, 0.80 on Piratical from the first, and 1.5 to 1.7 on Monday Night and Pax. Two games of the same version on the same start still differ by
1.2 to 2.1 times. The 24 worst games show two patterns: Harrow stays on its full home planet (37 to 38 extractors on Zaphod, about 32 on Piratical) while Q-Uber grows on the planets in between, or Harrow loses 28 to 50 extractors at once.

**An army can stay at 3 to 5 extractors for the whole game.** That happened in 3 of 574 games on separate starts, all on Piratical, twice to Harrow and once to Q-Uber. The cause isn't known (gap G53).

**The version for the next counted series is u1 itself,** under the name m2d. SHA-256 `21c57339815686fd78153be0032870bffe85528aed67fb05ae8010658dfda7fb`, taken over the generated folder like the earlier ones. Its settings are in
[Settings of the recent versions](#settings-of-the-recent-versions).

**m2d v Absurd** on development maps, before the counted series (40 games to 3,600 s, 2026-12-26):

| Maps | Games | Won-lost-drawn | Score |
|---|---|---|---|
| Orbital, separate starts (six maps, both seats) | 12 | 8-3-1 | 71% |
| Orbital, both armies on one planet (`space`, one seat) | 8 | 8-0 | 100% |
| Hybrid (`hybrid12`, one seat) | 12 | 10-2 | 83% |
| Land (eight maps, one seat) | 8 | 8-0 | 100% |

**u1 on the other map types** (v Q-Uber, to 3,600 s, 2026-12-26):

| Maps | Games | Won-lost-drawn | Score |
|---|---|---|---|
| Orbital, both armies on one planet (`space`, both seats) | 16 | 14-1-1 | 91% |
| Hybrid (`hybrid12`, both seats) | 24 | 17-7 | 71% |
| Land (`land24`, one seat) | 24 | 22-2 | 92% |

**Annihilator ends by itself at 2,531 s.** All six games there that lasted so long ended at that second with both Commanders dead, and that happened on no other map. Its two planets probably collide. It is only a development map.

Other things seen in recordings of m2c on systems with several planets:

- **Armies go to and fro.** Up to 40 to 45% of the units that cross a teleporter cross again, where two planets both ask for an army.
- **An army can wait behind another planet's link.** Teleporters link one to one, and the AI sends an army to the one nearest the target planet's main base. In one game 866 units
  waited on a third planet because the teleporter at home stayed linked to another planet. A second teleporter at home (`gate_two`) didn't clear the queues.
- **Teleporters lose power.** In some intervals of two minutes the energy store is empty 40 to 77% of the time, and a teleporter needs full power.

## Legion, Bugs, and Exiles

From 2026-12-26 on, on build 124758. Both sides play the same faction. The Bugs' research isn't enforced by the engine, only by the player's build bar. Harrow keeps to the players' rules and
builds no unit that needs research which it hasn't done.

**First games.** Version f1 is m2d with the three factions added (`races=legion+bugs+exiles`). Against Absurd, on Haze and Lost Temple from one seat, it won
five of six: the Bugs lost on Lost Temple. Against Q-Uber on eight
Land and Hybrid maps (Canyon, Riptide, Haze, Bayrange, Tropics, Skaro, Line, and Meso), from both seats:

| Faction | Won-lost | Score |
|---|---|---|
| Legion | 10-6 (Land 7 of 8, Hybrid 3 of 8) | 62% |
| Bugs | 3-13 | 19% |
| Exiles | 1-15 | 6% |

What the samples of those 48 games show:

- **The Bugs drown in fabbers.** They have 18 at 600 s, and Q-Uber 7, and by 300 s they spent 3.3 thousand metal on them against 0.8. The entry that keeps two tank fabbers counts tanks, and the Bugs' only land
  fabber is a bot, so the entry never stopped. It is off for them now (`vfab=0`).
- **Harrow builds more extractors than Q-Uber and loses far more.** Lost by 600 s: Legion 8.2 against 3.3, the Exiles 10.3 against 4.0, the Bugs 13.4 against 1.4. Base-game units lose as many (8 to 10), but then
  Q-Uber loses 5 to 7. In 1,083 older games (series p9g, p10g, q2, and q3), none of 32 changes moved it by more than 1.3.
- **An Exiles' extractor grows.** It gives 5 metal a second, after 122 s 7, and after another 152 s 9. An extractor that is lost early therefore costs more. In the samples each step looks like a lost unit and a new one.
  (This used to say that their advanced extractor, at 1,300 metal for 10 a second, is hardly worth its price. That was wrong: it stands on the same spot as the basic one, which keeps working, so it pays for itself in 130 s, and
  the base game's in 114.)

**Series fe1** (Exiles, 96 games to 1,500 s on Canyon, Haze, Tropics, Line, Castle, and Hyde): 17 won, 18%, although the state at ten minutes gives them 61% by the measure made from base-game matches. So they
lose the later game.

| Change | Settings | Score | Standing metal against Q-Uber's |
|---|---|---|---|
| More Hellnews | `inferno=0.5` | -6% ±7 | -0.03 ±0.10 |
| Some Roamers | `more=Roamer:0.3` | -2% ±7 | -0.10 ±0.10 |
| Fewer Tins, so more Cubs | `spark=0.2` | -2% ±7 | +0.03 ±0.10 |
| More Hunters | `gren=0.4` | -6% ±7 | -0.05 ±0.10 |
| Equal numbers of bot and tank factories | `heavy=1.0` | -15% ±7 | -0.27 ±0.10 |

**A bench for units** (`tools/duel.py`). Two groups that cost the same are dropped 130 apart on open ground, on flat Land maps, and Harrow leads both, with no income. Each pair fights four times, from both seats at the same place. The
number is the share of its metal that a unit's group keeps, less the share that the other keeps, as the mean over its opponents. It says nothing about towers, terrain, or a mixed army, so a change still needs
a series.

**A mistake in it, found on 2026-12-26:** the two seats changed the armies, but the first group always stood on the same side of the spot, so a better side counted for it in every fight. `drops()` changes the side
with the seat now. Every row of a table had the same bias, against the same opponents. The mixes that the Exiles' and Legion's settings come from were repeated with the fix, and their order is the same. The table
of single units below was not repeated.

**A second mistake, found on 2026-12-30:** `ai_match.js` gave every unit that it placed the same turn, upright at the north pole. A new unit falls along its own "up", so one meant for the southern half landed at the mirrored place in the north. Four Ants put beside a spot in the south of Castle died there to towers that stood in the north;
with the turn that is upright at the place all four lived. `upright()` works it out now. In this bench both groups were mirrored together, so they met, but on other ground. That is half of the fights, as every place used on Turnpike is in the south. It touches every bench before that day in which a script put units at a home or a spot in the south, and no game between two AIs.
Two results that are still in use were played again, Legion's mixes and the missiles in one wave. Both say so below. The Exiles' and the Bugs' mixes weren't: what went in from them held in series of whole games. The other benches weren't played again, so where they put units at a home in the south, their figures are in doubt.

| Faction | Basic units, 3,000 metal a side | Advanced units against basic ones, 6,000 metal a side |
|---|---|---|
| Base game | Ant +0.49, Spark +0.46, Dox +0.27, Drifter +0.04, Grenadier -0.50, Inferno -0.75 | not tested |
| Legion | `l_tank_shank` +0.46, `l_assault_bot` +0.34, `l_sniper_bot` +0.13, `l_hover_tank` -0.17, `l_mortar_tank` -0.36, `l_shotgun_tank` -0.40 | `l_riot_bot` +0.64, `l_tank_laser_adv` +0.20, `l_tank_swarm` +0.01, `l_bot_artillery_adv` -0.45, `l_bot_artillery` -0.63, `l_tank_heavy_armor` -0.76 |
| Bugs | `bug_belcher` +0.48, `bug_needler` +0.46, `bug_grunt` -0.02, `bug_ripper` -0.45, `bug_gren` -0.47 | `bug_crusher` +0.59 (needs research), `bug_scorcher` +0.50, `bug_manticore` -0.19, `bug_sniper` -0.26, `bug_boomer_big` -0.42, `bug_hydra` -0.49 |
| Exiles | `tin` +0.45, `can` +0.29, `lightning` +0.16, `hunter` +0.04, `roamer` -0.36, `tank_wheel` -0.57 | `stalker` +0.83, `tank_gattling` +0.79, `tank_heavy_adv` +0.15, `tripod` -0.04, `luddite` -0.07, `hail` -0.56, `torch` -0.84, all without a detector: see below |

Two mistakes in the Exiles' table came out of it. Their main advanced tank was the Hail, and advanced tanks waited for five advanced extractors. Now it is the Gattling, nothing waits, and they build no
advanced extractors. A Gattling's type says anti-air, so the attack groups have a line of their own for it.

**Series fe2 and fe2b** (Exiles, Canyon, Hyde, Castle, Bayrange, Skaro, and Meso, to 1,500 s). fe2 was a mistake of mine and counts for nothing: without the name `AdvancedMetalExtractor` in its unit map an
army builds no extractors at all, and 17 games were lost before I saw it. `lint.py` checks both names now. fe2b won 10 of 96 (Land 20%, Hybrid 1%), and no change helped:

| Change | Settings | Score | Standing metal against Q-Uber's |
|---|---|---|---|
| Advanced factories early | `adv_mex=14 adv_one=16` | -2% ±5 | -0.12 ±0.08 |
| Half of the advanced tanks are Stalkers | `more=Stalker:0.5` | -4% ±5 | about 0 |
| No Hellnews | `inferno=0` | +2% ±5 | +0.14 ±0.08 |
| Fewer bot factories | `heavy=0.15` | 0% ±5 | +0.07 ±0.08 |
| More factories and power | `fac_per_mex=0.4 pw_mex=0.7` | -4% ±5 | about 0 |

On Land, Harrow's army is ahead until 600 s (14.4 thousand metal standing against 9.5) and the games are lost after that. The reason is in the unit specs: **the Stalker and the mines that the Hail lays can only be
seen by a unit with mine vision**, and Harrow's Exiles had none. The Meerkat (100 metal) has it, within 150. On the bench:

| Stalkers against | with half of the metal | with a quarter |
|---|---|---|
| Bolts | +0.53 | +0.46 |
| Bolts, and 5% of the metal in Meerkats | -0.99 | -1.00 |
| Tins, and 10% in Meerkats | -0.95 | -0.98 |
| Cubs, and 10% in Meerkats | -0.06 | -0.18 |

So the advanced units were on the bench again, with 6% of the metal in Meerkats on both sides (8,000 metal a side, against Bolts, Tins, Cubs, and Gattlings): `tank_gattling` +0.51, `luddite` +0.36, `tank_heavy_adv`
+0.19, `stalker` -0.63, `hail` -0.98. The Stalker is only good against an army without eyes.

On Hybrid maps the economy loses the games: 16 extractors against 24 at 600 s, and 29 thousand metal of army built against 36.

**Series fe3** (Exiles, the same six maps): 13.5 of 92 games, 15% (Land 23%, Hybrid 6%).

| Change | Settings | Score | On Land | On Hybrid |
|---|---|---|---|---|
| Meerkats in the army | `more=Meerkat:0.08` | +8% ±7 | +21% ±11 | -7% ±6 |
| Advanced factories early | `adv_mex=12 adv_one=14 guns2=4 hands2=1` | -10% ±7 | -17% ±11 | -3% ±7 |
| No Hellnews | `inferno=0` | -2% ±7 | -12% ±11 | +10% ±6 |
| Fewer Hardtacks and Scillas, so more Crocs | `frig=0.15 subs=0.15` | +5% ±7 | +8% ±11 | +1% ±7 |
| More aircraft | `air_more=0.6` | +6% ±7 | +4% ±11 | +8% ±7 |

Q-Uber's army changes from basic units to Stalkers, Hails, and Luddites from 600 s on. Harrow's stays basic: at 1,020 s almost half of its 36 thousand metal is Bolts. "Advanced factories early" bought about five Gattlings with half of
the basic army. So the bench got two armies like the ones that Harrow meets, for ten and for seventeen minutes, and ten mixes of Harrow's own against them, with 10,000 metal a side and 5 to 8% of it in Meerkats.
In brackets, the result with the fair sides, eight fights for each number:

| Mix | against the army at ten minutes | at seventeen |
|---|---|---|
| what Harrow builds now | -0.36 (-0.30) | +0.45 (+0.48) |
| Bolts | -0.34 (-0.30) | +0.56 (+0.52) |
| Tins | -0.47 | -0.26 |
| Cubs | -0.29 | -0.33 |
| Bolts and Gattlings | -0.42 (-0.23) | +0.55 (+0.57) |
| **Bolts and Luddites** | **+0.23 (+0.15)** | **+0.65 (+0.64)** |
| Bolts, with 35% Luddites | +0.05 | +0.60 |
| Bolts, with 20% Luddites | -0.17 | +0.53 |
| **Luddites only** | **+0.07 (+0.30)** | **+0.78 (+0.85)** |

The Gattling was the wrong choice, although it had won on the bench against basic units. The Luddite comes from the advanced bot factory, which Harrow never built. `works2=bot` makes that factory the advanced one.

In four games recorded in the client, Harrow lost 62 extractors between 200 and 700 s, and Q-Uber 30. None of Harrow's army stood within 150 of 47 of them. In the last record before the loss, one or two enemy units were within 130 of 22 (mostly
Cubs, Bolts, and Hellnews), three or more of 18, and none of 22.

**Series fe4** (Exiles with Meerkats, the same six maps): 19.5 of 95 games, 21% (Land 35%, Hybrid 5%).

| Change | Settings | Score | On Land | On Hybrid |
|---|---|---|---|---|
| The advanced bot factory early, for Luddites | `works2=bot hands2=1 guns2=4 adv_mex=16 adv_one=18` | -9% ±6 | -8% ±11 | -10% ±5 |
| Towers beside extractors | `tower=0.3 tower_gap=50` | -1% ±6 | 0% ±11 | -3% ±5 |
| Larger attack groups | `att_min=10` | +3% ±6 | +12% ±11 | -6% ±5 |
| More aircraft | `air_more=0.6` | +9% ±6 | +17% ±11 | +2% ±5 |
| More fabbers | `fab_early=6 fab_free=6 fab_max=10` | +10% ±6 | +8% ±11 | +11% ±5 |

An early advanced factory costs more than it brings, whatever it builds. On Land both sides trade evenly until 780 s, and Q-Uber's advanced army decides the game after that. On Hybrid maps Harrow falls behind before 540 s (44 thousand metal
spent against 52). At 600 s it has 2.2 thousand metal in Hardtacks, which shoot mostly at aircraft, against 0.4, and three land fabbers against seven.

**Series fe5** (Exiles with Meerkats, more aircraft, more fabbers, and `att_min=10`; the same six maps): 22.5 of 96 games, 23% (Land 41%, Hybrid 6%).

| Change | Settings | Score | On Land | On Hybrid |
|---|---|---|---|---|
| Still more fabbers | `fab_early=9 fab_free=9 fab_max=14` | +1% ±6 | -6% ±11 | +8% ±6 |
| Fewer sea factories and Hardtacks | `sea_max=2 sea_share=0.25 frig=0.1` | +7% ±6 | +19% ±11 | -4% ±6 |
| One air fabber | `air_fab=1 dive=2` | -11% ±6 | -23% ±11 | 0% ±6 |
| The advanced bot factory from 24 extractors on | `works2=bot hands2=1 guns2=4 adv_mex=24 adv_one=26` | +9% ±6 | +19% ±11 | 0% ±6 |
| Attack groups of 20 | `att_min=20` | -1% ±6 | -2% ±11 | 0% ±6 |

The advanced bot factory pays from 24 extractors on, and not at 16. On Hybrid maps none of the changes of fe3, fe4, and fe5 gets Harrow anywhere.

**Series fb1, and why the Bugs lost.** Five changes to the Bugs on the same six maps, stopped after 61 of 96 games with 13.5 won (22%). Q-Uber had twice their extractors at 780 s (28 against 15), although Harrow's
army was larger and killed twice what it lost. A game recorded in the client showed all 419 of its units at home at 749 s while groups of two to five enemy units took the extractors.

The log of the attack entries gave the reason: `CanAttackWithPoolUnitsLand` passed in about 3% of the checks, against nearly all of them for the base game, Legion, and the Exiles on the same map. A higher `neural_data_mod`
(1.5, 2, and 3) didn't change that. **The army had no scouts.** The Bugs' air scout can't be built, so my table had no unit for the role, and the entry for land scouts was off for every
faction. An army that has seen nothing has nowhere to attack. With two Runners (`eyes_land=2`) the test passes on nearly every check, and `build.py` stops for a faction without scouts now.

So fb1's results are for a blind army, and count for little: more Belchers (`more=Belcher:0.6/Bombardier:0`) +12% ±9, more factories (`fac_per_mex=0.4`) +17% ±9, less power +9% ±9, more bot factories (`heavy=0.7`) -13% ±9,
advanced factories early -4% ±9. Series fb2 repeats them.

**Series fb2** (Bugs with two Runners, the same six maps, stopped after 36 of 96 games because the answer was clear): 30 won, **83%**. Land 14.5 of 20, Hybrid 15.5 of 16.

| Change | Settings | Score | On Land |
|---|---|---|---|
| More Belchers, no Bombardiers | `more=Belcher:0.6/Bombardier:0` | +11% ±10 | +26% ±16 |
| More factories | `fac_per_mex=0.4` | -6% ±11 | -16% ±19 |
| Less power | `pw_mex=0.4 pw_cap=0.65` | -11% ±10 | -25% ±18 |
| Fewer bot factories | `heavy=0.15` | 0% ±11 | +5% ±19 |
| Advanced factories early | `adv_mex=16 adv_one=18 guns2=4 hands2=1 hold2=0` | -17% ±10 | -25% ±18 |

So two scouts were worth about 60 percentage points. More Belchers stay, as the bench and the series agree on them. Nothing else changes.

**The Bugs on Orbital maps:** eight maps, both seats, to 60 minutes: won 8, lost 3, drawn 2 (69%). Three more games ran out of memory and count for nothing. The two draws, on EVAK-TWO, needed 3 to 4 GB each.

**Legion's mix on the bench**, against armies like the ones that Harrow meets at 10 and at 16 minutes, 10,000 metal a side. In brackets, the result with the fair sides, eight fights for each number:

| Mix | at ten minutes | at sixteen |
|---|---|---|
| what Harrow builds now (Shanks, `l_mortar_tank`, `l_shotgun_tank`, `l_assault_bot`) | -0.25 (-0.15) | -0.71 (-0.71) |
| Shanks | +0.27 (+0.37) | +0.05 (+0.13) |
| Shanks and `l_assault_bot` (30%) | +0.04 (+0.18) | +0.02 (-0.11) |
| Shanks and `l_mortar_tank` | -0.06 | -0.70 |
| Shanks and `l_shotgun_tank` | -0.09 | -0.52 |
| Shanks and `l_tank_laser_adv` | +0.33 | +0.11 |
| **Shanks and Riot Bots** | **+0.44 (+0.59)** | **+0.56 (+0.49)** |

So the mortar and shotgun tanks go (`more=Mortar:0 inferno=0`), and series fl1 starts from there.

Three of them again at four places in the south, with the placement put right (2026-12-30, eight fights for each number, less five of 48 without a result):

| Mix | at ten minutes | at sixteen |
|---|---|---|
| Shanks | +0.15 | -0.11 |
| Shanks and `l_assault_bot` (30%) | +0.18 | -0.14 |
| **Shanks and Riot Bots** | **+0.48** | **+0.20** |

Riot Bots stay first. Their lead over the other two is 0.30 to 0.34. Before it was 0.22 to 0.41 at ten minutes and 0.36 to 0.60 at sixteen.

**Series fl1** (Legion without those two, Canyon, Hyde, Castle, Bayrange, Skaro, and Meso): 67 of 95 games, **71%** (Land 84%, Hybrid 56%).

| Change | Settings | Score | On Land | On Hybrid |
|---|---|---|---|---|
| The advanced bot factory, for Riot Bots | `works2=bot hands2=1 guns2=4 hold2=0 adv_mex=22 adv_one=24` | -5% ±8 | +6% ±9 | -16% ±12 |
| Fewer bot factories | `heavy=0.15` | +7% ±8 | +6% ±9 | +8% ±13 |
| More aircraft | `air_more=0.6` | -1% ±8 | +10% ±9 | -12% ±13 |
| More fabbers | `fab_early=6 fab_free=6 fab_max=10` | -10% ±7 | -2% ±9 | -18% ±12 |
| Larger attack groups | `att_min=10` | -1% ±8 | -10% ±9 | +8% ±13 |

None of them is clear of chance. `heavy=0.15` is the only one that points the same way on both kinds of map and at ten minutes.

**The Bugs' first milestone games** (`b2`: two Runners, more Belchers, no Bombardiers; the development maps, from both seats, to 60 minutes): 39 of 48 on Land, **81%, a milestone**. On Hybrid 28 of 48, 58%: 0 of 4 on Riptide and 0 of 4
on Fractured Islands, and 28 of 40 on the other ten.

**Why the Bugs lost on the islands: they were blind there too.** The two Runners come from a land factory, and those bases have no room for one. In a game recorded on Fractured Islands, Harrow had 75 warships at 741 s, all within 400 of
its first factory, and Q-Uber had 38, of which 12 were further out. `CanAttackWithPoolUnits` failed most of its checks from 120 s on. With `eye_wing=2`, two fighters scout where there is no scout. In two games each on the two maps, stopped at
700 s:

| | Extractors at 300, 480, and 690 s | Q-Uber's |
|---|---|---|
| no scouts (Fractured Islands only) | 11.5, 11, 11.5 | 13, 19.5, 30 |
| `eye_wing=2` | 11.2, 15.5, 19.5 | 11.2, 13, 11 |

**The Exiles' ships that can't attack together.** In debug games on Skaro and Bayrange, to 700 s, the same test for the fleet, once it had three ships:

| Ships | For how long the fleet's attack test failed |
|---|---|
| Crocs and Mortars | not at all in three of four games, and 6 s in the fourth |
| the same, and 10% Scillas | not at all in four games |
| the same, and 10% Hardtacks | not at all in one game, and 6, 29, and 48 s in three |
| Crocs, 40% Hardtacks, 30% Scillas: Harrow's until now | 72 and 8 s in two games |
| any mix with a Skiff | **always, in all six games** |

The Skiff hovers, and the Hardtack has a type for hovering on water. The fleets of the base game, Legion, and the Bugs never failed a check on these two maps, two games each. So the Skiff is out, although it was the best ship on the
bench. There, on six places in open water where equal fleets fight evenly,
6,000 metal a side against a fleet like Q-Uber's (45% Crocs, 28% Scillas, 14% Roamers, 7% Hardtacks, and 6% Mortars), 12 fights each:

| Ships | Result |
|---|---|
| Hardtacks | -0.94 |
| Scillas | -0.78 |
| Crocs and Hardtacks | -0.35 |
| the same fleet as the enemy | -0.05 |
| Crocs | +0.21 |
| Mortars | +0.32 |
| Skiffs | +0.40 |
| **Crocs and Mortars** | **+0.40** |
| Crocs, Skiffs, and Mortars | +0.44 |

A bench at sea needs a check of its places first: a fleet against itself. On Skaro, and on 11 of 21 places tried on five maps, one side's ships all died within ten seconds or the two never met.

**Harrow loses many more fabbers than Q-Uber with every faction.** By 540 s, the mean for each game:

| Games | Land fabbers lost | Q-Uber's | Air fabbers lost | Q-Uber's | Ship fabbers lost | Q-Uber's |
|---|---|---|---|---|---|---|
| Base game, Land (m2c1) | 3.1 | 2.5 | 2.2 | 0.7 | 0 | 0 |
| Base game, Hybrid (m2c1) | 1.8 | 1.5 | 1.6 | 0.6 | 0.9 | 0.7 |
| Legion, Hybrid (fl1) | 3.9 | 0.9 | 0.5 | 0.2 | 0.3 | 0 |
| Bugs, Riptide and Fractured Islands | 0 | 0 | 6.1 | 0.2 | 3.8 | 0.4 |
| Exiles, Hybrid (fe5) | 7.4 | 0.8 | 1.8 | 0.2 | 1.4 | 0.1 |

The documentation gives a possible reason: a fabber on `AreaBuild` walks straight to each spot of its round, and with the default task it takes a safe way. `mine_safe=10` changes from one to the other at ten extractors. **It isn't the
reason.** In fe7 the losses by 540 s were the same with it and without it (land fabbers 9.5 and 10.6, air fabbers 4.8 and 4.5), and in fb4 too.

**Series fe7** (Exiles with the new fleet, `att_min` back at its default, and the advanced bot factory from 24 extractors on; Bayrange, Skaro, Meso, Shard, Kelvin, and Riptide, all Hybrid), stopped at 55 of 96 games to ask better questions: 4 won, 7%.

| Change | Settings | Score | Standing metal against Q-Uber's | Chance at ten minutes |
|---|---|---|---|---|
| Default task for extractors from ten on | `mine_safe=10` | +11% ±7 | -0.08 ±0.11 | 0% ±7 |
| Some Scillas | `subs=0.1` | +4% ±7 | +0.05 ±0.10 | +2% ±7 |
| Hover tanks that raid alone | `rovers=8` | 0% ±7 | -0.23 ±0.10 | -13% ±7 |
| Larger fleets | `fleet_min=6 fleet_pool=8` | +4% ±6 | -0.06 ±0.10 | -3% ±7 |
| Towers beside extractors | `tower=0.25 tower_gap=50` | +4% ±7 | +0.02 ±0.10 | +5% ±7 |

Until 300 s both sides spend the same metal on Skaro, Bayrange, and Meso (16.7 thousand), but not on the same things. Harrow has twice as much in fabbers (2.4 against 1.1) and more than four times as much in towers (0.9 against 0.2), and less in the
army (3.3 against 3.9) and in aircraft (0.5 against 1.8). At 540 s it has spent 44.3 thousand against 51.9.

**Series fb4** (Bugs with `eye_wing=2`; planned for Riptide, Fractured Islands, Pacific, Outreach, Meso, and Clutch II, and stopped after 43 of 96 games, all on the first three): 16 won, 37%. With `eye_wing=2` Harrow won 9 of 16 on Fractured
Islands, where it had lost all four milestone games, and 3 of 16 on Riptide.

| Change | Settings | Score | Standing metal against Q-Uber's | Chance at ten minutes |
|---|---|---|---|---|
| Default task for extractors from ten on | `mine_safe=10` | +9% ±14 | +0.28 ±0.26 | +4% ±11 |
| Fighters before more air fabbers | `sky_sea=6` | +11% ±14 | +0.24 ±0.25 | -3% ±11 |
| Larger fleets | `fleet_min=6 fleet_pool=8` | -17% ±14 | -0.50 ±0.24 | -22% ±10 |
| Ships up to 30% of the land army, not 10% | `lake=0.3` | +2% ±14 | +0.07 ±0.25 | +4% ±11 |
| Fewer fabbers | `wet_fab=3 air_fab=2` | -14% ±14 | -0.10 ±0.26 | -18% ±10 |

Fewer fabbers and larger fleets are the wrong way. Nothing is adopted, and `eye_wing=2` is the default for every version that has a faction in it.

**The Bugs' Hybrid milestone** (`b3`, which is `b2` with `eye_wing=2`; 48 games against Q-Uber on the development maps, to 60 minutes): 37 won, 11 lost, **77%, a milestone**. All four games on Fractured Islands are won now. Riptide and
Pacific are still 1 of 4 each, and Clutch II is 2 of 4. On Land, b3 holds what b2 reached: 38 of 48, 79%, and no map lost from both seats.

**Legion's milestones on Land and Hybrid maps** (`l3`: fl1's base with `heavy=0.15 frig=0.1`; 48 games of each type against Q-Uber on the development maps, to 60 minutes): **Land 42 of 48, 88%, and Hybrid 34 of 48, 71%.** Both games on Hyde are
lost, and Skaro is 1 of 4. The other Hybrid maps are 2 to 4 of 4.

**Where the lost fabbers and extractors stand.** Two games on Skaro and Bayrange were recorded in the client with a step of six seconds, to 800 s. On Bayrange, 14 of the 15 fabbers and 29 of the 32 extractors that Harrow lost had fewer than three
units of its own army within 150. The enemies in range were single Skiffs, Roamers, and Scillas, and small groups of Bolts. On Skaro it was 6 of 10 and 16 of 18, and there fighters and bombers killed the fabbers. Harrow's army was small
until 420 s (15 units against 32 on Bayrange), and after that large, and standing at home: 50 of 70 units within 140 of its first factory, in one to three groups. Q-Uber's was in 10 to 16 small groups all over the map. Series fe8 tries small
groups and patrols.

**Series fe8** (the Exiles' version e7; Canyon, Hyde, Castle, Bayrange, Skaro, and Meso), stopped after 71 of 96 games because nothing helped: 20 won, 28% (Land 38%, Hybrid 9%).

| Change | Settings | Score | On Land | On Hybrid |
|---|---|---|---|---|
| Attack groups of at most six | `band_max=6` | 0% ±10 | +8% ±13 | -19% ±9 |
| Five patrols of three | `picket=5 picket_n=3` | -23% ±9 | -25% ±13 | -17% ±11 |
| Four early fabbers, not six | `fab_early=4 fab_free=4` | -8% ±10 | -21% ±13 | +17% ±12 |
| Advanced factories sooner | `adv_mex=18 adv_one=20` | -8% ±10 | -12% ±13 | 0% ±12 |
| Bombers leave in groups of eight | `rain=8` | -17% ±10 | -25% ±13 | 0% ±12 |

So neither small groups nor patrols are the answer to the raiders. A patrol takes units from the army and doesn't meet them.

**Where the Exiles' metal goes** (thousands, as finished units up to that time, means of the games of fe8, both sides). On Hybrid maps, 23 games:

| | At 300 s: all | army | fabbers | towers | At 540 s: all | army | At 720 s: all | army |
|---|---|---|---|---|---|---|---|---|
| Harrow | 18.5 | 5.0 | 2.4 | 0.8 | 52.4 | 23.5 | 82.0 | 43.7 |
| Q-Uber | 18.2 | 7.1 | 1.1 | 0.2 | 57.1 | 29.3 | 99.0 | 55.7 |

Harrow puts metal into fabbers with every faction, and with the base game and the Bugs it has the larger economy at 540 s for it (48.9 against 44.4, and 46.2 against 42.1). With the Exiles it doesn't. Without the steps of growth, it has lost about
7.7 extractors by then, and Q-Uber 1.7, and an Exiles' extractor that survives is worth twice a new one. In the fights both sides lose the same.

On Land, 48 games, the armies are equal to 960 s and lose the same (50 against 48 at 960 s). Q-Uber wins with its economy: at 960 s it has put 10.1 thousand into 7.1 advanced extractors, and at 1,200 s 17.2 thousand, and has made 242 thousand of
metal into units against 184. **Harrow's Exiles never build one**, because their table had `deep_n=0`, from the mistake about its price.

**Series fe9** (the Exiles' version e7 with twelve changes to the opening; six Land and eight Hybrid maps, 448 games to 640 s): the change in the standing metal against Q-Uber's, and in the chance to win that the state at ten minutes gives.
One standard error is 0.03 and 2.6%.

| Change | Settings | Standing metal | Chance | On Land | On Hybrid |
|---|---|---|---|---|---|
| **No Hellnews** | `inferno=0` | **+0.09** | **+7.8%** | +10.3% | +5.8% |
| **No early towers** | `tower=0` | +0.04 | **+5.8%** | +9.6% | +2.9% |
| Attack groups of at most six | `band_max=6` | +0.04 | +3.0% | +5.4% | +1.2% |
| Fewer Tins | `exiles.spark=0.2` | +0.01 | +3.0% | +5.8% | +0.9% |
| Two scouts in the air | `eyes=2` | +0.01 | +2.9% | +0.7% | +4.6% |
| A land scout first | `exiles.eyes_land=1` | +0.01 | +1.2% | -1.3% | +3.0% |
| The air factory at two extractors | `air_mex=2` | +0.01 | +0.5% | +2.3% | -0.9% |
| Three fighters before more air fabbers | `wing=3` | +0.02 | +0.5% | -3.6% | +3.5% |
| Fewer bot factories | `heavy=0.15` | 0.00 | -0.3% | +0.3% | -0.7% |
| Fewer sea factories | `sea_max=2 sea_share=0.25` | +0.01 | -1.0% | -3.9% | +1.2% |
| More factories | `fac_per_mex=0.4` | +0.01 | -1.9% | -1.7% | -2.0% |
| Four tanks before fabbers | `guns_1st=4` | -0.03 | -2.4% | -4.6% | -0.8% |

`guns_1st` held the fourth fabber back only until the sixth extractor. It and `picket` of fe8 are out of the generator now, and in the history at 214311f.

The first two are adopted. Knowing the enemy sooner doesn't help, and neither does an army before fabbers. The chance is measured on base-game matches, and is far too high here: 68% on Land and 47% on Hybrid maps, where e7 won 38% and 9% of its
whole games. So the Exiles lose after ten minutes, and that fits the account above: Q-Uber has advanced extractors from then on.

In four trial games with `deep_n=5`, the first advanced extractor stood at 1,321 s with the advanced factory from 26 extractors on and four Luddites before the first advanced fabber, and at 720 and 840 s with 18 extractors and the fabber first.

**Series fe10** (e7 without Hellnews and early towers, and with `deep_n=5`; Canyon, Hyde, Castle, Bayrange, Skaro, and Meso; 96 whole games): 36 points, **38%: Land 28 of 48, 58%, and Hybrid 8 of 48, 17%**. e7 had 28% in fe8 (38% and 9%).

| Change | Settings | Score | On Land | On Hybrid |
|---|---|---|---|---|
| Advanced factories sooner | `adv_mex=18 adv_one=18` | **-19% ±9** | -21% ±13 | -17% ±11 |
| The first advanced fabber before four Luddites | `exiles.guns2=0` | 0% ±9 | +8% ±13 | -8% ±11 |
| Three advanced fabbers, not one | `exiles.hands2=3` | -4% ±9 | 0% ±13 | -8% ±11 |
| Attack groups of at most six | `band_max=6` | -4% ±9 | -8% ±13 | 0% ±11 |
| Two scouts in the air | `eyes=2` | +6% ±9 | +12% ±13 | 0% ±11 |

The base is adopted, and `eyes=2` with it, because every measure of fe9 and fe10 has it above zero. The advanced factories stay at 24 extractors.

**What Harrow loses on the Hybrid maps** (means of the 48 games of fe10):

| | At 300 s: made | fabbers | lost | At 540 s: made | fabbers | lost | extractors | At 780 s: made | fabbers | lost |
|---|---|---|---|---|---|---|---|---|---|---|
| Harrow | 18 | 10.7 | 1.3 | 50 | 10.1 | 8.5 | 18.3 | 89 | 9.4 | 16.2 |
| Q-Uber | 18 | 5.8 | 0 | 56 | 9.3 | 0.8 | 22.6 | 113 | 11.0 | 3.5 |

("Made" is in thousands of metal, as finished units.) Up to 540 s Harrow wins the fights: it loses 10 thousand of army, and Q-Uber 15.2. But its fabbers die ten times as often, of every kind, while Q-Uber's work unharmed, and from 540 to 780 s Q-Uber makes 57
thousand to Harrow's 39. Harrow raids nobody: its army marches in one to three groups. The next series tries armed scouts (`prowl`): pairs of light bots with the task `Scout`. Such a group never goes back to the pool, so the threat response at home
can't call it off, it needs no known enemy, and it looks at metal spots first.

**No attack before the first enemy is known.** All attack entries ask for `EnemySurfacePresenceOnPlanet`. In debug games of e7 against Q-Uber, until 330 or 420 s, it was false until these times:

| Scouts | Skaro | Bayrange | Canyon | Meso |
|---|---|---|---|---|
| one in the air (e7), the first test | 245 | 125 | 180 | not played |
| the same again | 123 | 120 | 157 | 211 |
| the same, and scouts don't look at metal spots first (`spots=0`) | 240 | 181 | 189 | 272 |
| two in the air (`eyes=2`) | 125 | 99 | 151 | 300 |
| one on land and one in the air (`exiles.eyes_land=1`) | 121 | 30 | 154 | 92 |

One game for each number. The first army of 10 to 24 units waits at home for that long. Harrow's Exiles have their first air factory at 159 s and the first scout at 186 (medians of 45 games of fe8), because the factory waits for
four extractors and comes after power.

**Armed scouts don't help.** Four short games with `prowl=4` beside four without it looked good: 39 fabbers lost against 64, though 89 extractors against 59. The full series showed the opposite.

**Series fe11** (the Exiles' settings after fe10; Canyon, Castle, Haze, Bayrange, Skaro, Meso, Shard, and Outreach; 128 games up to 960 s, an undecided game as half a point): **53%: Land 61%, Hybrid 48%**. Lead is the logarithm of the ratio of extractors
and armies at 780 and 930 s.

| Change | Settings | Score, ±4% | Lead, ±0.12 |
|---|---|---|---|
| **Four pairs of armed scouts** | `prowl=4` | **-9%** | **-0.30** |
| **Four hover tanks that raid alone** | `rovers=4` | **+7%** | +0.11 |
| Four fabbers first, not six | `fab_early=4 fab_free=4` | +2% | -0.05 |
| Three fighters before more air fabbers | `wing=3` | +1% | +0.06 |
| No radar but the first | `radar_mex=99` | -1% | +0.12 |
| Two air fabbers, not three | `air_fab=2 dive=2` | -1% | -0.01 |
| More air factories | `air_more=1.0` | -2% | -0.05 |
| Fewer Tins | `exiles.spark=0.2` | -4% | -0.04 |

**Where the lead goes** (the 64 games of fe11 without `prowl`): Harrow has the larger army, 12.8 thousand against 10.2 at 540 s and 24 against 18 at 780, and as many extractors at 540 s. From 780 to 930 s Q-Uber makes 45 thousand and Harrow 28. Q-Uber
has 3.6 advanced extractors at 780 s and 6.3 at 930, and Harrow at most 0.5. On Hybrid maps Harrow has lost 27 extractors by 930 s, 11 of them new, and Q-Uber 14. It has lost 18 fabbers, and Q-Uber 8.

Both sides turn all that they earn into units, so income decides. Metal a second, from the extractors that stand (all of fe11):

| | 300 s | 450 s | 600 s | 750 s | 930 s |
|---|---|---|---|---|---|
| Hybrid: Harrow | 75 | 125 | 156 | 170 | 176 |
| Hybrid: Q-Uber | 76 | 132 | 173 | 210 | 261 |
| Land: Harrow | 72 | 123 | 176 | 209 | 227 |
| Land: Q-Uber | 71 | 119 | 171 | 217 | 271 |

On Hybrid maps Harrow stays at 20 extractors from 600 s on, and Q-Uber goes on to 25 and adds six advanced ones, which bring 61 of the 85 that it is ahead.

**The advanced factory takes too long to build.** Medians in seconds:

| | 18 extractors | Factory | Advanced fabber | Advanced extractor |
|---|---|---|---|---|
| Harrow's Exiles, `adv_mex=24` (fe10) | about 400 | 886 | | 1,021 |
| Harrow's Exiles, `adv_mex=18` (fe10) | about 400 | 600 to 645 | | 751 to 840 |
| Q-Uber's Exiles (fe10) | 423 | about 500 | about 540 | 600 to 630 |

In six debug games with `adv_mex=18` the build starts at 360 to 420 s and takes 120 to 200 s, or never ends. The Exiles' advanced factory costs 3,600 metal, and their fabbers build at 6 and 10 a second, so one alone needs six to ten minutes. The other cause
is the engine's base threat response: while an enemy is remembered near a base, it takes every unit in the pool, so Harrow's larger army stays at home while small groups of Q-Uber's raid. Series fe12 tests answers to both: more helpers (`adv_lo=5`), and small
attack groups that form as soon as two units are free (`raid`), or attacks from one unit on (`att_min=1`).

**Series fe12** (`races=exiles`; Canyon, Hyde, Castle, Bayrange, Skaro, and Meso; 94 games up to 1,500 s, an undecided game as half a point): **38%: Land 64%, Hybrid 11%**. Two more games were stopped for memory.

| Change | Settings | Score | On Land | On Hybrid |
|---|---|---|---|---|
| Groups of two that attack at once | `raid=6` | +4% ±6 | +10% ±10 | -3% ±7 |
| Attacks from one unit on | `att_min=1` | +5% ±6 | -6% ±10 | +17% ±7 |
| At least five helpers on an advanced factory | `adv_lo=5` | -1% ±6 | -10% ±10 | +10% ±8 |
| Advanced factories sooner | `adv_mex=18 adv_one=18` | +1% ±6 | +6% ±10 | -5% ±8 |
| **Four hover tanks that raid alone** | `rovers=4` | +7% ±6 | +10% ±10 | +4% ±8 |

`rovers=4` gains seven points here and seven in fe11, 7 ±3 together, so the Exiles have it now. Nothing else is adopted. The Hybrid maps need more than any of these brings.

**Series fe13** (`races=exiles` with `rovers=4`; Bayrange, Skaro, Meso, Shard, Outreach, Pacific, Riptide, and Fractured Islands; up to 1,500 s, an undecided game as half a point): **31%** over 52 counted games. Twelve were stopped for memory.

| Change | Settings | Score |
|---|---|---|
| **An advanced factory at 14 extractors, with the Commander's help** | `adv_mex=14 adv_one=14 com_adv=905 adv_lo=4` | **-23% ±8** |
| Attacks from one unit on | `att_min=1` | -1% ±9 |
| Three advanced fabbers before Luddites | `guns2=0 hands2=3` | +1% ±9 |
| **Fewer factories** | `fac_per_mex=0.2 fac_alone=0.3 fac_hot=0.4` | **-21% ±9** |

The versions without the first and the last have 7 of 15. Fractured Islands and Riptide are won (3.5 of 5 and 6 of 8), and the land-and-water maps are lost: Bayrange 0 of 3, Shard 0 of 6, Outreach 1 of 8, Skaro 1 of 6, and Meso 1.5 of 8. An early advanced
factory has now cost the Exiles points in three series.

**Where the Exiles fall behind there** (13 games of the better versions on those five maps, thousands of metal, Harrow against Q-Uber): made by 420 s 32.3 against 33.3, by 600 s 59.5 against 67.0, and by 900 s 111.4 against 143.1. Both lose the same. From 420
to 660 s Harrow turns 85% of what its extractors give into units, and Q-Uber 88 to 97%. On Land Harrow reaches 90 to 96%.

**The reason is power.** Debug entries (`probe=2`) log how full Harrow's own stores are. Share of the checks, five Hybrid maps:

| Seconds | 180 | 240 | 300 | 360 | 420 | 480 | 540 | 600 |
|---|---|---|---|---|---|---|---|---|
| Energy store above 2% | 49 | 44 | 56 | 66 | 55 | 42 | 73 | 96 |
| Metal store above 50% | 7 | 12 | 33 | 67 | 62 | 75 | 50 | 12 |
| Metal store above 95% | 0 | 1 | 26 | 50 | 57 | 29 | 11 | 8 |

So for five minutes the energy is gone half of the time, while metal runs over. The unit specs say why. Energy for each metal that a builder spends:

| | Tank and bot factory | Tank fabber | Bot fabber | Air fabber | Extractor's metal a second |
|---|---|---|---|---|---|
| Base game | 25 | 64 | 75 | 89 | 7 |
| Bugs | 25 and 37 | 67 | | 89 | 7 |
| Legion | 45 | 65 | 72 | 80 | 7 |
| Exiles | 45 | 60 | 83 | 89 | 5, then 7 and 9 |

The rule for power, 0.55 plants for each extractor, was tuned with the base game. The Bugs' costs are like the base game's, and they are the faction that does best. On four Orbital maps Legion's energy is gone nearly all of the time from 240 to 420 s
too, but its metal is short as well, and with `pw_mex=0.7` it gains nothing. Series fe14 tests more power for the Exiles.

**Series fe14** (the Exiles; the eight Hybrid maps, 252 games up to 780 s): the change in the chance to win that the state at 770 s gives, and the power plants that the change really added. One standard error of the chance is 3.7%.

| Change | Settings | Chance | Power plants at 180, 300, 420, 600 s (mean 5.3, 7.9, 10.5, 14.3) |
|---|---|---|---|
| Two air fabbers, not three | `air_fab=2` | +4.8% | 0, -0.1, -0.2, -0.1 |
| Fewer naval factories | `sea_max=3 sea_share=0.3` | +2.8% | -0.2, +0.2, -0.4, +0.5 |
| Four power plants in the opening | `open_pw=4` | +0.7% | -0.2, -0.1, 0, -0.1 |
| More builders on power in an emergency | `pw_em_n=4 bal_n=5` | -0.9% | -0.2, +0.8, +1.3, +0.6 |
| Fewer land fabbers | `fab_early=4 fab_free=4` | -1.2% | -0.2, -0.3, -0.4, -0.4 |
| More power allowed for each extractor | `pw_cap=1.4 bal_cap=1.5` | -2.6% | +0.8, +0.1, -0.7, +1.3 |
| The air factory at seven extractors | `air_mex=7` | -3.9% | 0, -0.1, -0.3, -0.2 |
| Different values in tests that Harrow's builds don't use | `edem=0.95 edrain=0.95` | -4.7% | +0.1, -0.1, -0.4, -0.3 |
| More power ahead of need | `pw_mex=0.8` | -5.9% | +0.3, +0.6, 0, +0.3 |
| Power at a smaller metal store | `bal_m=0.1 bal_e=0.7` | -6.0% | +0.4, 0, +0.1, 0 |

The settings in the last row but two change nothing in Harrow, so -4.7% is what chance alone can give, and no result here is clearly larger. The series doesn't answer its question either: the four power settings added less than one plant to about ten, alone or together.
So something else than these limits holds the power plants back. Harrow's Exiles have about as many as Q-Uber's (14.3 against 15.4 at 600 s), and still run out.

**The air fabbers come late.** Means for the base game's Harrow (m2b, 20 games) and the Exiles' (fe14, 158 games) on Bayrange, Skaro, Meso, Shard, and Outreach, where the Exiles do worst:

| | 120 s | 180 s | 240 s | 300 s | 420 s |
|---|---|---|---|---|---|
| Air fabbers, base game | 0.4 | 1.6 | 2.9 | 3.2 | 3.1 |
| Air fabbers, Exiles | 0.1 | 0.4 | 0.9 | 1.5 | 2.1 |
| Land fabbers lost, base game | 0 | 0.1 | 0.5 | 0.5 | 1.1 |
| Land fabbers lost, Exiles | 0 | 0 | 0.6 | 1.7 | 4.0 |

At 150 s, 85% of the base game's games have an air factory, and 42% of the Exiles' (fe13). The first air factory has priority 830, and the land factories have 868. With the Exiles' slower fabbers and factories the second land factory takes the turn. Their air fabber
is the fastest fabber of all factions (speed 50, against 30 for the base game's), and their land fabbers walk at 10 and 18. fe9's `air_mex=2` changed only when the air factory may stand, not its priority, so it couldn't help. Series fe15 raises the priority (`air_pri=872`).

The ten-minute predictor holds for the Exiles too: fitted on base-game matches, it puts a won and a lost Hybrid game of theirs in the right order in 95% of the pairs (302 games of fe7, fe8, and fe10 to fe13). Only its mean is too high, 32% where 24% was won.

**Series fe15** (the Exiles; the eight Hybrid maps, 256 games up to 780 s): the change in the chance to win that the state at ten minutes gives, with one standard error of 4.1%, and what the change did to the number of extractors at 180 and 600 s (means 7.6 and 18.7). The chance was 44% over all versions.

| Change | Settings | Chance | Extractors |
|---|---|---|---|
| **Extractors before land and naval factories** | `mine_pri=872` | **+14.3%** | +0.9, +2.1 |
| No radar but the first | `radar_mex=99` | +8.0% | +0.1, +1.1 |
| The Commander's extractors before factories | `com_pri=872` | +4.2% | +0.1, +0.4 |
| The first air factory before the second land factory | `air_pri=872` | +3.0% | +0.3, +1.1 |
| More air factories | `air_more=1.0` | +1.3% | -0.1, +1.2 |
| More factories only on a fuller store | `bank=0.7` | +0.7% | -0.1, 0 |
| Five air fabbers, not three | `air_fab=5` | -1.3% | +0.1, +0.3 |
| Five extractors in the opening | `open_mex=5` | -4.6% | -0.4, -1.2 |
| Three land fabbers first, not six | `fab_early=3 fab_free=3` | -4.9% | -0.8, -1.3 |
| One scout, not two | `eyes=1` | -5.2% | +0.2, -0.4 |

`mine_pri` gains more than three standard errors, and it gains on seven of the eight maps (nothing on Skaro). The Exiles have it now. A radar uses 150 energy a second, which the Exiles don't have, and `radar_mex=99` had the better lead in fe11 too. It, `com_pri`, and `air_pri` go into series fe16,
which plays whole games, with attacks from one unit on (`att_min=1`) and fewer naval factories (`sea_max=2 sea_share=0.25`). `air_pri` does what it should: 0.5 more air fabbers at 180 s, and 0.6 at 300.

**Series fe16** (the Exiles with `mine_pri=872`; the same eight maps, 128 games up to 1,500 s, an undecided game as half a point): **43%**, where fe13 had 31%. Lead is the logarithm of the ratio of extractors and armies at 900 and 1,200 s.

| Change | Settings | Score, ±7% | Lead, ±0.17 | Chance at ten minutes, ±5.3% |
|---|---|---|---|---|
| **Fewer naval factories** | `sea_max=2 sea_share=0.25` | **+12%** | +0.33 | +6.4% |
| **Attacks from one unit on** | `att_min=1` | **+10%** | +0.11 | -3.8% |
| No radar but the first | `radar_mex=99` | -1% | +0.01 | +2.2% |
| The Commander's extractors before factories | `com_pri=872` | -7% | -0.17 | -8.3% |
| The first air factory before the second land factory | `air_pri=872` | -12% | -0.32 | -8.4% |

The last two looked good at ten minutes in fe15, where extractors didn't come first yet. With them first, they cost. On Hybrid maps `att_min=1` now has +10% ±4 over fe12, fe13, and fe16 together. The gain of fewer naval factories is less sure: on Hybrid maps earlier series gave
-4% ±6 (fe5, with fewer Hardtacks as well), +1% (fe9), and +3% ±4 (fe14). The Exiles have both now, the first as `lone=1`, which gives one faction in a tree with others an attack rule for its own units.

By map: Fractured Islands 11.5 of 16, Shard 10.5, Riptide 9, Pacific 6.5, Skaro 5.5, Meso and Outreach 5, Bayrange 2.5. On the last five, Q-Uber has 25 basic and 6.7 advanced extractors at 960 s against 22 and 0.3. It lost 5.5 land and air fabbers until then, and Harrow 19. By 1,080 s Q-Uber has nine
thousand metal standing in advanced factories, and Harrow one. Series fe17 tries ten changes to the middle game.

**Series fe17** (the Exiles with `lone=1 sea_max=2 sea_share=0.25`; the same eight maps up to 1,500 s, an undecided game as half a point): **38%** over 243 counted games. The other 13 were stopped for memory. Half of the games carry
the change that does the most harm, so the average is lower than fe16's. Lead is taken as in fe16.

| Change | Settings | Score, ±5% | Lead, ±0.12 | Chance at ten minutes, ±4% |
|---|---|---|---|---|
| **Three advanced fabbers first, instead of four advanced fighters and then one** | `guns2=0 hands2=3` | **+8%** | +0.25 | **+14.9%** |
| More factories for each extractor | `fac_per_mex=0.4 fac_alone=0.55` | +3% | -0.03 | -1.2% |
| Small groups attack an enemy up to twice as strong | `beh_band=2.0` | +2% | +0.13 | +2.6% |
| Defence towers | `tower=0.05` | 0% | +0.08 | -1.0% |
| More flak | `flak=0.2` | 0% | -0.04 | -3.0% |
| Eight Roamers for raids | `rovers=8` | -3% | -0.07 | +0.4% |
| More air fabbers | `air_fab=5` | -3% | -0.07 | +2.9% |
| Bombers from ten on | `rain=10` | -3% | -0.03 | -2.0% |
| The advanced factory at 18 extractors | `adv_mex=18 adv_one=18 adv_lo=5` | -6% | -0.13 | -1.9% |
| **Ships wait for a larger fleet** | `fleet_min=4 fleet_pool=8` | **-13%** | -0.35 | -5.5% |

The Exiles take the first line. It helps on every map, from +1% on Outreach to +30% on Riptide.

By map: Fractured Islands 70%, Shard 54%, Pacific 48%, Skaro 47%, Riptide 35%, Meso and Outreach 32%, Bayrange 30%.

**Series fe18** (the Exiles with `hands2=3`; the same eight maps and limits): **41%** over 249 counted games. The other seven were stopped for memory.

| Change | Settings | Score, ±5% | Lead, ±0.12 | Chance at ten minutes, ±4% |
|---|---|---|---|---|
| Twice the Meerkats | `more=Meerkat:0.16` | +7% | +0.13 | -2.5% |
| No battle fabbers beyond the ordinary ones | `vfab=0` | +7% | +0.09 | +2.2% |
| Any fabber may raise an advanced factory | `any_fab=1` | +4% | +0.07 | +4.8% |
| The advanced tank factory, not the bot factory | `works2=tank any_fab=1` | +4% | +0.01 | -0.7% |
| Default task for extractors from ten on | `mine_safe=10` | +1% | +0.07 | +2.8% |
| At least five helpers on it | `adv_lo=5` | +1% | -0.04 | -2.0% |
| More fabbers | `fab_early=9 fab_free=9 fab_max=14` | +1% | +0.06 | -1.6% |
| Ships attack alone | `fleet_min=1 fleet_pool=1` | -1% | +0.06 | +2.7% |
| Five advanced fabbers, not three | `hands2=5` | -3% | -0.09 | -5.5% |
| Four fighters early | `wing=4` | -4% | -0.09 | -5.4% |

No change stands out. The first three are above zero by most measures, and `mine_safe=10` had +11% ±7 and +9% ±14 before, so these four go into the next base (e10), and the next series shows what they bring together.

**What the two armies do, from seven games recorded in the client with positions** (e9 against Q-Uber on Outreach, Skaro, Meso, and Bayrange). A side's own third is where its own home is more than twice as near as the enemy's.

| Seconds | Harrow's army: own third, middle, their third | Q-Uber's |
|---|---|---|
| 200 to 300 | 91%, 8%, 2% | 54%, 41%, 5% |
| 300 to 400 | 71%, 25%, 3% | 44%, 39%, 17% |
| 400 to 500 | 64%, 27%, 9% | 46%, 38%, 16% |
| 700 to 800 | 67%, 28%, 5% | 57%, 38%, 5% |

So the fights are at Harrow's home. Up to 500 s, a fabber in its own third dies there 13 times in 100 minutes with Harrow, and 3 times with Q-Uber. Harrow knows the enemy at 139 s (median of 16 short games). After that the pool is empty in half to
nine tenths of the checks, and Q-Uber's army is too strong for the odds (`beh_band=1.2`) in a tenth to a third of them. A scout on land (`eyes_land=1`) knows no sooner, 134 s. A bot factory first (`first=bot`) knows at 125 s, and leaves a third of the army at 300 s.

**The mix of units isn't the reason.** Twenty mixes of basic units with 8% Meerkats met the mix that Q-Uber's Exiles have standing at 600 s, and the one at 780 to 960 s, on the bench, 8,000 metal a side, six fights for each number, with a standard error of 0.07:

| Mix | against the army at 600 s | at 780 to 960 s |
|---|---|---|
| **what Harrow builds: 46% Bolts, 24% Tins, 10% Roamers, 6% Hunters, 6% Cubs** | **+0.11** | **+0.36** |
| Bolts | -0.03 | +0.07 |
| Bolts and Cubs, half and half | -0.13 | -0.02 |
| Tins and Hunters | -0.20 | +0.25 |
| Bolts, Tins, and Hunters | -0.25 | +0.24 |
| Cubs | -0.33 | -0.24 |
| Bolts and Tins | -0.51 | -0.20 |
| Tins | -0.52 | -0.28 |
| Hunters | -0.67 | -0.23 |
| Hellnews | -0.82 | -0.75 |

The other eleven lie between these. A second bench took one kind out of Harrow's mix at a time, doubled one, or changed the share of Meerkats to 4 or 14%, eight fights each: every variant is at -0.14 to +0.12 and +0.20 to +0.39. So any mix of several kinds will do,
and at equal cost Harrow's army beats Q-Uber's. Meerkats that go with a group (`seers=1`) did as well there as Meerkats in the line.

**Harrow has the metal and not the energy.** What the extractors give and what each side turns into units, metal a second on Bayrange, Skaro, Meso, Shard, Outreach, and Riptide (fe18, 186 games):

| Seconds | 300 | 420 | 540 | 660 | 780 | 900 | 1,080 |
|---|---|---|---|---|---|---|---|
| Harrow: income, used | 79, 74 | 117, 102 | 145, 129 | 164, 149 | 174, 158 | 181, 166 | 191, 174 |
| Q-Uber: income, used | 75, 71 | 117, 104 | 154, 147 | 181, 179 | 209, 206 | 234, 232 | 267, 277 |

In eight debug games of e10, Harrow's energy store is empty in 13 to 23% of the checks from 300 to 720 s and in half of them after that, and its metal store runs over in up to half of the checks at 480 s and from 780 s on. Both sides have about the same number of power plants (17.2 and
15.8 at 780 s). But Harrow has 4.9 radars and 7.4 Meerkats standing then, and Q-Uber no radar and 1.8 Meerkats. Each of them uses 150 energy a second, 1,850 a second together against 270. That is a fifth of Harrow's power, and what a factory needs to turn 41 metal a second into units.
A radar costs 200 metal, and Legion's and the Bugs' use 300 energy a second. Series fe19 tests fewer of both.

**Series fe19** (the Exiles' version e10; the same eight maps and limits, 256 games): **40%**.

| Change | Settings | Score, ±5% | Lead, ±0.12 | Chance at ten minutes, ±4% |
|---|---|---|---|---|
| Two Meerkats go with each attack group | `seers=1` | +7% | +0.20 | +2.0% |
| No radar but the first | `radar_mex=99` | +5% | +0.19 | +5.3% |
| The advanced factory at 34 extractors | `adv_mex=34 adv_one=36` | +3% | +0.06 | -2.2% |
| The Commander stops at eight extractors | `com_mine=8` | +2% | +0.02 | +2.4% |
| Fewer Meerkats | `more=Meerkat:0.06` | -1% | +0.07 | +2.0% |
| The advanced tank factory | `works2=tank` | -1% | -0.10 | -3.7% |
| More power allowed for each extractor | `pw_cap=1.4 bal_cap=1.6` | -2% | -0.06 | -3.6% |
| Flak in the defence squad | `flak_in=Defense` | -2% | -0.06 | -5.1% |
| Extractors near the main base first | `mine_sort=FromMainBase` | -2% | -0.05 | -0.9% |
| Small groups attack an enemy up to twice as strong | `beh_band=2.0` | -9% | -0.15 | +0.2% |

Without radars, Harrow turned hardly more metal into units (157 a second at 780 s, against 154 with them), so the energy that they use isn't what holds it back. `radar_mex=99` was above zero in fe11, fe15, and fe19 all the same, and near it in fe16.

**The advanced factory is hardly ever built.** On the six maps that go worst, Harrow has 27 extractors at 900 s in the games that it wins or draws, and 0.1 to 0.2 advanced factories, though the setting asks for one at 24 to 26. Over all of fe19 only 31% of the
games with that setting have one, at 945 s, and Q-Uber has one in 88%, at 510 s, and 10 advanced extractors at 1,200 s against 0.5. With the factory at 18 extractors (fe17) it stood 270 s after the 18th extractor.

Two things hold it up, by 24 debug games on the same six maps. The Exiles' extractors have priority 872 and the advanced factory 865, so while a metal spot is free nobody starts it. And then one to three fabbers build it, which takes 150 to 270 s even against an idle enemy.
Medians, with Q-Uber's first advanced extractor at 618 s:

| Settings | Factory started | Factory done | First advanced extractor |
|---|---|---|---|
| `adv_mex=24` | 690 | seldom | seldom |
| `adv_mex=18` | 421 | 871, or never | |
| `adv_mex=18 adv_up=10` (the factory above the mines) | 333 | 497 | 631 |

The last one is as early as Q-Uber, and has only 14 to 18 extractors at 600 s, against 21 to 27. Its games went worse. So the early factory waits until the Exiles hold their ground.

**An Exiles' extractor doesn't grow without AI Bugfixes.** It grows from 5 to 7 metal a second after 120 s, and to 9 after another 150, by a weapon that a player fires by hand (`t_metal_extractor_0_weapon.json` has `manual_fire`). AI Bugfixes ships one that fires by itself. Until
2026-12-27 the match runner loaded that mod only when Queller played, so in every game against Absurd, an idle enemy, or another Harrow nobody's extractors grew. **Harrow requires AI Bugfixes since then** (Quitch's decision), and the runner loads it in every game that Harrow plays.

**In peace the Exiles' economy is as good as Q-Uber's.** Harrow without its attack groups, against an idle enemy, beside a copy of Q-Uber without its attack groups (a subagent made the copy, and nobody read it here), eight maps, with AI Bugfixes loaded:

| At | Extractors | Metal a second | All metal made, thousands |
|---|---|---|---|
| 540 s | 28.3 against 24.1 | 204 against 181 | 51.6 against 50.1 |
| 660 s | | | 75.8 against 76.3 |
| 780 s | | 289 against 326 | 104.3 against 109.7, and 69.5 against 61.4 in the army |

In the war of fe19 the income at 540 s is 140 against 152, and 166 against 214 at 780. So up to eleven minutes the difference is made by contact with the enemy, not by the build order.

**Who has to attack, and who has to defend?** Each side played against the peaceful copy of the other, on the eight maps from both seats, up to 660 s. Means at 540 s:

| Game | Fabbers lost, Harrow and Q-Uber | Extractors, Harrow and Q-Uber |
|---|---|---|
| Both at war (fe19) | 7.2 and 2.2 | 17.9 and 18.6 |
| Harrow peaceful, Q-Uber at war | 10.8 and 0.1 | 12.9 and 24.2 |
| Harrow at war, Q-Uber peaceful | 0.8 and 4.5 | 26.5 and 14.9 |

- **Harrow's army saves a third of its fabbers:** 7.2 die with it, and 10.8 without it.
- **Its attacks are half as good at raiding as Q-Uber's.** They start a minute later (first fabber kills at 360 s, against 300 s), and against an enemy that never attacks they kill 4.5 fabbers where Q-Uber's kill 10.8.

**Both sides are equal up to 780 s, and only one of them has paid for the future by then** (all 256 games of fe19, thousands of metal in everything made so far):

| At | All | Factories | Fabbers | Radars | Advanced factories, fabbers, and extractors | Army standing | Extractors |
|---|---|---|---|---|---|---|---|
| 540 s | 43.5 against 46.8 | 6.1 against 5.0 | 3.3 against 1.9 | 0.5 against 0 | 0 against 3.7 | 13.1 against 12.3 | 17.9 against 18.1 |
| 660 s | 60.9 against 66.8 | 7.4 against 5.7 | 4.0 against 2.2 | 0.7 against 0 | 0 against 7.1 | 16.9 against 16.4 | 19.4 against 19.3 |
| 780 s | 79.3 against 91.6 | 8.4 against 6.3 | 4.7 against 2.7 | 0.8 against 0 | 0.1 against 11.4 | 19.6 against 20.7 | 20.0 against 20.6 |
| 900 s | 98.4 against 121.4 | 9.2 against 7.0 | 5.5 against 3.1 | 0.9 against 0 | 0.5 against 16.3 | 21.1 against 26.5 | 20.1 against 22.1 |

By 660 s Harrow has put 4.2 thousand more into basic factories, fabbers, and radars, which is more than the price of an advanced factory (3.6 thousand), and has no more extractors for it. The games that are lost are lost early: those have 16.4 extractors against 20.5 at 540 s,
and the ones that are won 19.9 against 14.2. The 48 undecided ones are even at 780 s, and then Q-Uber's income grows away from Harrow's.

**What kills the fabbers,** in six games recorded in the client with a reading every five seconds, on Meso, Bayrange, and Outreach up to 540 s: Harrow lost 43, and Q-Uber 13. Of Harrow's, 25 fell to land units, seven to fighters (air fabbers), six to ships, and five to bombers. Fourteen of the 43 died to Hellnews (`tank_wheel`: 115 metal, speed 20, range 30), more than to any other unit. Q-Uber builds them one by one from about 100 s on, and each walks straight across: about 90 to 130 s after it's built, it's 1,000 from home. Harrow gave them up in fe9, because they are the worst unit in a line of battle. Its Bolts and Tins (speeds 10 and 14) don't get to a fabber in time. The deaths "with nothing near" of the older recordings came from their step of 27 s.

**Early raiders of its own don't help Harrow.** With `hounds=5` a tank factory builds a Hellnew after the third fabber whenever fewer than five are standing, and each leaves for the enemy by itself. With `sting=4` there are four early bombers, and every bomber raids in a group of two to four instead of waiting for a large one. Four games up to 480 s on Bayrange and Outreach, from both seats:

- 98 Hellnews were built, 11 thousand metal, and 82 were lost. Most met Q-Uber's army 200 to 500 from home, about 40 s after they were built. Only a quarter came farther than 800, and they killed one fabber. Q-Uber's own Hellnews get through, because Harrow's army stands at home at that time.
- The bombers killed five of the eight fabbers that Q-Uber lost.
- Harrow lost 18 fabbers, 4.5 a game, against 5.2 a game without the raiders. None of them died to a Hellnew.

So `hounds` stays off, and `sting` goes into the next series.

**Harrow's army leaves home when its first scout has seen the enemy, and that is late.** 17 recorded games against Q-Uber's Exiles, medians, in seconds:

| | First unit within 600 of the enemy's first factory | Third fighter farther than 250 from home |
|---|---|---|
| Meso, Outreach, and Skaro: Harrow, Q-Uber | 250, 130 | 268, 172 |
| Bayrange: Harrow, Q-Uber | 90, 113 | 187, 144 |

An enemy raider at Harrow's base doesn't start its attacks: on the first three maps up to 48 units stood at home until a Dragonfly had come near the enemy. The scout comes from the first air factory, which stands at 125 to 272 s on the land-and-water maps, and Q-Uber's at 95 to 100 s (medians of fe19).

Still, it doesn't decide the games. Within each map and start place of fe17, fe18, and fe19, the half of the games with the earlier scout has the same score as the other half (-1%, +10%, and -8%, each ±6), and an air factory before the second land factory (`air_pri=872`) cost 12% ±7 in fe16.
A land scout is the cheap way to try: `spy=2` builds two Meerkats after the third fabber and sends them out alone. In three games they came near the enemy at 158 to 221 s, and the army left 30 to 80 s after that. It goes into the next series as well.

**Harrow needs twice the fabbers for the same extractors.** Six recorded games of e10 against Q-Uber on Meso, Bayrange, and Outreach. By 420 s of fe19, Harrow had made 1.3 thousand metal more in fabbers on the maps that go worst (Outreach, Meso, and Skaro), and 2.5 thousand less in aircraft, with 0.3 thousand less in extractors.

| Seconds | 30 to 180 | 180 to 300 | 300 to 420 | 420 to 540 |
|---|---|---|---|---|
| Fabber-minutes on land: Harrow, Q-Uber | 57, 40 | 82, 49 | 84, 66 | |
| Share of the time that they walk | 35%, 52% | 62%, 63% | 64%, 64% | |
| Mean length of a walk | 193, 204 | 339, 356 | 538, 356 | 566, 409 |
| Share of all walking that ends at a new power plant or factory | 15%, 3% | 14%, 4% | 31%, 6% | 27%, 5% |

- **Up to 180 s they mostly stand still.** There isn't enough metal for six of them to build at full speed.
- **From 300 s on a third of their walking is the way home.** Every power plant and every factory looks for a site in the main base first, so a fabber that has just finished an extractor far out walks about 500 back to put up a plant, and then out again. On that way it also meets the raiders.

`near_pw=1` and `near_fac=1` take the base nearest to the builder first. The rules are the same for every faction. Series fe21 tests both.

**Series fe21** (the Exiles' version e11: e10 with `seers=1` and `radar_mex=99`; twelve Hybrid maps up to 1,500 s, an undecided game as half a point): **45%** over 175 counted games. The other 17 were stopped for memory, eleven of them on Bayrange.

| Change | Settings | Score, ±5% | Lead, ±0.13 | Chance at ten minutes, ±4.6% |
|---|---|---|---|---|
| The advanced factory at 34 extractors | `adv_mex=34 adv_one=36` | +7% | +0.09 | +0.4% |
| Early bombers, and pairs of bombers | `sting=4` | +3% | +0.05 | -2.6% |
| Safe routes from the start | `mine_safe=1` | +2% | +0.11 | +1.1% |
| Factories near the builder | `near_fac=1` | +1% | +0.04 | +2.3% |
| Two Meerkats that scout early | `spy=2` | -2% | +0.07 | +5.4% |
| More factories for each extractor | `fac_per_mex=0.4 fac_alone=0.55` | -2% | -0.14 | -7.0% |
| Fabbers help factories only on a full store | `lend=0.8` | -9% | -0.19 | -0.6% |
| Power plants near the builder | `near_pw=1` | -9% | -0.17 | -1.6% |

`adv_mex=34` had +3% ±5 in fe19 too, so the Exiles have it now. `near_pw`, `near_fac`, and `hounds` left the generator. The tag `b4` has all three.

By map: Fractured Islands 93%, Pacific 72%, Shard 55%, Kelvin 50%, Riptide 44%, Clutch II 41%, Outreach and Skaro 38%, Amplus 31%, Bayrange 30%, Meso 28%, Gargantuan 22%. So Harrow wins where the two land armies can't meet.

**The other factions win by trading better.** The same twelve maps, thousands of metal at 540 s, Harrow against Q-Uber:

| | Made in all | Army standing | Army lost | Extractors | Fabbers lost |
|---|---|---|---|---|---|
| Base game (m2c, 73%) | 46.9, 41.4 | 15.4, 8.4 | 10.7, 13.4 | 19.0, 16.6 | 4.3, 2.7 |
| Legion (l5, 71%) | 43.8, 42.6 | 13.3, 8.7 | 9.1, 14.1 | 19.8, 16.1 | 4.1, 2.6 |
| Bugs (b4, 79%) | 46.0, 39.8 | 15.3, 7.3 | 10.2, 16.0 | 19.0, 15.1 | 8.1, 4.0 |
| Exiles (fe21, 45%) | 43.0, 45.3 | 12.3, 11.4 | 11.7, 13.6 | 17.7, 18.8 | 6.9, 2.1 |

**More than half of the Exiles' early army is support.** At 240 s 54% of the metal in Harrow's land army is in Roamers, Meerkats, flak, and Hunters, and at 480 s 45%. With Q-Uber it's 26% and 34%. Each kind has its own share or number, and together they leave little for fighters.
Small groups on the bench, against what Q-Uber has in the field at 330 s (38% Bolts, 24% Hellnews, 19% Cubs, 10% flak, 8% Meerkats), eight to ten fights for each number:

| Mix | 1,600 metal | 4,000 metal |
|---|---|---|
| **what Harrow has at 330 s: 26% Tins, 21% Bolts, 20% Roamers, 14% Meerkats, 13% flak, 7% Hunters** | **-0.14** | **-0.06** |
| without the flak | -0.29 | |
| without the Roamers | -0.22 | |
| without Roamers and Hunters | +0.19 | |
| Tins and Bolts with 13% flak | +0.57 | +0.36 |
| Tins and Bolts with 14% Meerkats | +0.41 | |
| Tins and Bolts with 20% Roamers | +0.63 | |
| Tins and Bolts with 20% Hunters | +0.65 | |
| Tins and Bolts | +0.55 | +0.28 |
| Tins, Bolts, and Cubs | +0.59 | +0.58 |
| **Bolts and Cubs** | **+0.74** | **+0.64** |
| Bolts | +0.71 | |
| Tins | +0.69 | |
| Cubs | +0.60 | |
| Hellnews, Roamers, Hunters, each alone | -0.59, -0.64, -0.74 | |

One kind of support at up to a fifth costs nothing, and all of them together lose the fight. The bench with 8,000 metal against the army of 600 s didn't show this: there the full mix was the best. The new option `core=0.25` lets support units be a quarter of the land army together.

**Submarines go with Harrow's losses, but the fleet isn't the reason.** Within each map and start place of fe16 to fe21 (1,038 games), each thousand metal that Q-Uber has put into Scillas by 420 s goes with 12% ±1.4 fewer points for Harrow, and each thousand in Crocs with 5% ±1.2.
On the bench (3,500 metal a side, six places, both seats) Harrow's fleet of Crocs and Mortars beats Q-Uber's by +0.54 and Scillas alone by +0.76. With a quarter or a half of Scillas in it, it gets +0.26 and -0.06 against Q-Uber's. So the mix of ships stays.

**Series fe22** (the Exiles' version e12: e11 with `adv_mex=34 adv_one=36`; the same twelve Hybrid maps and limits): **51%** over 186 counted games. The other six were stopped for memory.

| Change | Settings | Score, ±5% | Lead, ±0.13 | Chance at ten minutes, ±4.6% |
|---|---|---|---|---|
| Support units are at most a quarter of the land army | `core=0.25` | +12% | +0.28 | +10.6% |
| More power plants | `pw_mex=0.7` | +11% | +0.17 | +2.3% |
| Fewer Cubs | `spark=0.3` | +9% | +0.31 | +7.3% |
| Fewer fabbers | `fab_early=4 fab_free=4 fab_max=8` | +3% | +0.03 | -0.6% |
| Roamers raid in threes | `rover_n=3` | +2% | +0.13 | +6.7% |
| Early bombers, and pairs of bombers | `sting=4` | +2% | 0.00 | -0.4% |
| Small groups attack only an enemy at most 0.8 times as strong | `beh_band=0.8` | -3% | -0.12 | -7.2% |
| Safe routes from the start | `mine_safe=1` | -4% | +0.03 | +1.1% |

The bench was right about the support units. The first three gain more than anything has since `mine_pri`, and they make version **e13**. Raids in threes would hold for every faction in the tree, and their gain isn't clear, so they stay out. If the three add up, e13 gets about two thirds of its points here.

By map: Pacific 88%, Kelvin 84%, Fractured Islands 75%, Clutch II 69%, Shard 63%, Amplus 47%, Outreach 44%, Gargantuan 34%, Riptide 31%, Bayrange 25%, Skaro 23%, Meso 22%.

**e13's Hybrid milestone** against Q-Uber (the same twelve maps, 48 games up to 60 minutes): **not reached, 24 of 47, 51%**. One game was void. Harrow won 19 of the 29 games that ended within 24 minutes and 5 of the 18 longer ones, so the series that stopped at 25 minutes hid the weakness.
In the 13 long games that it lost, means of Harrow and Q-Uber:

| Minute | Basic extractors | Advanced extractors | Land army, thousands of metal | Advanced factories |
|---|---|---|---|---|
| 9 | 17.9, 19.4 | 0, 0.5 | 6.8, 5.8 | 0, 1.0 |
| 12 | 21.5, 21.9 | 0, 3.2 | 10.0, 10.4 | 0, 1.3 |
| 15 | 23.5, 20.2 | 0, 6.5 | 13.7, 14.7 | 0, 1.7 |
| 18 | 23.5, 22.1 | 0.1, 9.2 | 16.5, 19.8 | 0.1, 2.1 |
| 24 | 20.2, 29.2 | 0.6, 14.7 | 14.7, 32.4 | 0.2, 4.2 |

They are even until 15 minutes, and then Q-Uber pulls away with its advanced extractors. Harrow's advanced factory waits for 34 extractors, and an even game never brings them. That goes together with the losses, but it needn't be what causes them: see series fe23 below.

**Every faction has its advanced factory late.** Median times in seconds over the games of at least 20 minutes, and the share of the games that got that far:

| Games that Harrow lost to Q-Uber | 28 extractors | Harrow's first advanced factory | Q-Uber's | Harrow's fifth advanced extractor | Q-Uber's |
|---|---|---|---|---|---|
| Base game, m2d's counted series | 963, 76% | never, 38% | 453, all | never, 23% | 693, all |
| Legion, l5's milestones | 871, 85% | 1,561, 57% | 633, all | never, 46% | 963, all |
| Bugs, b4's milestones | 1,140, 60% | never, 30% | 901, all | never, 15% | 1,231, all |
| Exiles, e13's milestone | never, 44% | never, 22% | 511, all | never, 16% | 871, all |

In the games that Harrow won it was late too: 991 to 1,982 s, 360 to 1,100 s after the 28th extractor. The price isn't what holds it up. Free metal spots and basic factories have a higher priority, so a fabber only looks at the advanced factory when nothing else is left to build.
Two options answer that: `adv_up` raises the factory above both, and `adv_works` starts one from a number of basic factories on, however few extractors there are. `adv_up=65` had -8% ±8 with Legion in series fl2, whose games stopped at 35 minutes, and starting at 16 to 24 extractors cost points in most series,
all of them with games that were cut short. Series fe23 tests both, in games of up to 50 minutes.

**Series fe23** (`races=exiles,seers=1`, which is e13; the same twelve Hybrid maps, up to 50 minutes): **41%** over 192 games, all counted.

| Change | Settings | Score, ±6% | Lead, ±0.13 |
|---|---|---|---|
| More power still | `pw_mex=0.85` | +6% | -0.03 |
| Early bombers, and pairs of bombers | `sting=4` | +4% | +0.04 |
| An advanced factory at 26 extractors | `adv_mex=26 adv_one=26` | +4% | -0.03 |
| Support units are at most 15% of the land army | `core=0.15` | +2% | -0.02 |
| Four fabbers at least on an advanced factory | `adv_lo=4` | 0% | +0.04 |
| The advanced factory above extractors and basic factories | `adv_up=65` | -8% | -0.11 |
| An advanced factory from 12 basic ones on | `adv_works=12` | -10% | -0.25 |
| Fewer basic factories | `fac_per_mex=0.25 fac_hot=0.5` | -10% | -0.17 |

**The earlier advanced factory costs points.** With neither of the two changes that bring it Harrow has 48%, with `adv_works` 42%, with `adv_up` 44%, and with both 29%. So the late factory goes together with the losses and isn't what causes them. The base keeps `adv_mex=34 adv_one=36`.
One case is untested: the first one stood at about 840 s at the earliest here, and Q-Uber's stands at 510. Six games with `adv_works=7 adv_hold=7 adv_up=65 adv_lo=4` had it at 420 to 600 s, and Harrow was far behind at 900 s in four of them. Series fe24 tests that too.
`sting=4` had +2%, +4%, and more wins in each of three series, about +4% ±4 together. It goes into the next base.

**The Exiles' Hybrid games are decided by minute ten.** Won and lost games of fe23 and of e13's milestone, by the two land armies and by the two incomes at 600 s:

| Harrow's against Q-Uber's at 600 s | less than two thirds | up to equal | up to 1.5 times | more |
|---|---|---|---|---|
| Land army | 0-22 | 0-48 | 30-44 | 68-23 |
| Income | 2-31 | 17-75 | 48-30 | 31-1 |

**The same strength is worth less to the Exiles.** A fit of the result on both ratios gives the chance to win with the same army and the same income:

| Harrow's | at 300 s | at 600 s |
|---|---|---|
| Bugs (b4's milestones and fb6, 270 games) | 73% | 56% |
| Legion (l5's milestones, 143 games) | 78% | 32% |
| Exiles (235 games) | 38% | 17% |

What differs between the Exiles' won and lost games, from the unit counts of fe18 to fe23:

- On the six worst maps (Amplus, Bayrange, Meso, Gargantuan, Skaro, Outreach) Harrow has lost 7 to 12 fabbers by 600 s, and Q-Uber 1 to 3.
- Harrow loses 10.0 extractors from 300 to 600 s, and Q-Uber 6.7. With the other factions both lose about the same.
- Of the metal spent up to 600 s, more in tanks and bots, in land factories, and in power goes with more points, and more in ships and in naval factories with fewer. Harrow makes 3.5 naval factories by then and Q-Uber 2.4, although `sea_max` is 2: "Sea Answer" starts two at once, and "Swim Works" adds more.

**The Commander builds half of the time.** In 19 recorded games of the Exiles (e9 to e11), Harrow's Commander builds in 60%, 45%, and 46% of the time from 0 to 180, 180 to 360, and 360 to 600 s, and Q-Uber's in 78%, 72%, and 68%. The
rest it walks (up to 36%) and stands. It's the same with the Bugs (12 games: 71%, 64%, and 39% against 82%, 74%, and 69%), and it was so with the base game in m2b. What it isn't: the engine's check that makes a Commander drop its build when a known enemy is near the base
([Queller-AI #466](https://github.com/Quitch/Queller-AI/pull/466)). That cost Harrow's Commander 3 to 5% of the metal it built with, and as much of Q-Uber's, and the Commander builds as little when no enemy has been near for five minutes.
At the same time Harrow owns more builders: 127 metal a second of build power against 84 from 180 to 360 s. At work are 51 and 42. So the Exiles pay for fabbers that stand around or die.
`com_fac` and `com_pw` give the Commander land factories and power plants of its own to build where it stands. Five recorded games of each version to 600 s, on Meso, Outreach, Skaro, Amplus, and Bayrange:

| Harrow's Commander builds, share of the time | 0 to 60 s | 60 to 180 s | 180 to 360 s | 360 to 600 s |
|---|---|---|---|---|
| e13 | 51% | 67% | 44% | 63% |
| `sting=4 com_fac=1 com_pw=1` | 56% | 69% | 56% | 39% |
| the same, and it doesn't help fabbers (`lend_com=0`) | 64% | 70% | 72% | 59% |

So it's busier from 180 to 360 s without the helping, and not later. Five games are few, so the series decides. Series fe24 tests the third line together with fewer fabbers.

**Series fe24** (`races=exiles,seers=1,sting=4`; the same twelve Hybrid maps, up to 40 minutes): **44%** over 166 counted games. The other 26 were stopped for memory, 13 with the early advanced factory and 13 without. 12 of the 26 missing games are on Outreach, one of the Exiles' worst maps, so the sums are a little too good.

| Change | Settings | Score, ±7% | Score in the 83 games without the early advanced factory, ±11% |
|---|---|---|---|
| Power again | `pw_mex=0.9` | +5% | -1% |
| Bombers after half as many fighters | `duel=0.5 duel_n=4` | +5% | +6% |
| More basic factories | `fac_per_mex=0.4 fac_hot=0.8` | +1% | +7% |
| The Commander's own factories and power plants, and no helping | `com_fac=1 com_pw=1 lend_com=0` | 0% | -11% |
| Fewer fabbers | `fab_early=4 fab_free=4 fab_max=8` | -4% | -4% |
| Fewer ships and naval factories | `sea_max=1 sea_n=1 swim=0` | -4% | -4% |
| Fewer bot factories | `heavy=0.2` | -7% | -8% |
| **An advanced factory at 420 to 600 s** | `adv_works=7 adv_hold=7 adv_up=65 adv_lo=4` | **-38%** | |

**The early advanced factory is settled: it costs the Exiles 38 points.** With it Harrow has 25%, without it 63%. Together with fe23, every earlier start than 34 extractors that was tested costs points or gains nothing that is clear of chance.
**The busier Commander doesn't win games.** It has more work, as the recordings show, and the score stays where it was. The same goes for fewer fabbers, so the fabbers that stand around aren't what the Exiles lack either. Both options stay off.

The next version, e14, has `sting=4` (+4% ±4 over three series), `duel=0.5 duel_n=4`, and `pw_mex=0.85`. More power was ahead in three series in a row: +11% ±5 from 0.55 to 0.7, +6% ±7 from 0.7 to 0.85, and +5% ±7 from 0.7 to 0.9. Only the first is clear of its margin.
The 63% is what e13's settings with `sting=4` and half of the other changes score. With every map counted the same it's about 60%, so e14 is close to the milestone's bar and not clearly above it.

**e14's Hybrid milestone** against Q-Uber (the same twelve maps, 48 games up to 60 minutes, none void): **reached, 30 of 48, 62%**. e13 had 51%. Harrow won all four games on Fractured Islands, Bayrange, and Kelvin, three of four on Riptide, Pacific, and Clutch II, two of four on Skaro, Outreach, Meso, and Amplus, one on Gargantuan, and none on Shard.
Over 48 games the standard error is 7 points, so e14 may really score a little under the 60% as well.

**e14's Land milestone** (24 maps, both seats): **reached, 29-18-1, 61%**. Harrow lost both games on Haze, Fluviaat, Moment, and Blitz. The Orbital games were stopped after six (3-3), because e14 has none of the settings that helped Legion and the Bugs there. They come with the next version.

**A lead is worth more than its size shows.** Over the 96 games of both milestones, Harrow won 36 of the 39 games in which its land army was twice the enemy's at 900 s. The Exiles have such a lead at 600 s in 33 of 96 games, the Bugs in 52, and Legion in 54. So the Exiles' trouble is in the first ten minutes, and in the leads they don't use.

**Who holds the sea decides the leads that aren't used.** A recorded loss on Moment (Exiles, 2026-12-28) has Harrow's 9.8 thousand metal of land army at home against 1.6 thousand at 505 s, and it stays there until the game is lost.
Harrow has one naval factory and no ships, and Q-Uber five naval factories and 77 Crocs, which are within reach of Harrow's bases in 90% of the readings. A debug game on the same map shows why: the attack entries fail because hardly any unit is in the pool. The base threat response has them all, and by the documentation it lets go only when no enemy threat on land or water reaches the base.
A base that the ships reach isn't active either, so its fabbers get no build.

The balance at sea at 600 s, in the 863 Exiles games of series fe21 to fe24 and the milestones of e13 and e14:

| Enemy ships against Harrow's | Score with 1.25 times the land army or more | Score in all games |
|---|---|---|
| Hardly any | 78% | 63% |
| Fewer | 74% | 56% |
| Up to twice as many | 39% | 27% |
| More than twice as many | 16% | 11% |

What goes before it is the number of naval factories: with one more than Q-Uber at 480 s Harrow is ahead at sea at 600 s in 75% of the games, with one fewer in 21%, and with three fewer in 5%.
This is a link and not yet a cause, because a side that loses at sea may be losing elsewhere too. `surge` tests it: far behind at sea (`surge=1.5`: the strongest enemy fleet has more than 1.5 times Harrow's threat), up to five naval factories go before the land factories.

**The Exiles' air factory never gets to its fabbers.** On the Land maps of the milestones the Bugs and Legion lead Q-Uber by more than five extractors at 600 s (22.4 to 16.5 and 22.1 to 16.7), and the Exiles don't (19.6 to 20.2). They have one air fabber where the other two have four or five:

| Land milestones, 48 games each | Exiles (e14) | Bugs (b6) | Legion (l5) |
|---|---|---|---|
| Second air fabber made, median | 451 s | 183 s | 271 s |
| Air fabbers made by 360 s | 1.3 | 6.9 | 4.9 |
| Scouts made by 600 s | 12.2 | none | 6.1 |
| Bombers made by 600 s | 10.5 | 5.4 | 0.2 |

Scouts rank first in the air factory, and with two of them (`eyes=2`) one is nearly always missing, because Q-Uber shoots them down. Then come the early bombers (`sting=4`, priority 501), and only then the fabbers (500).
So the earlier tests of `air_fab=5` (-1.3% and -3%) and of an earlier air factory (+3% and -12%) say little: the fabbers that they allowed were never made. The new option `eyes_late` ranks every scout after the first lower.
In six games of ten minutes each, with scouts and bombers behind the fabbers (`eyes_late=497 sting_pri=498`), the third air fabber came at 242 s, and with `air_fab=5` the fifth at 288 s. Before, only the first came by then.
Harrow's lead in extractors at 360 s was 4.2 and 3.2, against 0.8 before, and at 600 s 2.3 and 5.7, against 2.5. That's too few games for more than this: the option does what it should. Series fe27 tests whether it wins games.

**Series fe26** (Exiles, e14 with one half of the changes each; eight Land and eight Hybrid maps, up to 45 minutes): **58%** over 235 counted games, Land 63% and Hybrid 53%. The other 21 were stopped for memory in their first minute and a half.

| Change | Settings | Score, ±6% | Land, ±9% | Hybrid, ±8% |
|---|---|---|---|---|
| More bot factories | `heavy=0.55` | +4% | +8% | +1% |
| Fewer Cubs | `spark=0.15` | +4% | -1% | +9% |
| The Bugs' settings for orbit and long games | `cross_in=1 quiet=0 umb=0 umb_max=0 umb_mex=30 sky=6 army_top=700 ferry_won=3 silo=8 silo_mex=40 guard_all=45` | +3% | +2% | +4% |
| More naval factories when far behind at sea | `surge=1.5` | +1% | +2% | -1% |
| Fabbers help from 30% of energy stored on, not 50% | `lend=0.3` | -2% | -12% | +7% |
| Attacks with fewer units | `att_mid=18 att_big=36` | -7% | -12% | -2% |
| **More basic factories** | `fac_per_mex=0.4 fac_hot=0.8` | **-11%** | -14% | -7% |
| **A bot factory first** | `first=bot` | **-23%** | -23% | -23% |

- **A tank factory first is settled**, with both kinds of map saying the same. More basic factories don't pay either: this series and fe24 together have them at -6% ±5.
- **`surge` doesn't do its job.** In the 123 games in which Q-Uber had a naval factory by 480 s, Harrow had 3.9 of them at 900 s with it and 3.7 without, and it was behind at sea as often (13 of 63 games, and 13 of 60). It stays off. Those games stay the ones that are lost: 15% and 23%.
- `heavy=0.55` and `spark=0.15` go into the next series' base. Neither is clear by itself. But fe24 had fewer bot factories at -7%, and fe22 fewer Cubs at +9%, so both point the same way twice.
- The settings for orbit do no harm on maps with one planet, so they go into the base too. The Orbital milestone needs them.

**Series fe27** starts from there, with the new order in the air factory (`eyes_late=497 sting_pri=498 air_fab=5`), and tests the old order against it, an earlier air factory (`air_pri=872`), seven air fabbers, fewer land fabbers, no early bombers, more fighters, still more bot factories (`heavy=0.75`), and no Cubs.

**fe27** (eight Land and eight Hybrid maps, up to 45 minutes): **64%** over 246 counted games, Land 76% and Hybrid 53%. The other ten were stopped for memory, or by mistake while they were replayed.

| Change | Settings | Score, ±5% | Land, ±7% | Hybrid, ±9% |
|---|---|---|---|---|
| **No early bombers** | `sting=0` | +6% | +10% | +1% |
| Seven air fabbers | `air_fab=7 dive=8` | +3% | +9% | -4% |
| An earlier air factory | `air_pri=872` | +2% | -1% | +6% |
| No Cubs | `spark=0` | +2% | +4% | +1% |
| The old order in the air factory | `sting_pri=501 eyes_late=0 air_fab=3` | -1% | -11% | +9% |
| More fighters | `duel=1 duel_n=8` | -1% | +4% | -6% |
| Fewer land fabbers | `fab_early=4 fab_free=4 fab_max=8` | -2% | -1% | -4% |
| Still more bot factories | `heavy=0.75` | -3% | -9% | +4% |

- **On Land maps the new order in the air factory pays**, and so does leaving the early bombers out. Both also show in the lead (0.24 and 0.27, ±0.10), and both free the air factory for fabbers.
- **On Hybrid maps nothing helps.** The old order is even ahead there, within its margin.
- In the lost Hybrid games Harrow leads on land at 600 s (7.3 thousand metal against 5.7) and stops growing: 19 extractors at 600 s and 21 at 960 s, where the won games go from 22 to 32. Q-Uber's fleet grows from 7 to 14 thousand meanwhile, and Harrow's stays at 6. Both sides lose about as many ships, but Q-Uber builds 21 thousand from 600 to 1,000 s and Harrow 15.

**Version e15** is e14 with fe27's base, without the early bombers, and with seven air fabbers: `eyes_late=497 sting=0 air_fab=7 dive=8 spark=0.15 heavy=0.55` and the Bugs' settings for orbit. The Exiles use the base game's orbital fabber, so three of its entries (`Orbit Trip`, `Vanguard Trip`, and `Orbit Assist`) stayed as the base game has them.

**Version e16** is e15 with its own trip for the orbital fabber. The review of [#28](https://github.com/Quitch/Harrow-AI/pull/28) found that the base game's trip waits for a second orbital fabber or an enemy army, and that the Exiles without a quiet home never build a second one. So their only orbital fabber would never have left a calm home.
Since then a faction that borrows a builder gets its own entry wherever its settings differ, and the Commander's type marker tells which of the two applies (`part()` in `tools/races.py`). The tree with e16 is `a6`. Its only difference from `a5`, the tree with e15, is that trip and the test for the Commander in the base game's three entries, so on maps with one planet the two play alike, and `a5`'s Land and Hybrid games count for `a6`.

**The Exiles on Hybrid maps, three milestones together** (e14, e15, and a5, 144 games against Q-Uber: 60%). The maps differ far more than the versions. What each side had built by 540 s, in thousands of metal (standing and lost):

| Map, 12 games each | Score | Land army | Ships | Fabbers lost |
|---|---|---|---|---|
| Gargantuan | 33% | 12 against 11 | 7 against 7 | 8 against 1 |
| Riptide | 33% | 1 against 1 | 17 against 14 | 5 against 3 |
| Shard | 33% | 13 against 12 | 6 against 8 | 10 against 2 |
| Meso | 58% | 11 against 11 | 7 against 8 | 8 against 1 |
| Outreach | 58% | 13 against 11 | 7 against 8 | 7 against 2 |
| Skaro | 58% | 13 against 13 | 8 against 8 | 5 against 2 |
| Amplus | 62% | 15 against 14 | 6 against 6 | 6 against 0 |
| Bayrange | 67% | 13 against 14 | 8 against 7 | 7 against 1 |
| Pacific | 67% | 1 against 1 | 17 against 15 | 4 against 3 |
| Kelvin | 75% | 19 against 16 | 1 against 0 | 8 against 3 |
| Clutch II | 83% | 18 against 17 | 1 against 0 | 10 against 2 |
| Fractured Islands | 92% | 0 against 0 | 21 against 15 | 2 against 2 |

- **The lost games are lost at sea.** In a5's 23 games without a win, Q-Uber's fleet grows from 5.8 to 12.4 thousand between 540 and 900 s, and Harrow's stays at 5. Harrow loses 19 thousand of ships by then, and Q-Uber 15. On land Harrow is ahead until 660 s.
- **Q-Uber builds a larger navy with the Exiles than with the Bugs:** 6 to 8 thousand by 540 s on the maps with land and sea, where its Bugs have 1 to 4. The Bugs hold those maps with fewer ships than the Exiles have.
- **Meerkats take a fifth of Harrow's power again.** At 900 s there are 21 of them, at 150 energy a second each, 3,100 of 16,600. Q-Uber has two. From 750 s on Harrow turns 95 to 98% of what its extractors bring into units and buildings, and Q-Uber 105 to 109%.

**Series fe28** (Exiles as in `a7`, against Q-Uber on 124761; the eight Hybrid maps with land and sea where they score least, up to 1,500 s, 256 games, an undecided game as half a point) goes for these points. Its 16 changes: `more=Meerkat:0.06`, `pw_mex=1.0`, `sea_r=0.6`, `sea_max=4 sea_share=0.4`, `subs=0.1`, `lake=0.3`, `shore=3 shore_fac=1`, `adv_lo=5`,
`fab_free=9 fab_max=14`, the old order in the air factory (`eyes_late=0 sting=4 sting_pri=501 air_fab=3 dive=5`), `lend=0.3`, `air_pri=872`, `heavy=0.75`, `spark=0`, `tower=0.1`, and `core=0.15`. It's read by the rule of fl10: score and lead above zero, one of them by one and a half standard errors.

It gave **55%** (Shard 81%, Gargantuan 64%, Bayrange 42%, and Meso 39%, with 19% from Meso's second start). Two changes pass, both at sea. The other fourteen lie between -7% and +7%:

| Change | Settings | Score, ±5% | Lead, ±0.07 | Chance at ten minutes, ±3.6% |
|---|---|---|---|---|
| **Ships up to three for ten land fighters**, not one | `lake=0.3` | +12% | +0.14 | +7.9% |
| **More naval factories and ships from an enemy fleet of 0.6 of its own**, not of the same size | `sea_r=0.6` | +7% | +0.15 | +8.0% |
| A tenth of submarines, not none | `subs=0.1` | +7% | +0.08 | +4.4% |
| Fabbers help from 30% of energy stored on, not 50% | `lend=0.3` | +4% | +0.06 | +4.9% |
| More power plants for each extractor | `pw_mex=1.0` | -5% | -0.10 | -5.6% |

Both do what they were made for, and the land army doesn't pay for it. With `lake=0.3` Harrow has 7.6 thousand metal of ships at 600 s (6.0 without) and 10.5 at 900 s (8.2 without), and 16.7 of land army with and 16.6 without.

**Version a8** has both, and Legion's two changes of `lb9`: `build.py races=legion+bugs+exiles seers=1 legion.sting=4 legion.adv_lo=5 exiles.sea_r=0.6 exiles.lake=0.3`. Its Hybrid milestone against Q-Uber (build 124761, 2026-12-29) ended at 28 of 48, **58%**, one point short of the 29 it needs: not held. `a5` had 53%. Shard, Kelvin, and Fractured Islands gave 12 of 12, and Skaro 0 of 4.

The 27 games won and the 21 lost or drawn, Harrow against Q-Uber:

| Seconds | Won: extractors | Won: land army, thousands of metal | Lost: extractors | Lost: land army, thousands of metal | Lost: advanced extractors |
|---|---|---|---|---|---|
| 300 | 13.4 against 13.3 | 2.3 against 2.2 | 13.9 against 14.1 | 2.9 against 2.5 | 0 against 0 |
| 600 | 23 against 17 | 8.5 against 4.4 | 22 against 23 | 8.0 against 7.4 | 0 against 1.2 |
| 900 | 31 against 14 | 16 against 6.1 | 28 against 27 | 16 against 18 | 0.1 against 6.6 |
| 1,200 | 34 against 15 | 22 against 8.6 | 26 against 31 | 22 against 37 | 1.6 against 13 |

So the minutes from five to ten decide again, as in fe23: an even game at 600 s is lost later. fe23 has shown that an earlier advanced factory doesn't answer that, so the search stays with the first ten minutes.

**Where the Exiles still fall behind** (unit counts of fe28's 32 games on Meso and 32 on Bayrange, Harrow against Q-Uber). From Meso's second start, where Harrow wins 2 of 16:

| Seconds | Extractors | Fabbers lost | Ships, thousands of metal | Land army, thousands of metal |
|---|---|---|---|---|
| 240 | 8.7 against 11.8 | 1.1 against 0 | 0.3 against 0.7 | 1.2 against 2.0 |
| 420 | 16 against 20 | 7.2 against 0 | 3.8 against 4.6 | 3.2 against 3.9 |
| 600 | 20 against 24 | 16 against 1.6 | 5.2 against 9.3 | 5.5 against 6.6 |
| 900 | 20 against 34 | 30 against 4.6 | 6.5 against 15 | 10 against 15 |

At 180 s Harrow has 8 to 9 fabbers against 4 from each of the four starts, and a quarter to a half of Q-Uber's land army. The fabbers go out first and alone, and by 600 s it has lost 8 to 16 of them against 2 to 3.

**Series fe29** (the Exiles as in `a8`; the same maps, limits, and number of games) looks again at four changes of fe28 that were above zero: `subs=0.1`, `lend=0.3`, `shore=3 shore_fac=1`, and `fab_free=9 fab_max=14`. The other twelve are new for the Exiles or go further: `lake=0.5`, `sea_r=0.4`, `lake_r=0.15`, `fleet_min=4 fleet_pool=6`, `pw_mex=0.7`, `core=0.4`,
`keep=4 att_min=4 band_max=6`, `sea_fab=2`, `beh_band=1.5`, `fac_per_mex=0.25`, `lend_com=0.3`, and `fab_early=3` (fighters after three fabbers, not six). It's read as fl10, and for the four from fe28 both series count together (written before its first game).

It gave **55%** over 256 games (none void), with Shard at 73%, Gargantuan 64%, Meso 42%, and Bayrange 41%. Meso's second start has 3 of 16 again. One change passes:

| Change | Settings | Score, ±5% | Lead, ±0.07 | Chance at ten minutes, ±3.8% |
|---|---|---|---|---|
| **A tenth of submarines, not none** | `subs=0.1` | +6% | +0.12 | +11.7% |
| Fewer power plants for each extractor | `pw_mex=0.7`, not 0.85 | +7% | +0.11 | +6.8% |
| Fewer factories for each extractor | `fac_per_mex=0.25` | +5% | +0.03 | +5.1% |
| Small groups of at most six, from eight units in the pool on, so that two or more stay | `keep=4 att_min=4 band_max=6` | +3% | +0.08 | +6.4% |
| More naval factories from an enemy fleet of 0.4 of its own on, not 0.6 | `sea_r=0.4` | +2% | -0.03 | -0.7% |
| More ships from an enemy fleet of 0.15 of its own on, not 0.3 | `lake_r=0.15` | +2% | +0.01 | -0.1% |
| Fewer naval fabbers | `sea_fab=2` | +1% | +0.01 | -1.7% |
| An earlier first naval factory | `shore=3 shore_fac=1` | +1% | -0.02 | -2.8% |
| Small groups attack an enemy up to 1.5 times as strong, not 1.2 | `beh_band=1.5` | +1% | -0.03 | -5.0% |
| Up to five ships for ten land fighters | `lake=0.5` | 0% | -0.01 | +2.7% |
| Fabbers help from 30% of energy stored on, not 50% | `lend=0.3` | 0% | -0.11 | -6.2% |
| The Commander helps from 30% of energy stored on, not 10% | `lend_com=0.3` | -1% | +0.01 | -1.4% |
| More fabbers | `fab_free=9 fab_max=14` | -3% | -0.02 | -1.3% |
| Ships wait for a larger fleet | `fleet_min=4 fleet_pool=6` | -6% | -0.20 | -10.2% |
| More support units | `core=0.4` | -7% | -0.12 | -9.2% |
| Fighters after three fabbers, not six | `fab_early=3` | -10% | -0.12 | -2.8% |

- **With fe28,** `subs=0.1` has +6.5% ±3.6 and +0.10 ±0.05, and more power (`pw_mex=1.0`) had -5% there. The other three from fe28 fall back to about nothing: `lend=0.3` +2%, `shore=3 shore_fac=1` +3%, and `fab_free=9 fab_max=14` 0%.
- **Power doesn't pass, because two earlier series said the opposite:** calculated the same way, 0.7 has +7% ±6 here, -6% ±7 against 0.85 in fe23, and -6% ±8 against 0.9 in fe24. Together that's -1% ±4. Those two series played for 50 and 40 minutes and this one for 25, so more power may pay only later. The Exiles keep `pw_mex=0.85`.
- **More at sea than `a8` has brings nothing** (`lake=0.5`, `sea_r=0.4`, `lake_r=0.15`). By 600 s Harrow now makes 13.4 thousand metal of ships against Q-Uber's 10.8, and loses 5.7 against 5.3.

**Version a9** was `a8` with both. Its Hybrid milestone was stopped after three games, when the two earlier series on power had been found, and doesn't count. The next series starts from `a8` with `subs=0.1` alone.

**Series fe30** (the Exiles as in `a8` with `subs=0.1`; the same maps, limits, and number of games) looks a second time at three changes that were above zero: `keep=4 att_min=4 band_max=6` (fe29), `rover_n=3` (fe22), and `com_mine=8` (fe19). `subs=0.2` and `fab_early=8` go further in the direction that fe29 showed.
The other eleven are new for the Exiles: `calm=400` (extractor crews stay away from raiders within 400, not 250), `mine_n=6` (six fabbers on new extractors at a time, not ten), `open_pw=2`, `late_m=0.2` (more factories from 20% of the metal store on, not 40%), `pw_em_st=0.5` (emergency power below 50% of energy stored, not 35%),
`swim=4 swim_army=15`, `aa_ratio=2.5`, `neural=0.7`, `att_mid=40 att_big=80`, `frig=0.15`, and `more=MortarBoat:0.2`. It's read as fl10 (written before its first game).

It gave **45%** over 256 games (none void), with Shard at 66%, Gargantuan 58%, Skaro 41%, and Meso 31%. Meso's second start has no win in 16 games.

| Change | Settings | Score, ±4.9% | Lead, ±0.069 | Chance at ten minutes, ±4.0% |
|---|---|---|---|---|
| Harrow's units count for 0.7 of their strength in the game's networks | `neural=0.7` | +9% | +0.029 | +4.0% |
| **The middle and large attack groups wait for more units** | `att_mid=40 att_big=80`, not 28 and 55 | +9% | +0.107 | +8.7% |
| **Small groups of at most six** | `band_max=6`, not 30 | +7% | +0.076 | +4.6% |
| Two power plants in the opening, not three | `open_pw=2` | +5% | +0.080 | +2.7% |
| The Commander stops at eight extractors | `com_mine=8` | +5% | +0.099 | +7.1% |
| More mortar boats | `more=MortarBoat:0.2` | +5% | +0.068 | +2.9% |
| More fabbers before the first fighters | `fab_early=8` | +5% | +0.031 | +4.5% |
| **Roamers raid in threes** | `rover_n=3` | +4% | +0.084 | +5.0% |
| Six fabbers on new extractors at a time, not ten | `mine_n=6` | +4% | +0.101 | +1.5% |
| Emergency power below 50% of energy stored, not 35% | `pw_em_st=0.5` | +4% | +0.033 | +4.7% |
| Extractor crews stay away from raiders within 400, not 250 | `calm=400` | +3% | +0.037 | +3.7% |
| More factories from 20% of the metal store on, not 40% | `late_m=0.2` | 0% | +0.048 | +0.6% |
| An answer to aircraft worth 2.5 times the anti-air, not 4 | `aa_ratio=2.5` | -1% | -0.044 | -1.0% |
| A fifth of submarines | `subs=0.2` | -6% | -0.029 | -3.5% |
| Frigates | `frig=0.15` | -14% | -0.140 | -10.1% |
| More naval and air factories on maps with water, from an army of 15 on, not 30 | `swim=4 swim_army=15` | -20% | -0.118 | -7.0% |

- **Larger groups pass by themselves:** the score is 1.7 standard errors above zero and the lead 1.6. Groups that attack with fewer units (`att_mid=18 att_big=36`) had -7% in fe26.
- **Small groups of six pass with four earlier series** (fe8, fe9, fe10, and fe29): together +3.4% ±3.0 and +0.035 ±0.021. The other half of that change, `keep=4 att_min=4`, did nothing in fe29 and fe30, because the Exiles' units may attack one by one (`lone=1`). So it stays out.
- **Raids in threes pass with fe22:** together +2.8% ±3.6 and +0.095 ±0.061. Only the Exiles have such raiders.
- **The Commander's limit doesn't pass with fe19:** +3.4% ±3.5 and +0.080 ±0.060. Neither does `mine_n=6`, by itself at 1.45 standard errors.
- **`neural=0.7` passes, but it's a setting for the whole tree,** and it cost the base game 5% in series s3. Harrow's own networks would replace it anyway (see "Networks of Harrow's own"). So it stays out too.

The platoons are shared by all factions, so a faction couldn't have group sizes of its own until now. The generator now gives such a faction its own attack entries, and the Commander's mark tells them apart.

**Version a11** is `a8` with `subs=0.1`, `band_max=6`, `att_mid=40`, `att_big=80`, and `rover_n=3`.

**a11's milestones against Q-Uber** (48 whole games each, none void, 2026-12-29):

- **Hybrid: reached, 32 of 48, 67%.** `a8` had 58%. No map is below half: Kelvin has 4 of 4, and Riptide, Skaro, Meso, Amplus, and Gargantuan have 2 of 4.
- **Land: reached, 42 of 48, 88%.** `a5` had 79%. Harrow lost both games only on Devil's Causeway.

**Version a12** is `a11` with `cross_rest=12` ("Attack first, then help", below). Only its platoon entries differ, and only in what they do where there is another planet, so `a11`'s two milestones hold for it. The Exiles' settings are in `races.json`, and the rest is on the command line: `build.py races=legion+bugs+exiles seers=1 rover_n=3 cross_rest=12 legion.sting=4 legion.adv_lo=5`. SHA-256 `5b73d74739e8955e5aba9a439f637fff139a70c3fe2ddd71df8c8abb3734902c`.

**a12's Orbital milestone against Q-Uber: reached, 29 of 48, 60%** (2026-12-29). That's 28 won, 18 lost, and 2 drawn, one point more than a miss. Two games were stopped for memory after about a minute and were played again. By map: EVAK-TWO 5 of 6; Basilica, Hemlock, Roc, and Scarred Sands 4; EVAK and Duelist System 3; Experiencia 2.
So the Exiles have all three milestones, with 72% over the 144 games. But a score of 60% has a standard error of 7 points, and the counted series asks for 70% overall and 60% on Orbital maps, so Orbital needs more first.

| Ended at | Won | Drawn | Lost |
|---|---|---|---|
| up to 1,300 s | 9 | 0 | 4 |
| later | 19 | 2 | 14 |

Fourteen of the 18 losses are in long games, where Legion and the Bugs lost theirs too.

**What holds the Exiles back in long Orbital games** (a12's 48 milestone games). In the 15 lost and drawn games that went past 1,500 s, Harrow has 0 or 1 advanced extractor at 1,500 s, but for one game with 3, and Q-Uber has 5 to 40. Harrow's first advanced factory stands at 1,500 s in the long games it won (median), and in the lost ones about half the time never, although it has 28 extractors by 540 to 630 s.
The cause is a rule of Harrow's own: on a system of several planets the first one waits for 34 extractors on a *single* planet. Legion had the same (`adv_all`, series fl2). Three check games each to 1,500 s, on Basilica, Hemlock, and Roc from the first seat:

| Version | Basilica: first advanced factory at | Hemlock | Roc |
|---|---|---|---|
| `a12` (three games each) | 1,290, 1,380, and 1,531 s | 1,260 and 1,471 s, and one won without | all won without |
| with `adv_all=34` | 811 s | 1,142 s | won at 902 s |
| with `adv_all=34 adv_up=65 adv_lo=5` | 780 s | 1,232 s | none, losing |

So `adv_all` brings it 480 s or more sooner on Basilica, and does little on Hemlock, where the 34th extractor itself comes late.

**Series fe31** (the Exiles as in `a12`; whole games on the eight Orbital maps, both seats, 128 games) has eight changes:

- `adv_all=34`: the first advanced factory counts the extractors of all planets, and needs 17 on its own.
- `adv_lo=5`: at least five fabbers on an advanced factory.
- `deep_first=5`: the first five advanced extractors go before advanced power and anti-nukes.
- `won_top=300`: no more land fighters from 300 on where the land is won. `army_top=700` stays the limit elsewhere.
- `beach=3`: the landing party of advanced air fabbers, as in Legion's series fl12 and fl13.
- `umb_com=2 umb=0.1 umb_max=4 umb_mex=0 sky=24`: Umbrellas and Avengers as Legion has them. The Exiles got the Bugs' smaller numbers with six other settings in one step, and Q-Uber has 1 to 98 orbital lasers at the end of most of the lost games.
- `pw_mex=0.7`: fewer power plants. Series to 1,500 s and to 2,400 s said opposite things about it, so whole games decide.
- `flak_com=4`: anti-air towers round the Commander. Harrow lost five games with the larger land army, and in four of them Q-Uber had 24 to 65 bombers.

How it is read (written before its first game): a change goes in if score and lead (extractors and armies at 900 and 1,200 s) are both above zero, one of them by at least one and a half standard errors. For `beach`, `won_top`, and `flak_com`, which act later than that, the score alone counts, by the same margin. The version that comes out plays the Orbital milestone again, and then the counted series if it has 70% or more.

**Result of fe31** (266 games, about twice the 128 planned, because the list of maps was given twice): **53%**. By its rule only `deep_first=5` goes in.

| Change | Score | Lead, in standard errors |
|---|---|---|
| `adv_all=34` | +1% | 0.0 |
| `adv_lo=5` | -8% | -1.0 |
| **`deep_first=5`** | **+11%** | +0.7 |
| `won_top=300` | +4% | -1.6 |
| `beach=3` | 0% | -0.5 |
| Umbrellas and Avengers as Legion has them | **-19%** | **-4.2** |
| `pw_mex=0.7` | +5% | +1.0 |
| `flak_com=4` | -1% | -0.4 |

The standard error of a score is 6%. More Umbrellas and Avengers cost the Exiles more than any other setting tried on them.

### Legion on Orbital maps

l3's Orbital milestone against Q-Uber was stopped after 21 games, because 60% was out of reach: 7 wins and 2 draws, **38%**. At 900 s Harrow has 40 extractors against 32 and the larger land army. But it has 0.1 advanced extractors against 3.0, and 2.3
against 9.7 at 1,200 s. Its losses come at 1,250 to 3,200 s.

| Median time of | Harrow's Legion | Q-Uber's Legion |
|---|---|---|
| 28 extractors on all planets | 630 | 676 |
| the first advanced factory | 1,050, in 61% of the games | 721, in 85% |
| the first advanced extractor | 991, in 71% | 631, in 95% |

Three debug games (EVAK, Hemlock, and Experiencia) show why. No fabber looks at the advanced factory before 660, 720, and 840 s, because where there are other planets, a free metal spot comes first (`mine_up` puts it at 920, and the factory is at 865). And the
28 extractors have to stand on one planet. Two options deal with that: `adv_up` raises the factory above the mines, and `adv_all` counts the extractors of all planets. Series fl2 tests them.

**Series fl2** (`races=legion`; Basilica, Duelist System, EVAK, EVAK-TWO, Experiencia, Hemlock, Roc, and Scarred Sands; 64 games up to 2,100 s, an undecided game as half a point): **68%**, with 34 wins, 11 losses, and 19 undecided. It can't be
compared with l3's 38%, because l3's games ran for 3,600 s and most of its undecided games at 2,100 s were lost later.

| Change | Settings | Score |
|---|---|---|
| **The first advanced factory at 28 extractors on all planets** | `adv_all=28` | +14% ±8 |
| That factory above the mines | `adv_up=65` | -8% ±8 |
| At least five helpers on it | `adv_lo=5` | -8% ±8 |
| The Commander helps it | `com_adv=905` | -5% ±8 |

With `adv_all=28`, 84% of the games get an advanced factory instead of 56%, and 75% get five advanced extractors instead of 34%. The median time of the first one stays at about 950 s. Legion has `adv_all=28` now.

In about 11 of the 19 undecided games, Harrow is far ahead and doesn't finish: on Basilica, for example, its army is worth 779,000 metal against 105,000, with 184 extractors against 23. On Scarred Sands it won none of eight games (three losses, five undecided).

**Series fl3** (`races=legion` with `adv_all=28`, called l4a; the same eight maps up to 2,700 s, an undecided game as half a point): **52%** over 56 counted games. Another eight were stopped because the computer ran out of memory, and weren't played again.

| Change | Settings | Score |
|---|---|---|
| **Fewer Umbrellas and Avengers** | `umb_com=2`, `umb=0.1`, `sky=24` | +17% ±12 |
| Raids | `raid=6` | -1% ±12 |
| Crossing to another planet earlier | `cross=5`, `cross_min=2`, `cross_go=10` | -6% ±12 |
| Finishing earlier | `won=0.6`, `won_army=25`, `quiet=0.3` | -4% ±12 |

At 1,200 s Harrow's Legion had 8.6 Umbrellas and 27 Avengers, 18 thousand metal, where its land army was worth 34, and Q-Uber's had 1.6 and 5. The first change halves that.

**Series fl4** (fl3's base and that change; the same maps and limits): **51%** over 56 counted games. Eight were stopped for memory.

| Change | Settings | Score |
|---|---|---|
| An orbital fabber settles other planets first | `orb_lead=1` | -18% ±9 |
| No Umbrella away from the Commander before 32 extractors | `umb_mex=32` | -15% ±9 |
| Ten Avengers at most | `sky=10` | +4% ±10 |
| More factories | `fac_per_mex=0.36`, `fac_alone=0.55` | -2% ±9 |

So some Umbrellas are worth their price, and the orbital fabber isn't. The two versions without the first two changes have 9.5 of 14.

| Map, fl3 and fl4 together | Harrow's points |
|---|---|
| Roc | 12.5 of 16 |
| EVAK, Duelist System, Hemlock | 9 of 15, 7 of 11, 9.5 of 16 |
| Basilica | 8.5 of 16: 2.5 of 8 from one start, and 6 of 8 from the other |
| Experiencia, Scarred Sands | 5 of 12, 3.5 of 10 |
| EVAK-TWO | 2.5 of 16 |

**How Legion loses there.** Every loss is a lost land war on the planet where Harrow started: in the last minutes the army is five to ten times smaller. Orbital lasers and nuclear missiles come after that. At 300 s both sides are equal. At 600 s, in the games that it loses, Harrow
has 18 or 19 extractors against 27 or 28, although it has more fabbers, and about 2,400 metal in Umbrellas, a third of what its army is worth.

On EVAK-TWO, Q-Uber settles the free third planet with an orbital fabber. Harrow founded a base there, but nothing was built: probably its transport stood still above water, a fault that the game's developers know. `orb_lead=1` sends an orbital
fabber first, and didn't help there either (no win in four games).

**Legion's opening is weaker than the base game's.** Harrow's lead over Q-Uber at 600 s on these eight maps, as means:

| | Extractors | Land army, thousands of metal | Fabbers |
|---|---|---|---|
| Base game (m2b, 48 games) | 28.8 against 23.6 | 11.8 against 7.1 | 16.7 against 11.4 |
| Legion (fl3 and fl4, 112 games) | 24.5 against 25.0 | 8.5 against 6.5 | 15.3 against 10.9 |

The base game's opening was tuned in many series, and Legion's never was. Series fl5 looks for something better.

**Series fl5** (Legion with fl4's base; the same eight maps, 256 games up to 640 s): the change in the chance to win that the state at ten minutes gives. One standard error is 3.3%.

| Change | Settings | Chance |
|---|---|---|
| Five air fabbers, not three | `air_fab=5` | +5.5% |
| More power | `pw_mex=0.7` | +3.7% |
| No early towers | `tower=0` | +3.3% |
| Attack groups of at most six | `band_max=6` | +1.5% |
| Four power plants in the opening | `open_pw=4` | +0.3% |
| A bot factory first | `first=bot` | +0.2% |
| The air factory at two extractors | `air_mex=2` | -0.4% |
| More land fabbers | `fab_early=6 fab_free=6 fab_max=10` | -1.4% |
| More tank factories | `heavy=0.35` | -3.4% |
| No tank fabbers from the first factory | `vfab=0` | -4.3% |
| **More factories** | `fac_per_mex=0.4` | **-7.2%** |
| **Two scouts in the air** | `eyes=2` | **-8.4%** |

No single change makes up the gap. Series fl6 plays whole games with the first two together, without towers, with fewer factories, and without the rules for a quiet home.

**Series fl6** (fl4's base; the same maps, whole games): **55%** over 61 counted games. Three were stopped for memory.

| Change | Settings | Score | Chance at ten minutes |
|---|---|---|---|
| Five air fabbers and more power | `air_fab=5`, `pw_mex=0.7` | +12% ±9 | +9.7% ±4.9 |
| No rules for a quiet home | `quiet=0` | +13% ±9 | -0.5% ±5.1 |
| No early towers | `tower=0` | -6% ±9 | -5.6% ±5.0 |
| Fewer factories | `fac_per_mex=0.24`, `fac_alone=0.36` | -7% ±9 | -3.1% ±5.1 |

The first change has two results behind it, fl5's and this one, and Legion takes it. `quiet=0` has only this one, a weak one, though fl3's change in the other direction (`quiet=0.3`, among others) gave -4%. Legion takes it for now. The two don't have to add up: the version with none of the four changes
has 4.5 of 7, and the one with just these two has 5.5 of 8.

**The other factions' ships on the bench**, on the same six places, 6,000 metal a side, against a fleet like Q-Uber's:

| Legion, against 50% destroyers, 35% submarines, and 15% frigates | Result |
|---|---|
| Destroyers | +0.37 |
| Submarines | +0.12 |
| A third of each: Harrow's | -0.15 |
| Frigates | -0.95 |

| Base game and Bugs, against 40% frigates, 35% submarines, and 25% destroyers | Result |
|---|---|
| Submarines | +0.45 |
| Frigates | +0.37 |
| Destroyers and submarines | +0.31 |
| Frigates and submarines | +0.25 |
| Destroyers | -0.33 |
| `sea_scout` | -0.58 |

So Legion gets fewer frigates (`frig=0.1`). The base game's shares stay as they are, because its version is the one that beat Q-Uber.

**Series fl7** (version l5 against Q-Uber; eight Orbital maps, up to 60 minutes) looks for what the Bugs' long games taught that also helps Legion, after Legion missed its check against Absurd: **60%** over 128 counted games.

| Change | Settings | Score, ±8% | Lead, ±0.14 |
|---|---|---|---|
| **Anti-nukes round the Commander** | `guard_all=45` | +12% | +0.13 |
| **Crossing only towards planets that matter more** | `cross_in=1` | +8% | +0.26 |
| No radar but the first | `radar_mex=99` | +6% | +0.13 |
| Few support units among basic land units | `core=0.25` | +5% | +0.01 |
| Fewer ships | `sea_max=2 sea_share=0.25` | -2% | -0.09 |
| A limit for the land army, and fabbers for the transports | `army_top=700 ferry_won=3` | -5% | -0.05 |
| Launchers where the land is won | `silo=8 silo_mex=40` | -6% | -0.09 |
| **Less in orbit** | `umb=0 umb_max=0 umb_mex=30 sky=6` | -12% | -0.32 |

- What the Bugs do in orbit is wrong for Legion: with less there, Legion gets fewer leads (24 against 35) and wins fewer of them.
- Of 59 leads of two to one in land army, 40 became wins, half of them within 195 s. Five stayed undecided. So against Q-Uber the leads aren't the trouble. The long games are: the 27 that went past 40 minutes brought 5 points.
- Once Q-Uber has a nuclear launcher the game is as good as lost: 1 point from 25 games, against 73% in the others. Long games have more launchers, so that says little about the cause.

**Against Absurd the trouble is another one.** Legion's counted series against it (`l5`) and its later check (`lb6`) left 11 Orbital games undecided, and all of them end alike. Absurd's base is on another planet, with 10 to 34 extractors and 7 to 20 factories. Harrow has 919 thousand to 1.3 million metal of land army, which stays where it is,
no orbital fabber, and no launcher. Three Hybrid games were undecided too, all on Disparity, which has one planet: Harrow had 2.3 to 11 times the enemy's land army there. Why those didn't end isn't known. Series fl8 plays the same maps against Absurd with AI Bugfixes, for the six changes that aren't settled by fl7.

**Series fl8** (version l5 against Absurd; the same maps, up to 60 minutes): **70%** over 72 of its 128 games. It was stopped there because build 124761 came out and the two largest effects were clear. Only five of the eight maps were played.

| Change | Settings | Score against Absurd, ±9% | Against Q-Uber (fl7), ±8% | Both, ±6% |
|---|---|---|---|---|
| **Anti-nukes round the Commander** | `guard_all=45` | +25% | +12% | +17% |
| No radar but the first | `radar_mex=99` | +6% | +6% | +6% |
| Crossing only towards planets that matter more | `cross_in=1` | -9% | +8% | +2% |
| A limit for the land army, and fabbers for the transports | `army_top=700 ferry_won=3` | +8% | -5% | 0% |
| Few support units among basic land units | `core=0.25` | -17% | +5% | -3% |
| **Launchers where the land is won** | `silo=8 silo_mex=40` | -22% | -6% | -12% |

Three games were undecided, all on EVAK-TWO. Legion gets the two changes that were above zero against both opponents in `lb7`: `guard_all=45`, and `radar_mex=99`, whose gain may still be chance. The launchers, which helped the Bugs, cost Legion points against both.

**Version lb7** is `build.py races=legion+bugs` with those two. Against `lb6` it has two entries more ("Lg Shield Quiet" and "Lg Shield Quiet Wide") and two that differ: Legion's later radars, and the Bugs' Belcher in place of an entry that no unit name matched ([#24](https://github.com/Quitch/Harrow-AI/issues/24)).

**Legion's long Orbital games** (224 games against Q-Uber: fl7, and the milestones of `l5` and `lb7`; unit counts, 2026-12-28). 113 of Harrow's 125 wins come before 1,900 s. The 79 games that last longer bring 12 wins, 12 draws, and 55 losses. Means of those 55, Harrow against Q-Uber:

| Seconds | Extractors | Advanced ones | Advanced factories | Land army, thousands of metal | Its advanced part | Metal lost since the row before, thousands |
|---|---|---|---|---|---|---|
| 900 | 39 against 40 | 0 against 2.4 | 0.2 against 1.1 | 32 against 19 | 0 against 4 | |
| 1,200 | 46 against 45 | 1.0 against 8.3 | 1.2 against 3.4 | 58 against 33 | 0 against 12 | 42 against 55 |
| 1,500 | 46 against 49 | 7 against 17 | 1.8 against 6.2 | 79 against 59 | 3 against 26 | 53 against 64 |
| 1,800 | 44 against 52 | 15 against 28 | 2.7 against 8.8 | 114 against 100 | 15 against 48 | 57 against 63 |
| 2,100 | 42 against 56 | 19 against 37 | 4.0 against 11 | 164 against 143 | 35 against 72 | 100 against 87 |

So Harrow has the larger army and the better exchange for half an hour, and doesn't end the game with it. Then the advanced army decides, and Harrow's comes late.

- **Legion's advanced fabbers don't start with extractors.** From the first one to the first advanced extractor it takes a median of 120 s, and 0.1 to 1.2 other buildings of 2,500 to 15,600 metal come before it. A base-game army of Harrow's needs 31 s, the Exiles 60 s, and the Bugs 570 s. The entries for advanced power (945) and for anti-nukes (904) stand above the one for advanced extractors (900).
- **The power isn't needed so badly then.** In three debug games the energy store is empty from about 300 to 500 s. From 960 s on, in two others, it is nearly always above 70%, which is where that entry stops.
- **More advanced factories wait for banked metal,** a quarter of the store, and there is never that much.
- Six of the 23 Orbital losses of `lb7` end with Harrow's land army still the larger one, up to 23 times. The enemy has one to five nuclear launchers in three of them, with up to five orbital lasers, and neither in the other three.

**Series fl9** (the released Legion, `races=legion`, against Q-Uber on 124761; the eight Orbital maps, up to 60 minutes, 2026-12-28): **71%** over 128 games. 57 games were stopped for memory at first and played again. Games of up to 1,900 s brought 75 points of 88, the longer ones 15.5 of 40. By map:
Roc 15 of 16, Hemlock 14.5, Scarred Sands 13.5, EVAK 12, Experiencia 10.5, Basilica and Duelist System 9.5 each, EVAK-TWO 6.

| Change | Settings | Score, ±7% | In the 40 long games, ±12% |
|---|---|---|---|
| **Anti-nukes round the Commander** | `guard_all=45` | +9% | +16% |
| More advanced fabbers from 5 extractors | `adv_lo=5` | +7% | +11% |
| Crossing only towards planets that matter more | `cross_in=1` | +4% | -19% |
| The first five advanced extractors before advanced power and anti-nukes | `deep_first=5` | +4% | +5% |
| Advanced factories by the number of advanced extractors | `adv_per=0.35` | +1% | 0% |
| Advanced tanks from two advanced extractors | `hold2=2` | +1% | +17% |
| No radar but the first | `radar_mex=99` | -2% | 0% |
| More fabbers for advanced extractors | `hands2=8` | -7% | -26% |

- **`guard_all=45` is the only change with support:** +12%, +25%, and +9% in three series, together +14% ±4.5. It does what it should: 0.9 more anti-nuke launchers at 1,800 s (±0.25).
- **`radar_mex=99` goes.** The three series together give +3% ±4.5, and it leaves Legion with 13 radars fewer at 1,800 s for nothing that can be shown.
- **The two new settings don't do what they were made for.** `deep_first` and `adv_per` change neither the number of advanced extractors nor that of advanced factories at 900, 1,200, or 1,800 s by more than its standard error. So the order of those entries isn't what holds Legion's advanced economy back. Both stay in the generator, turned off.
- Short and long games give 16 effects between them, so about one of two standard errors is expected by chance. Nothing is chosen by the last column.

**All of Legion's Orbital games together** (440 games against Q-Uber on these eight maps: `l5`, fl7, `lb7`, fl9, `lb8`, and `lb8l`, with four games of each half of the last pair still missing): **62%**. EVAK-TWO is far below the rest:

| Map | Score | Lost before 1,900 s | Lost later | Drawn |
|---|---|---|---|---|
| EVAK-TWO | 32% | 18 | 18 | 4 |
| Basilica | 53% | 5 | 18 | 5 |
| Experiencia | 60% | 2 | 15 | 10 |
| EVAK | 62% | 7 | 10 | 6 |
| Duelist System | 65% | 16 | 1 | 5 |
| Scarred Sands | 69% | 7 | 9 | 3 |
| Hemlock | 74% | 5 | 9 | 1 |
| Roc | 82% | 4 | 6 | 0 |

What each side buys in the 86 of them that Harrow loses after 1,900 s, in thousands of metal (what stands and what was lost, from the unit counts):

| Seconds | All | Advanced extractors | Advanced factories | Land army, basic and advanced | Orbital units |
|---|---|---|---|---|---|
| 600 to 900 | 69 against 72 | 0.2 against 3.4 | 0.8 against 4.6 | 31 against 28 | 6 against 5 |
| 900 to 1,200 | 94 against 112 | 2.1 against 9.8 | 4.3 against 11 | 48 against 46 | 6 against 8 |
| 1,200 to 1,500 | 109 against 148 | 11 against 17 | 3.5 against 14 | 52 against 60 | 4 against 17 |
| 1,500 to 1,800 | 138 against 192 | 18 against 20 | 6.5 against 14 | 69 against 77 | 4 against 32 |
| 1,800 to 2,100 | 167 against 231 | 15 against 19 | 9.0 against 12 | 97 against 94 | 4 against 49 |

- **Harrow wastes no metal.** Both sides spend 90 to 100% of what their extractors can bring, at any time, and Harrow has the higher income up to 1,800 s when all games are taken together. So it's about what is bought, not about power or idle builders.
- **The five minutes from 600 s on make the difference.** Both spend the same. Q-Uber puts a ninth of it into advanced factories and extractors, and has the higher income from then on. Harrow's first advanced factory comes about 200 s later.
- **In the 34 drawn games Harrow has the army and doesn't end the game:** from 1,500 to 2,400 s it buys land units for 126 to 220 thousand metal in every five minutes, and Q-Uber for 50 to 72. Q-Uber puts 20 to 32 thousand into orbital units instead, and Harrow 5.

**Version lb8** is `lb7` with Legion's radars as released: `build.py races=legion+bugs guard_all=45`. It differs from `lb7` in one entry, "Harrow Lg Radar Field". It holds all three of Legion's milestones against Q-Uber: Land 90%, Hybrid 75%, and Orbital 60%, the last by the exact minimum.

**Series fl10** (Legion as in `lb8`, against Q-Uber on 124761; the eight Orbital maps up to 1,500 s, 256 games, an undecided game as half a point) looks for a better first quarter of an hour, because Q-Uber's lead in advanced buildings starts at 600 s. Its 16 changes: `cross_in=1`, `adv_all=20`, `mine_pri=872`, `core=0.25`, `adv_lo=5`, `lone=1`,
`duel=0.5 duel_n=4`, `pad_mex=12`, `pw_mex=0.85`, `air_fab=7 dive=8`, `sting=4`, `gate_mex=5`, `mine_n=6`, `mine_safe=10`, `van=0.1`, and `fac_hot=0.9`. Most of them helped another faction, and none was tested for Legion before except the first, `core`, and `adv_lo`.

How it is read (written before its first game): a change goes into the candidate if score and lead are both above zero, one of them by at least one and a half standard errors. The candidate then plays whole games, at least 130 of them on these maps, and gets its counted series only at about 70%.

It gave **63%** over 256 games (up to 1,500 s, an undecided game as half a point). EVAK-TWO is the weakest map again, with 50%, and only 38% from its second start. The two best and the two worst changes; the other twelve lie between -4% and +5% in score:

| Change | Settings | Score, ±4.1% | Lead, ±0.11 | Chance at ten minutes, ±3.3% |
|---|---|---|---|---|
| **Four bombers early, which raid in pairs** | `sting=4` | +7.8% | +0.15 | +2.9% |
| Few support units among basic land units | `core=0.25` | +3.9% | +0.15 | +4.0% |
| Extractors only on spots without a threat of 10 or more | `mine_safe=10` | -6.3% | -0.16 | -4.6% |
| Fewer fighters | `duel=0.5 duel_n=4` | -7.0% | -0.18 | -4.7% |

By the rule only `sting=4` goes in. `cross_in=1` (+4.7%, +0.11), `core=0.25`, `gate_mex=5` (+3.9%, +0.09), and `adv_lo=5` (+0.8%, +0.10) are above zero twice, each by less than one and a half standard errors, and get a second look in the next series. A first advanced factory at 20 extractors in place of 28 changed nothing (-1.6%).

**Series fl11** (Legion as in `lb8` with `sting=4`; the same maps, limits, and number of games) has these four again and five new ones: `ferry_air=1` (air fabbers on the transports); `keep=4 att_min=4 band_max=6`; `adv_metal=0.1` (more advanced factories from a tenth of the store, not a quarter); `sky=12` (half the Avengers); and
`cross=5 cross_go=12 cross_keep=1.0` (help for other planets from a smaller army). `keep` is new: a small attack group leaves only while four more fighters are in the pool, because only the pool answers a threat at home. On EVAK-TWO, Harrow's whole first army is 600 to 900 from home at 250 to 380 s, and one to three enemy bots at a time kill seven
fabbers and four extractors there.

How it is read (written before its first result): as fl10. For the four changes that fl10 had too, both series count together.

It gave **62%**. EVAK-TWO has 41% (31% from its second start), Hemlock 48%, and Roc 84%.

| Change | Score, ±4.1% | Lead, ±0.11 | With fl10: score, ±2.9% | Lead, ±0.08 |
|---|---|---|---|---|
| **More advanced fabbers from 5 extractors** (`adv_lo=5`) | +6% | +0.26 | +3.5% | +0.18 |
| `core=0.25` | 0% | -0.04 | +2.0% | +0.05 |
| `cross_in=1` | 0% | -0.06 | +2.2% | +0.02 |
| `gate_mex=5` | -7% | -0.14 | -1.4% | -0.03 |
| `ferry_air=1` | -4% | -0.08 | | |
| `keep=4 att_min=4 band_max=6` | -3% | +0.05 | | |
| `sky=12` | +1% | +0.06 | | |
| `adv_metal=0.1` | +1% | -0.03 | | |
| `cross=5 cross_go=12 cross_keep=1.0` | 0% | -0.02 | | |

By the rule only `adv_lo=5` goes in. It had +7% ±7 in the whole games of fl9 as well.

**Version lb9**, the candidate, is `build.py races=legion+bugs legion.sting=4 legion.adv_lo=5`. Against `lb8` it has the bombers' template, attack group, and factory entry more, and six of Legion's entries for advanced extractors and factories differ. It plays 128 whole games on the eight Orbital maps (`milestone.py --rounds 8`).

**Guard and air fabbers in the client** (`sting=4 ferry_air=1 keep=4 att_min=4 band_max=6`, EVAK-TWO, both seats, recorded to 700 s, 2026-12-29). Both do what they were made for. Both other planets have a base by 313 s, from either seat. By 400 s Harrow has lost 6 fabbers and extractors from the first seat and 11 from the second one, where
it had lost 15 without the guard in the recording before. That isn't enough from the second seat: at 612 s Harrow has 18 extractors against 30, and 23 land fighters against 62. The series above finds no gain in games for either, so both stay off.

**Two long games of `lb8`, recorded in the client** (against Q-Uber, 2026-12-29, with the place of every unit) show where a won game stops.

- *Experiencia, drawn at 60 minutes:* from about 20 minutes on Q-Uber has nothing left on the first planet, and on the second one its Commander, 32 extractors, 54 land units, 18 orbital fighters, and no Umbrella. Harrow has 84 thousand metal of army then. At the end it has 3,100 land units on the third planet, where no enemy is, and 760 on the
  first, 1.2 million metal in all, and is at the limit of units. It never got to the second planet: a transport of its own stood loaded above it from 314 to 1,401 s, and that shuts a planet to all others ([gap G54](documentation-gaps.md)).
- *EVAK-TWO, lost:* both of its transports stood loaded above the second planet from 312 s on, and Q-Uber had that planet for itself.
- In all recordings so far this happened to 6 of Harrow's 23 arrivals on Experiencia's second planet and to 3 of 5 on EVAK-TWO's, and to Q-Uber's as well. EVAK-TWO is also the map where Legion scores least.

**What could settle other planets instead.** `orb_lead=1 ferry=0 orb_mine=6` (orbital fabbers alone, which build a teleporter and extractors) works and comes too late, at 400 and 615 s. Legion's flying teleporter can't be used by an AI at all ([gap G61](documentation-gaps.md)). `ferry_air=1` puts air fabbers on the transports: these get down
everywhere. In four recorded games to 16 minutes (Experiencia and EVAK-TWO, both seats) Harrow had both other planets by 314, 313, and 464 s, and in the fourth only by 681 s, because the first four pairs of transport and fabber never met. `ferry_air=2` lets both kinds board. With either, an air factory makes its first two fabbers before
anything else once the launch pad stands. A series of whole games has to show what that is worth.

**`lb9` gave 65%** (128 games: 74 won, 18 drawn, 36 lost), so not the 70% that a counted series needs. Fourteen of the 18 draws are on two maps, Experiencia (10) and Duelist System (4). In 82 of the first 127 games Harrow's land army is worth at least twice the enemy's from some moment to the end, and the median game then takes another
583 s. In the counted games against Q-Uber that is 114 s for the base game (`lb7`), 361 s for the Bugs (`lb7`), and 342 s for Legion (`lb8`). In the longest draws Harrow has 4 to 80 times the army for 50 minutes, and Q-Uber goes from about 70 buildings to 200.

**Launchers for a won game** (against Q-Uber, 2026-12-29, build 124761; whole games of the same faction). All are `lb9` with `army_top=1200 ferry_won=3` and nuclear launchers, for an enemy that sits on another planet:

| Version | Settings on top | Experiencia: won, drawn, lost |
|---|---|---|
| `lb9` | without any of these | 5, 10, 1 (62%) |
| `lb10` | `silo=8 silo_mex=90` | 6, 2, 4 (58%) |
| `lb11` | `silo=3 silo_n=3 silo_mex=60` | not played as a series |
| `lb12` | `lb11` and `silo_deep=15 salvo=3 won_top=300` | 7, 2, 3 (67%) |
| `lb13` | `lb12` and `silo_eyes=4` | 4, 2, 0 (83%, first seat only) |

- **Launchers wait for metal, not for power.** In a logged game of `lb11` Harrow made 500 to 780 metal a second and its builders asked for 1,450 to 1,820. From 60 basic extractors on, the launchers also took every advanced fabber, and no advanced extractor was built before 1,650 s. So `silo_deep` waits for 15 advanced extractors, a number
  from Harrow's own games.
- **Finished missiles are hardly fired.** In the longest logged game about 23 missiles were ordered from 1,590 s on, and hardly one flew before about 2,490 s. A strike needs a place that the AI knows of, and only the first place on its list is judged. In a recorded draw on Experiencia six launchers hit nothing on the enemy's planet for 1,000 s,
  and Harrow's only scout satellite never stayed there. So `silo_eyes` keeps four satellites once there is a launcher.
- **An army limit where the land is won** (`won_top`) works for each planet, and several planets together keep about 700 land units.

**How the Commander dies** (eight recorded client games of `lb11`: four won, two drawn, two lost). Both losses were ground attacks, one with 21 drones on the Commander. No recording shows bombers doing it, so `flak_com` (anti-air towers round the Commander) stays off.

**Where the army is** (the same recordings, and older ones of Legion and the Bugs): on both sides about half of its time is spent at home, 4 to 20% near the enemy, and the rest on the way. A clearly stronger group near an enemy building destroys it within 40 s in about half of 53 cases, and in the others it stays or leaves.

**When an attack is refused** (the log of the attack entries, 2026-12-29). A group leaves when the game's network for land attacks rates some place high enough. On Haze it refused nearly every group from 421 to 540 s, with 3,600 to 11,000 metal of army against 3,600 to 6,900, and allowed all before and after. In a lost game on Experiencia Harrow had
twice the enemy's army and more from 720 s on, and got no large group allowed until its Commander died at 1,101 s with 350 land units alive. So the networks are worth a try of their own: `net=1`, below.

**And when there is nobody to attack.** In a logged draw on Basilica 657 land units stood idle from about 1,800 s on, without a loss, as Harrow knew of no enemy left on the ground of that planet, while Q-Uber still had 830 land units and 170 buildings at 2,400 s, so probably on the asteroids. No network helps there.

**Why the larger army doesn't cross** (`ln1` on Experiencia, drawn, recorded in the client with the place of every unit, 2026-12-29):

- From 307 to about 1,285 s two of Harrow's transports hung loaded with tank fabbers above the enemy's planet, which is mostly water, and shut it to every other transport. Q-Uber had 0 to 25 land units there in that time, and Harrow 256 to 337 in all.
- Three teleporters were started there later, at 1,623, 1,743, and 1,873 s. Each was destroyed within 15 to 45 s. A teleporter is 1,000 metal and a tank fabber spends 11 to 13 metal a second, so it needs 80 to 90 s.
- At home 100 to 280 land units stood within 200 of the teleporter all that time. One that stands for half a minute on the enemy's planet would bring hundreds of them over.
- On EVAK-TWO, lost the same day, transports hung above the second planet from 306 to 1,114 s.

**A landing party** (`beach=3`): where the land is won, three *advanced air fabbers* take the transports and the tank fabbers stay at home. They get down everywhere, as the air fabbers of `ferry_air` did, and one spends about 57 metal a second, so a teleporter takes 17 s, and less with three. The price is an advanced air factory (4,800 metal) and 2,200 metal
for each fabber, which an army that has won its planet can pay. `lb14` is `lb13` with `net=1` and `beach=3`.

**The larger army is always on its way to another planet** (`ln1` in the client against Q-Uber, eight games: three won, two drawn, three lost; 2026-12-29). The table has the times at which Harrow had 60 land units or more on a planet, at least four times the enemy's, and Q-Uber still had a base there:

| Game | Planet | For | Land units | Q-Uber's buildings | Near the enemy |
|---|---|---|---|---|---|
| Hemlock, lost | Macula | 1,320 s | 300 against 11 | 43, and its Commander | 2% of the units |
| EVAK-TWO, drawn | the first | 720 s | 363 against 62 | 10 | 2% |
| EVAK-TWO, drawn | the third | 520 s | 119 against 7 | 3 | 4% |
| Experiencia, drawn | the first | 480 s | 148 against 15 | 39 | 13% |
| Experiencia, drawn | the third | 400 s | 200 against 11 | 7 | 5% |
| the three games won | four planets | 760 s in all | 80 to 173 against 0 to 24 | 3 to 40 | 8 to 24% |

- **The pool is empty.** A logged game on Hemlock (`net=1`, lb12's other settings): on Macula the smallest attack group found its three units in the pool in 20 of 8,368 checks up to 1,080 s, and each time the other two tests passed too. The network wasn't asked.
- **`Crossing Now` empties it.** This entry sends units to a planet that asks for help, and all its conditions passed on Macula in every check from about 900 s on. It comes before the attack groups and has no minimum, so it takes every unit that comes free, ten times a second.
- **The units go round in circles.** In the recorded loss on Hemlock 1,074 units made 1,604 crossings, 58% of them by a unit that had crossed before. With `lb11` that was 36% in a game on Hemlock, 39% in one on Basilica, and 0 to 12% in the other six. For Q-Uber's units it's 0 to 2%. The Bugs had the same fault, and `cross_in=1` was made for it. Legion doesn't have it, because fl10 and fl11 saw no sure gain up to 1,500 s.
- **`cross_in=1` isn't enough.** It still sends everything away from a planet with a weak enemy, and so leaves that enemy's base alone.

**Attack first, then help** (`cross_in=1 cross_rest=12`): a planet that is rid of the enemy sends what it has, as before. One that still has a weaker enemy on it offers its units to the attack groups first, and sends only what they leave, once that is 12 units or more. Four logged games with Harrow from the second seat, up to 2,100 s: three won
(Hemlock at 1,410 and 1,460 s, Experiencia at 1,080 s) and one undecided on Hemlock. In those games three units were free on Macula in 8 to 67% of the checks from 600 s on. The first form, which let one group at a time leave ahead of the attack groups, won one and lost one and was dropped: with attacks refused, 55 units or more stood free on Macula in 29% of the last checks, and the Commander died on Hemlock.

`ln1`'s 128 whole games were stopped when this was found, and so were `lb13`'s and `lb14`'s.

**Series fl12** (Legion against Q-Uber, whole games on the eight Orbital maps, 128 games; base `sting=4 adv_lo=5 army_top=1200 ferry_won=3 won_top=300`) has six changes: `cross_in=1 cross_rest=12`; `net=1`; `beach=3`; the launchers of `lb12` with four scout satellites; `lone=1` (single units may attack); and `core=0.25`.

How it is read (written before its first result): a change goes into the candidate if score and lead are both above zero, one of them by at least one and a half standard errors. `cross_rest` also goes in if its score is above zero by any amount, because the mechanism was seen in the log and in the recordings. The candidate then plays 128 whole games of its own.

It gave **72%** over 128 games: 88 wins, 9 draws, and 31 losses, none void.

| Change | Settings | Score, ±7.2% | Lead, ±0.13 | Chance at ten minutes, ±4.6% |
|---|---|---|---|---|
| A landing party of advanced air fabbers | `beach=3` | +10% | -0.11 | -2.6% |
| Harrow's own networks | `net=1` | +2% | +0.12 | +6.6% |
| **Attack first, then help** | `cross_in=1 cross_rest=12` | +1% | -0.02 | +0.8% |
| Late launchers and four scout satellites | `silo=3 silo_n=3 silo_mex=60 silo_deep=15 salvo=3 silo_eyes=4` | +1% | -0.09 | -4.5% |
| Single units may attack | `lone=1` | -5% | -0.01 | +1.0% |
| Fewer support units | `core=0.25` | -9% | -0.14 | -3.3% |

- **Attack first goes in by its rule, and it's worth nothing that can be measured here.** After 27 games it stood at +34%, after 63 at +22%, and at the end at +1%. What the recordings showed is real, but curing it doesn't win more of Legion's games.
- **The landing party doesn't pass, because of its lead.** But the lead is taken at 900 and 1,200 s, and by then the party has only cost metal. In the 62 games that lasted longer than 1,300 s it has 18 wins, 3 draws, and 10 losses, and without it Harrow has 7, 6, and 18. That was looked up after the series, so it's a reason to test it again and no proof.
- **The launchers bring nothing** in whole games, after two versions built round them (`lb12` and `lb13`). They stay out.

**Series fl13** tests the two again, in every combination: `cross_in=1 cross_rest=12` and `beach=3`, on the same base and maps, both seats, 128 whole games. How it is read (written before its first game), with the score of fl12 and fl13 together (±5%):

- The landing party goes in if that score is at least one and a half standard errors above zero. The lead doesn't count for it.
- Attack first stays in if that score is above zero.
- The version that comes out plays the counted series if both series together put it at 70% or more.

The review of [#33](https://github.com/Quitch/Harrow-AI/pull/33) changed `beach` in the generator while fl13 ran. As played, a transport with a tank fabber doesn't leave for an unsafe planet while the enemy is weak at home and fewer than 40 land fighters stand there. Now it does. The entry also asks for 80 extractors, so that hardly ever comes up, and the results count for both.

It gave **64%** over 128 games: 74 wins, 15 draws, and 39 losses, none void (finished 2026-12-30).

| Change | fl12's score, ±7.6% | fl13's score, ±7.8% | Both, 256 games, ±5.5% |
|---|---|---|---|
| **Attack first, then help** (`cross_in=1 cross_rest=12`) | +1% | +23% | **+11.7%** |
| **The landing party** (`beach=3`) | +10% | +12% | **+10.9%** |

| fl13, 32 games each | Without the landing party | With it |
|---|---|---|
| Without attack first | 48% | 56% |
| With attack first | 67% | 83% |

- **Both go in**, each by its rule. In the two series together the games with both stand at 49 of 64, **77%**, and those with neither at 34.5 of 64, 54%.
- **The gain is in the long games.** Past 1,300 s, Harrow with attack first has 18 wins, 8 draws, and 10 losses, and without it 5, 7, and 23. With the landing party it's 15, 7, and 14, and without it 8, 8, and 19.
- fl12's reading that attack first is worth nothing doesn't stand. One series of 128 games has an error of about 7.5 points, so a gain of ten can go unseen in it.

**Version lb15** is `python tools/build.py <folder> races=legion+bugs` with Legion's settings from `tools/races.json`, which now hold `sting=4 adv_lo=5 army_top=1200 ferry_won=3 won_top=300 cross_in=1 cross_rest=12 beach=3`. Against `lb8` only entries that Legion uses differ, so the base game's and the Bugs' counted series (10 to 13) hold for it. By the rule above it plays
the counted series. First it plays Land and Hybrid on the development maps: both milestones must hold, 60% each.

**Series fl14: Legion on separate starts** (written on 2026-12-30 at 03:20 UTC; `lb15`'s own games had begun, with one win and three losses, and none of the others). `lb15` and three versions of it play the eight maps of `space2` from both seats against Q-Uber, 16 games each, up to 3,600 s:

| Version | Settings on top of `lb15` |
|---|---|
| `lb15q` | `quiet=0.15`: the quiet home that MLA has had since `m2d`, without the unit cannons, which Legion doesn't have. An army with no enemy on its planet stops growing at a guard, and the metal goes into fabbers, extractors, an orbital factory, and orbital lasers |
| `lb15s` | `silo=8 silo_mex=40`: the Bugs' nuclear launchers |
| `lb15qs` | Both |

- **Why.** The first two games on Annihilator System were lost at 30 and 37 minutes. Harrow had 314 land units at 900 s, with nobody to fight, and 12 fabbers against Q-Uber's 26 to 30. Q-Uber had 12 to 14 advanced extractors by then against 0 to 2, and won with 16 orbital railguns and 22 lasers against 4 fighters.
- **Why `quiet` was off.** One series on `space` gave `quiet=0` +13% ±9, and it was taken as provisional. The maps of `space` have no separate starts, so it couldn't show what the rules are for.
- **How it's read.** Each change by itself, over the 14 games of each version on the seven maps with separate starts. It goes on if its score is above zero by one and a half standard errors (about ±12%). What goes on then plays the maps of `space`, where it must not cost more than one standard error.

**fl14 was stopped early** (2026-12-30, 05:09 UTC). `lb15qs` lost 15 of 16 and drew one. `lb15q` lost five of seven and drew two, so it could hardly reach the mark. `lb15s` wasn't played. The quiet home gives Legion Q-Uber's economy (398 thousand metal spent by 1,200 s against 380, in the same mix), and it still loses. So the money isn't what's missing.

**What decides separate starts: who gets a teleporter to live on the other's planet.** Six games of `lb15qs` against Q-Uber recorded in the client (Zaphod twice, Annihilator twice, Monday Night, Pax; every unit's position each ten seconds) had 149 teleporters on the enemy Commander's planet:

| | Harrow's | Q-Uber's |
|---|---|---|
| Teleporters raised there | 55 | 94 |
| Median life | 31 s | 14 to 42 s |
| Those that 20 or more land units came through | 4 | 6 |
| Most units there at once after that | 34 to 94 | 52 to 324 |
| Median distance of the army at home from its own teleporter then | 471 | 285 |

- **A landing is a race.** One orbital fabber raises a teleporter in 22 s, a land fabber in 90. The enemy's bombers are over it after 18 to 32 s. The first soldiers arrive 30 to 55 s after it's begun, as they walk to the one at home first. A teleporter that let an army through stood for 43 s or more.
- **Bombers kill it.** They were within 150 of 31 of Harrow's teleporters when these were last seen, land units of 5. For Q-Uber's it's 57 and 15.
- **The side whose army comes through first wins.** Q-Uber's 100 to 270 units ended three of the games. Harrow's army of 100 to 340 stood at home all that time.
- **Harrow tries less often, and one fabber at a time.** Its orbital fabbers fly there alone, whenever one is free.
- **Legion hardly scouts its own planet.** It has one air scout there, and in one game none at all. Q-Uber has two or three land scouts at home all game. In that game Harrow had 180 to 325 land units at home and Q-Uber a foothold on the same planet, first 45 and later 180 units and buildings strong, 550 to 850 from Harrow's Commander.
  The army went to and fro 300 to 550 away from it for eight minutes and lost. Whether more scouts would have sent it isn't known: in debug games of Legion with two land scouts the attack test failed in most checks
  too, but there was no enemy foothold at home in them.

**Series fl15: the landing** (written on 2026-12-30 at 05:10 UTC, changed at 05:17 UTC, after one lost game of the first version and one lost recording). Three versions on top of `lb15`, on `space2` from both seats against Q-Uber:

| Version | Settings |
|---|---|
| `lb15e` | `eyes_land=2`: two land scouts, as the Bugs have |
| `lb15st3` | and `storm=40`: where no enemy Commander is known at home and 40 land units stand there, three orbital fabbers are built, leave together, and raise one teleporter in 7 to 8 s. No transport goes there meanwhile, because a fabber on its way shuts the planet to the others |
| `lb15st4` | and `hold_bombs=30 hold_eyes=3`: 30 bombers and three scout satellites stay over such a home, against the enemy's teleporters |

The first version, `lb15st1`, had the landing without the scouts, and its orbital fabbers still left one by one.

**fl15 was given up the same day** (2026-12-30, 06:20 UTC). `lb15e` had one win, four losses, and a draw. The landing (`storm`) can't work, and `lb15st3` and `lb15st4` were not played:

- **Only one orbital fabber can go at a time.** In 14 short bench games, fabbers that took the trip in the same tick all left. Taken in different ticks, only the first one left, and the others kept the task and stood at home for good
  ([gap G62](documentation-gaps.md)). In a recorded game three of them stood there from 759 s to the end. No way was found to make three take it in one tick. The option is gone from the generator again (it was in commits 98c9199 and 21ace0a).
- **Orbital lasers hover over the enemy's planet and don't attack,** because the AI has no land rally point there. An extractor or a teleporter that an orbital fabber builds there gives one within a minute or two
  ([gap G63](documentation-gaps.md)).
- **But Legion's lasers don't kill the Commander even then:** 12 of them with 20 fighters, 500 from Q-Uber's Commander at 200 s, none of 12 games to 520 s, with or without the point. One costs 5,000 metal, has 900 health, and a range of 40.

**Harrow's Legion wins the economy and can't use it.** Three debug games of `lb15e`'s settings, stopped at 1,840 to 2,040 s with nobody beaten (basic and advanced extractors, and land units):

| Map | Time | Harrow | Q-Uber |
|---|---|---|---|
| Pax | 2,040 s | 166 and 126, army 1,297 | 51 and 41, army 91 |
| Gaf System | 1,801 s | 118 and 53, army 753 | 95 and 59, army 579 |
| Annihilator System | 1,801 s | 73 and 23, army 321 | 77 and 55, army 939 |

### An orbital titan for Legion

The Tyr costs 40,000 metal, as much as eight orbital lasers. It has 21,000 health, does 2,400 damage a second over a radius of 160, and hits everything but orbital units. Orbital fabbers build it. Harrow has built no titan of any kind so far.

**On the bench** (2026-12-30, 06:21 UTC, build 124761): one Tyr 400 from Q-Uber's Commander at 200 s, with 20 fighters and two orbital fabbers that build extractors there. The Commander was dead in **five of five** games, at 385 to 506 s. The sixth game was
stopped with the series at about 400 s.

So Legion gets `sky_titan=N`: from `titan_mex` extractors in all on, `titan_crew` orbital fabbers from `titan_pads` launch pads build one at home. Where the enemy lives on another planet, one of the crew goes ahead when it's ready and builds `titan_mines` extractors there. The titan
follows by `TransferOrbitalToPlanet` and attacks by `OrbitalLaserAttack`, first of all orbital groups. Where the enemy lives on the same planet it attacks from home.

**Later on the bench it's harder.** The same drop at 900 s killed the Commander in 1 of 3 games, and the Tyr died within 60 to 240 s. At 700 s by task: `OrbitalLaserAttack` 2 of 6, `Scout` 2 of 5, `OrbitalRecon` 0 of 3.

**Whole games with a debug log** (against Q-Uber as Legion, 2026-12-30, the seven maps of `space2` with separate starts, Harrow in the first seat). `lb15` had 0-11-2 on these maps. These games are for finding faults, so they aren't counted anywhere:

| Games | Version | Result | What went wrong |
|---|---|---|---|
| t1, t2 | the titan alone | 3 won, 1 lost, 1 draw, 3 undecided | A Tyr can't hit anything in orbit. In four recorded games each one died to an Omega or to 9 to 34 fighters, with none of ours near |
| t3 | and fighters in the titan's group | 0 won, 2 lost, stopped | The entry that lets idle fabbers help was gone, so one fabber built each titan alone, in 1,000 s |
| t4 | helpers back | stopped | The titans waited at home: single groups of fighters had taken all fighters |
| t5 | no such groups at home while a titan lives | 1 won, 4 lost, 2 undecided | Harrow's Commander dies at home |
| t6 | and `quiet=0.15` without lasers | 1 won, 3 lost, 2 undecided, 1 void | see below. Styx, where both start on one planet, was lost too |
| t7 | and `titan_wing=12 ferry_until=30`, anti-nukes before titans | 3 won, 4 lost | see below |
| t8 | and `flag=3 titan_pair=2`, up to six anti-nukes | **0 won, 6 lost, 1 undecided** | Titans over the enemy's planet that don't attack, or that never get there. Styx was lost to an early raid |

Together that's 8 won, 20 lost, and 4 undecided at the end. Seven games can't tell t7's 3 from t8's 0, and each set changed several things, so no set is better than another by these numbers.

**What the wins have in common** (all 32 decided games of t1 to t8 on separate starts, from their logs):

| What became of the titans | Games | Won |
|---|---|---|
| None ever reached the enemy's planet | 6 | 0 |
| One was there, and Harrow had no land rally point there at any pause in the 700 s after the first titan | 14 | 2, 14% |
| One was there, and there was such a point at one pause or more | 12 | 6, 50% |

- **The first titan decides.** All eight wins have it at 871 to 1,021 s, and seven of them end 225 to 640 s later. In most losses it stood as early, and hovered over the enemy's planet or stayed at home: on Pax in t8 there were four of them and none was lost.
- **The crew's extractors never came.** `Titan Mine` never passed in t7 and t8. Its test for a metal spot failed 93 thousand to 820 thousand times a game, probably because Q-Uber holds them all by then. On the bench at 200 s it passed.
- **Its teleporter doesn't get finished either.** The fabber has 100 health and needs 22 s. On Zaphod in t8 Harrow lost 13 orbital fabbers between 900 and 1,200 s, and no teleporter there was finished.
- So the points that did exist came from land fabbers that a transport had brought, and that is chance.

**What both sides pay for** (mean of the games on separate starts of t7 and t8 at 1,800 s, thousands of metal; 9 games): Harrow 895 and Q-Uber 837 in all. Harrow has 200 in land units, 80 in fabbers, and 175 in titans, and 5 in Omegas and none in nuclear launchers. Q-Uber has 115 in land units, 55 in fabbers, 94 in Omegas, 64 in lasers, and 91 in launchers.
Q-Uber built an anti-nuke in one of these 14 games. That is no opening for Harrow's own launchers: in the 14 games of `lb15qs` on separate starts it had one to eight in 12, and Harrow won none.

What the logs of t6 and t7 show:

- **Nuclear missiles take Harrow's home apart.** In 11 of the 13 finished games of `lb15` on separate starts, Harrow lost 14 or more buildings with 5 or more power plants within 30 s, once to four times a game. It never did that to Q-Uber. Q-Uber's first launcher stands at 720 to 1,050 s, and the first
  missile hits 350 to 500 s later. Harrow has 0 to 2 anti-nukes, and at the end up to 20 launchers face them. Each stops one missile at a time. So `anti_n=6 anti_step=25` builds the first at `guard_all` extractors and one more for each 25 after that, before the next titan.
- **Transports shut the enemy's planet to the trip.** The orbital fabber's trip needs a planet without a land fabber of ours on it or on its way, and Harrow's transports are on their way to the enemy's planet nearly all game. In t6 that test failed in 99% of the checks, there was no extractor of ours there,
  no land rally point, and the titans hovered. So with `ferry_until=30` no transport leaves from 30 extractors on.
- **The trip also stopped at the limit of titans,** by a test that belonged to the titan. On Demon's Den five of them waited for 500 s with 118 fighters beside them, and the game was lost with twice the enemy's extractors.
- **Between two titans every fighter at home went into groups of its own,** and the next titan waited for 16 free ones in 93% of the checks. `titan_wing=12` forms groups of 12 at home only from what is over, and with `titan_pair=2` two titans leave without fighters.
- **`quiet` didn't know who lives where.** It asked whether an enemy Commander is remembered on the planet, and the AI forgets one within minutes. So on maps where both start on one planet Harrow stopped its army there too: all five games on Styx with `quiet=0.15` were lost, and those without it went 2-2.

**A wall as a memory.** In 14 short games a probe logged four tests on Harrow's home planet, once a tick, to 900 s:

| Test | Both start on one planet (9 maps) | Separate starts (5 maps) |
|---|---|---|
| no enemy Commander remembered | true most of the time from 360 to 660 s on, on 6 maps, and for two minutes on EVAK-TWO | always true |
| `AloneOnPlanet` | never on 7 maps. From 633 s on EVAK, when the enemy had nothing left there, and in 1% of the checks of one minute on Basilica | first true at 247 to 426 s on all 5, and then on and off |

So `flag=3` builds up to three walls of 50 metal by the Commander when `AloneOnPlanet` is true, and every rule for an enemy who lives elsewhere asks for a wall. Harrow builds none for anything else.

**Scouting over the enemy's planet doesn't help.** Bench of 2026-12-30: one Tyr and 20 fighters, 1,000 from Q-Uber's Commander at 900 s, on the seven maps with separate starts, both ways round, to 1,500 s. With the attack task Q-Uber's Commander was dead in 3 of 14 games, and Harrow lost 2.
With `Scout` in its place, which needs no land rally point (`titan_roam=2`), it was dead in 2 of 13, with one void game. So a titan that costs nothing wins one game in five from there, and the titan isn't the main plan any more. The next thing to look at is why Harrow loses.

### The main base moves away from its defences

**Harrow's Commander doesn't stand where its defences are.** 16 recorded games of Legion on separate starts, from 900 s on:

| Measure | Result |
|---|---|
| Distance of the Commander from its start | median 120 to 775, by game. It's more than 400 away in 70% of the samples |
| An anti-nuke within 250 of it | in 0 to 85% of the time, median 38% |
| Four or more Umbrellas within 300 of it | in 0 to 99% of the time, and under 10% in half of the games |
| When it dies | usually no Umbrella within 200, with 4 to 18 on the planet, and in about half of the games no anti-nuke within 300 |

The entries for Umbrellas and anti-nukes ask how many stand on the planet. So once the number is reached, nothing is built beside a Commander that has moved.

**Why it walks.** The [Queller docs](https://github.com/Quitch/Queller-AI/blob/develop/docs/ai-engine.md#which-base-an-item-is-measured-against) say that the AI holds a Commander to its main base only until it has seen the whole planet and knows of no enemy there. On a separate start that is from about 250 to 430 s on.
Then the Commander takes work at every base on the planet, like a fabber: in the recordings it built vehicle factories, advanced extractors, and power plants 400 and more from its start. The main base itself moves too. In the eight games of t8 it changed 8 to 42 times on Harrow's home planet, and the first time
at 64 to 260 s, before there can be an enemy.

**What an Umbrella is worth.** Legion's costs 1,000 metal and does 200 damage a second to anything in orbit within 350. An Omega costs 14,000, has 5,500 health, and has to come within 120 to hit the ground. 14 Umbrellas beside the Commander kill one every two seconds, for the metal of one Omega.

So four options, all for the base that has the walls of `flag`, which stand where the Commander was when the AI had seen the whole planet:

- `com_stay=1`: the Commander works only in that base. Every entry that it shared with the fabbers has a second one for it alone, with that test.
- `fort_umb=N`, `fort_gun=N`, `fort_anti=N`: so many Umbrellas, towers, and anti-nukes in that base, by `UnitCountInBase` in place of a count for the planet, from `fort_mex` extractors on.

**Anti-nukes stood in the wrong places.** In 14 recorded games of Legion 48 nuclear hits (ten or more buildings gone within 150 of one place between two frames) landed on Harrow, with 1 to 13 enemy launchers standing. An anti-nuke reaches 300. For 42 of the 48 none of Harrow's stood within 300 of the place,
and for 6 one did. So they work, and the enemy's missiles go to the extractors and power plants that none covers. An interceptor costs 5,000 metal and a missile 30,000, and one anti-nuke makes four interceptors in the time that a launcher needs for a missile.
So `anti_field=N` builds up to N more over the other bases, each 200 or more from the next.

**Debug games with these options** (Legion against Q-Uber, separate starts, Harrow in the first seat; for finding faults, not counted):

| Games | Version | Result |
|---|---|---|
| t9 | `com_stay=1 fort_umb=14 fort_anti=3 fort_gun=6`, to 2,700 s | Lost Demon's Den (1,976 s) and Piratical (1,859 s). Monday Night, Pax, and Zaphod undecided and far ahead, for example 363 extractors to 129. Two void |
| t10 | `fort_anti=1 anti_field=6 anti_step=15`, and titans by threes | Stopped at 2,200 to 2,400 s: Monday Night 489 extractors to 78, Pax 360 to 94, Gaf 282 to 153. Six titans and 200 to 317 fighters waited at home, because groups of 12 fighters left the pool before there were 48 for the fleet |

All three maps of t10 were lost by 2,400 s in t8. A home that holds also lets the economy grow: by 1,500 s Harrow has spent 909 thousand metal on Pax, and Q-Uber 523.

### Planets as weapons for Legion

Until 2026-12-30 Harrow had nothing to end a game on separate starts with: of the 27 counted Orbital games of Legion on such maps it won none, lost 6, and drew 21. The [Queller docs](https://github.com/Quitch/Queller-AI/blob/develop/docs/ai-engine.md) say that the AI launches a planet by itself
once enough planet engines stand on it, and fires a metal planet's weapon once it holds five Catalysts, and aims both at the planet where the enemy's Commander and economy are worth most. MLA had engines once (series s10), and lost them because they cost more than they won in an economy half the size of today's.

- `halley=N`: from N extractors in all on, engines on a planet that has neither Commander. A fabber raises an advanced factory there first, and `halley_crew` advanced fabbers build the engines.
- `cata=N cata_deep=N`: Catalysts on a metal planet, from N extractors and N advanced ones on. At 60 extractors without the second number they took every advanced fabber from the extractors (44 at the end in place of 127).

**Debug games** (Legion against Q-Uber, the seven maps with separate starts, first seat, a draw at 3,000 s; for finding faults, not counted):

| Games | Version | Won | Lost | Draw |
|---|---|---|---|---|
| t11 | titans by threes, no more than 150 land units at home; stopped early | | Annihilator (1,951 s), Demon's Den, Zaphod | |
| t12 | no titans, nuclear launchers | | Annihilator (2,245 s), Demon's Den (2,694 s) | Monday Night (546 extractors to 78), Pax |
| t14 | `halley=60 cata=60`, launchers from 150 extractors on | Zaphod (1,424 s), Pax (1,737 s), Monday Night (1,885 s) | Annihilator (2,102 s), Demon's Den (2,019 s), Piratical (2,324 s) | Gaf |
| t15 | the same with transports in the whole game, `halley_crew=10 cata_deep=20` | Annihilator (2,162 s, by Catalysts), Pax (1,722 s), Monday Night (2,363 s) | Demon's Den (1,820 s), Piratical (1,854 s), Zaphod (2,458 s) | Gaf |
| t16 | and `ferry_air=3 halley_guard=1`, with more anti-nukes: `guard_all=30 anti_step=15 fort_anti=3 fort_match=5` | Zaphod (1,378 s), Monday Night (2,250 s), Piratical (2,306 s), Demon's Den (2,648 s) | Annihilator (1,588 s) | void: Gaf and Pax |
| t17 | and the engines early: `halley=40 halley_works=20 flag_mex=20 cata=50 cata_deep=10 cata_crew=12 ferry_land=12` | Pax (1,476 s), Monday Night (1,877 s), Piratical (1,943 s), Demon's Den (2,147 s) | Annihilator (1,263 s), Zaphod (1,656 s), Gaf (2,063 s) | |

So all four versions have about half of the points (14 won, 10 lost, 2 drawn), on maps where `lb15` had 2 draws from 13 games. Four sets of seven can't tell the versions apart. What the losses have in common:

- **Q-Uber's nuclear missiles**, on Demon's Den and Piratical. In t14 the Commander died on Demon's Den with everything around it standing, 252 extractors to 134, one anti-nuke in its base, and 14 enemy launchers. `SystemThreat` with `Nuke` counts the launchers that the AI knows of, one each, so `fort_match=N` builds as many anti-nukes in that base, N at most.
- **The movable planet stays empty.** Hell Raiser (Demon's Den) and Clew (Piratical) have no metal, and are 60% water or lava. In a recorded game a transport of each side stood over Clew's water with its fabber from 330 and 384 s to the end, and a planet with a loaded transport counts as held.
  `ferry_air=3` sends air fabbers instead, which get down everywhere, unless an enemy has been seen at home. In the next games Harrow had a base on both.
- **An enemy fabber that hangs over the home planet** counts as an army there, so `AloneOnPlanet` never passed on Piratical, the walls weren't built, and with them no engine and no fort. In 60 debug games, what the AI knew at 400 s of the enemy's economy on Harrow's home planet was 1,800 and more where both started there, and 0 to 1,050 where not,
  and a Commander was known only where both started there. Only three of the 60 games had a shared start, all on Styx, so the shared side is thin. So `flag_mex=20` also builds the walls from 20 extractors on where neither a Commander nor any extractor, plant, or factory of the enemy's is known.
- **One missile destroys the engines that stand.** `halley_guard=1` adds an anti-nuke there.
- **Q-Uber has Catalysts too.** On Annihilator its fifth stood at 1,950 to 2,245 s in three games, and each time Harrow's planet was gone. In a fourth the game was over at 1,588 s, when it had four.
- **On Annihilator the land war comes first.** Both homes are metal planets, and each side lands on the other's from 150 s on. In t17 the extractors were level at 810 s (53 to 56), with 46 land units to 152: Harrow had spent 24 of its 164 thousand metal on Umbrellas, 15 on an anti-nuke,
  and 20 on land units, and Q-Uber 43 of 201. The planet was lost from 900 s on.
- **Many anti-nukes aren't enough by themselves.** Gaf in t17 was lost at 301 extractors to 117, with seven anti-nukes against eight launchers, and Zaphod with four against four. Where these stood isn't in a headless log.
- **Harrow's own launchers may not fire.** On Gaf the first three stood at 1,440 s, and 18 at the end, against one anti-nuke, and nothing of Q-Uber's was hit until 2,063 s. One missile takes 333 s, 90 metal/s, and 6,000 energy/s.

**The walls on shared starts** (sh1: seven maps of `space` to 1,500 s with t17's version). On Styx and Experiencia `flag_mex` built the walls at 722 and 810 s, with the enemy still on the planet: by then the AI remembered neither its Commander nor its economy. The seven older games on Styx with the walls
but without `flag_mex` have none. So `flag_mex` tells the two kinds of start apart only in the first ten minutes, and it can't go into a version as it is.

**A storage remembers a shared start** (`flag_mark=N`). In 14 debug games to 900 s the enemy economy that the AI knows of on Harrow's home planet, `EconomyProduction`, reached 923 or more by 400 s where both started there, and stayed at 350 or less on separate starts. So Harrow builds one metal storage when it reaches N
or a Commander is known there, before any wall stands, and `flag_mex` builds no walls where the storage is. In four games to 1,000 s with `flag_mark=900` (sh2) the storage came at 217 s on Styx and 244 s on Experiencia, without walls, and the walls at 300 s on Annihilator and 391 s on Piratical, without a storage.

**Series fe32: what ends a won game, written before its first game** (2026-12-30). Legion against Q-Uber, 16 versions of eight changes to t15's version, the seven maps, each version once per map, half from each seat, a draw at 60 minutes: 112 games.

| Change | Settings |
|---|---|
| `anti`: anti-nukes earlier | `guard_all=30 anti_step=15 fort_anti=3` |
| `match`: an anti-nuke in the Commander's base for each launcher known | `fort_match=8` |
| `air`: air fabbers on the transports | `ferry_air=3 ferry_land=12` |
| `rush`: engines and Catalysts early | `halley=40 halley_works=20 cata=50 cata_deep=10 cata_crew=12` |
| `guard`: an anti-nuke beside the engines | `halley_guard=1` |
| `early`: launchers from 90 extractors on | `silo_mex=90 silo_deep=10` |
| `walls` | `flag_mex=20` |
| `army`: a larger guard at a quiet home | `rest_army=40` |

How it is read:

- The score decides, not the lead. The lead measures the economy, and Harrow loses these games with the larger one. It is reported only.
- One standard error of a change is about 9 points, so one of eight clears 1.5 of them by chance. The series is a screen: the gate's 64 new games are the test.
- 1.5 standard errors or more above zero: the change goes in. Between 0.5 and 1.5: it is played again from the other seats, and read from both halves together. Below that: out.
- `walls` can't go in by this series, whatever it says, as all seven maps have separate starts. It needs a way to remember a shared start first, and a series on `space`.
- What goes in is played on `space` afterwards, where both start on one planet. There it may cost no more than one standard error.

**fe32 was stopped after 16 of its 112 games** (2026-12-30, 14:46 UTC), for two faults that its base has and that decide what its changes are worth. The 16 were all on Annihilator, one won and 15 lost, and they aren't read for the changes.

- **The Commander still leaves its walls.** Two recorded games of t17's version (Zaphod and Gaf). With `com_stay=1` it stayed until about 1,230 s, and then walked over the whole planet to the end, 300 to 900 from the walls and without an Umbrella near it. The base with the walls was still the strongest one, so the AI didn't call it home.
  It was on its way to help: a `BuilderAssist` item has no base of its own, so the test for the base lets the Commander help with whatever is under construction anywhere. On Zaphod it was within 250 of an anti-nuke for 40% of the time after 900 s, with four standing, and met Q-Uber's landed army alone at 2,000 s.
  So anti-nukes in its base can't show what they are worth. `com_stay=2` ends the helping once the walls stand, and `com_power=N` gives it power plants to build there when it has nothing else to do.
- **Umbrellas come before advanced extractors.** In the 16 games on Annihilator Harrow had spent 25 thousand of its 184 on Umbrellas by 900 s, and Q-Uber three of its 186. Advanced extractors were 7 to 16. On the other six maps (23 debug games) it was 20 to 4 for Umbrellas, and 21 to 25 for all extractors, with a third more metal spent in all.

**Harrow's missiles don't get through one anti-nuke** (t18: Gaf with the missiles logged, a draw at 2,771 s with 344 extractors to 169). From 1,440 s on Harrow started about 50 missiles in 30 launchers on three planets, and three hits took 12 to 23 buildings each. Q-Uber had one to three anti-nukes.
A nuclear launcher aims first at places where a Commander is known, and there the anti-nuke stands, which has four interceptors ready and makes one more every 83 s. Two missiles at a time, at other times on each planet, are no wave. At 30 thousand metal each these cost more than a million.

**`com_stay=2` keeps the Commander at home.** Two recorded games of `lb16t`, which is t17's version with `com_stay=2 com_power=40 flag_mark=900`, on Zaphod and Gaf again. After 900 s the Commander was within 250 of an anti-nuke for 85 and 88% of the time (40 and 75% before), and had four Umbrellas within 300 for 90 and 95%.
Zaphod was still lost, at 2,305 s, and Gaf was a draw at 3,000 s. The Commander left its walls once more in the last 100 s on Zaphod, when a missile had taken the economy there: the AI sends an idle Commander to the base with the strongest one.

**Harrow stands still with full stores.** In that game on Zaphod nothing grew from 1,460 to 2,200 s: 40 vehicle factories, 11 advanced ones, and 37 fabbers had no work, with 96 extractors running. A debug game on the same map from the second seat showed the same: from about 1,690 to 1,980 s both stores were above 95% in every check. Every limit had been
reached: 300 land units at home, 120 fighters, six anti-nukes. Engines need a planet that can move, Catalysts a metal one, and launchers waited for 150 extractors. The land that Harrow holds there has 96. So `silo_bank=1` builds launchers from metal that is banked, whatever the number of extractors.

**Where the metal goes** (from the unit counts of whole games: what extractors make, against what is built and what launchers load; metal a second). An anti-nuke loads four interceptors by itself as soon as it stands. That is 20,000 metal on top of its own 15,600, at 60 metal and 4,000 energy a second for 333 s.

| Annihilator, 15 games of fe32 | Harrow makes | builds | loads interceptors | uses | Q-Uber makes | builds | loads missiles | uses |
|---|---|---|---|---|---|---|---|---|
| 900 to 1,200 s | 644 | 515 | 88 | 93% | 735 | 615 | 78 | 94% |
| 1,200 to 1,500 s | 780 | 464 | 127 | 76% | 991 | 783 | 176 | 97% |
| 1,500 to 1,800 s | 962 | 530 | 94 | 66% | 1,226 | 934 | 290 | 100% |

- **The energy store is empty when it matters.** On Annihilator a debug game had it empty from 1,080 to 1,260 s with the metal store full. Plants made 54 thousand energy a second at 1,500 s, and builders, launchers, and radars could draw 104. Q-Uber had 83 for 109. Advanced fabbers build anti-nukes and Catalysts first, so no advanced power plant gets its turn. `pw_first=N` puts it before those while the store is below half.
- **Six anti-nukes are 214 thousand metal** with their interceptors, more than five Catalysts. The next version has fewer by the number of extractors, and one for each launcher that the AI knows of.

**Missiles in one wave don't get through anti-nukes that are loaded and in reach** (bench of 2026-12-30, 20:20 UTC, Pax, one game for each case). All launchers start their missiles together. The defender's buildings and its Commander stand within reach of the anti-nukes, which have four interceptors each:

| Launchers | No anti-nuke | One | Two | Four |
|---|---|---|---|---|
| 2 | Commander dead at 410 s | nothing lost | | nothing lost |
| 4 | dead at 420 s | nothing lost, twice | nothing lost | nothing lost |
| 8 | | dead at 480 s | nothing lost, twice | nothing lost, twice |
| 16 | | dead at 489 s | nothing lost | nothing lost |

So one anti-nuke stops as many missiles as it has interceptors, and two stopped sixteen. In the games whose attacker was logged (four or more launchers) every launcher ordered its next missile at 360 to 430 s, so the first wave had flown.
**For the launchers** this means that they only hurt what no anti-nuke covers, and by the Queller docs the AI doesn't see the difference: its count of anti-nukes at a target is nearly always zero. **For the defence** two at the Commander's base are enough, and more of them only pay where they cover something else. That is what `anti` tests in shb and fe33.

**Four mistakes were in this bench before it gave that answer.** Its first form had said the opposite, that eight missiles get through four anti-nukes, and `lb16w` got its eight launchers partly from that:

1. The enemy's anti-nukes landed on the other side of the planet (the second mistake under "A bench for units").
2. The attacker was a whole Harrow with 20 times the income, whose bombers and landings hit the same base. Now it does nothing but load and launch, and the defender builds nothing, so its Commander stays at home.
3. Two of Legion's advanced radar satellites were put there so that the attacker sees the base. They carry a weapon, 90 damage a second against the ground within 150, and shot the anti-nukes and the Commander. The base game's satellite has none.
4. The defender's power plants stood 350 from its home, out of the anti-nukes' reach, and the missiles went there.

What stands from the first form: launchers that start together are ready together, if no fabber helps any of them (`silo_help=0`), and with `salvo=8` no launcher starts a missile before eight stand on that planet.

**What a lead is worth.** The 13 whole games of `lb16t` and `lb16u` (the same with `pw_first=20`) from the first seat, to 1,900 s: in six Harrow makes 1.5 to 3 times the metal at 1,500 s, and only one of these was won by 1,900 s. Four of the others hold 8 to 12 launchers that fire one by one, and one has four engines. In two Q-Uber leads as clearly, and five are about even.
The same map goes either way: on Pax 525 metal a second against 280 at 900 s in one game, and 336 against 658 in the other. In the recordings the side that has 50 land units on the planet in between by 600 s keeps it. So there are two questions: who wins that planet, which the next screen is about, and how a lead ends the game.

**Series sep3: eight changes to the first 17 minutes on separate starts** (2026-12-30; `lb16w`, the version with waves, as the base; the seven maps, 16 versions, 112 games to 1,020 s). None of them reaches 1.5 standard errors in the lead, so none goes in:

| Change | Settings | Lead | Own income | Land army against Q-Uber's |
|---|---|---|---|---|
| Umbrellas at the walls later | `fort_mex=36` | +1.1 | +1.9 | +0.5 |
| Advanced extractors first | `deep_first=5` | +0.3 | +0.6 | +0.4 |
| Advanced factory earlier | `adv_up=60 quiet_adv=20` | -0.6 | -0.6 | -1.8 |
| A larger guard at home | `rest_army=40 rest_mex=1.5` | +0.5 | +0.6 | +2.0 |
| Crossing in larger groups, sooner | `cross=5 cross_min=2 cross_go=10 cross_keep=1.0` | +1.2 | +1.5 | +0.8 |
| Launch pad sooner | `pad_soon=4 pad_sf=1` | 0 | -0.5 | -1.3 |
| Fewer fabbers in a quiet home | `quiet_fab=24` | -0.6 | -0.3 | +1.6 |
| Tank fabbers on the transports, not air fabbers | `ferry_air=0 ferry_land=0` | +0.1 | +1.1 | +0.7 |

(In standard errors.) So the early game on separate starts is even against Q-Uber, and none of these eight moves it by much. What decides is the end.

**Waves in whole games: they spend the metal, and engines win** (14 games of `lb16w`, the seven maps from both seats, a draw at 2,700 s): 3 won, 5 lost, 6 drawn, 43%.

- **Most of the metal goes into launchers and, it seems, missiles.** The samples count units, and a missile isn't one. If every launcher that stands loads, Harrow uses all it makes from 1,200 s on (before, 60 to 80%). That is an upper limit: with `salvo=8` launchers wait empty until eight stand.
- **The missiles don't pay.** In the six draws Harrow holds 8 to 18 launchers for 600 to 1,200 s. In four of them one wave gets through and takes 40 to 95 thousand of buildings, for about 240 thousand in missiles. No Commander died.
- **Launchers that stand together die together.** Q-Uber's single missiles took three to six of them at once, eight times.
- **All three wins came with two or three planet engines** (Demon's Den 1,318 s, Monday Night 1,473 s, Piratical 1,769 s), 80 to 120 thousand metal, and no launcher. No game with a launcher was won. Four of the five losses were the two on Zaphod, where Q-Uber had the larger army on the planet in between, and the two on Annihilator, where Q-Uber had its fifth Catalyst first.

**Shared starts have the same gap, and count more.** Of the 20 Orbital games of a counted series four have separate starts. In the 128 games of series fl13 on `space`, where both armies start on one planet, Legion won 74, lost 39, and drew 15 at 3,600 s:

- **Most of the draws are won games that nobody ends.** In 12 of the 15 Harrow has more than 55% of the extractor income at 2,400 s, and in nine of them more than 65%. In eight of the 15 Q-Uber founds five bases or fewer on the home planet in the last 1,200 s: it lives on a moon, with 200 to 900 thousand metal of land units. In the other seven it goes on landing there.
- **Harrow stands still there too.** In the games that last, it spends 74% of its metal at 1,800 s, 45% at 2,500 s, and 23% at 3,200 s.
- **Five of the eight maps have a planet that one or two engines can move** (Basilica, EVAK, EVAK-TWO, Experiencia, and Roc), and on EVAK the home is a metal planet, for Catalysts. The walls that allow either aren't built on a shared start, by design (`flag_mark`).

So `flag_won=N` builds the walls after all, once the enemy has been driven off the home planet.

- **It can't add much more than 5 points.** That is what fl13 would gain if every draw with a clear lead were won.
- **The larger part of the losses is decided early.** With less than 45% of the extractor income at 900 s Legion won 3, lost 30, and drew 3 of these games.

**One fort became three** (recorded game of `lb16w` on Piratical, 2026-12-30). Harrow had 24 Umbrellas at 750 s, 41 at 900 s, and 49 at 1,050 s, with a limit of 14. Its three walls stood up to 207 apart, because each was built beside the Commander wherever it was then. So three bases had a wall in them, and each got a fort of its own: Umbrellas, towers, and anti-nukes.
In the 14 whole games of `lb16w` it had 9 to 32 Umbrellas at 900 s, a mean of 23, and Q-Uber 5. In the 112 games of sep3 Umbrellas took 17 of 182 thousand metal by 900 s, against 4 of 177. Every version since t9 has this fault, so the results of `fort_umb`, `fort_anti`, and `fort_match` up to here are worth little. Now the other walls stand within 25 of the first, and the whole planet has a limit of 1.5 times the fort's.

**The army stays at home while the planet in between is lost** (the same game). Harrow had an extractor and a teleporter on Port Royal at 454 s, before Q-Uber's teleporter (487 s), and 18 to 29 land units at home until 571 s. None of them ever went there. Q-Uber sent 34 at 571 s, and had 86 extractors there at 1,290 s.
The rule for crossing asks for 1.5 land units for each extractor at home (`cross_keep`), so for 51 there. A quiet home stops at 5 factories and at 0.6 land units for each extractor when no teleporter stands elsewhere, so it doesn't get there. `cross_off=N` sends groups of N as soon as they stand in the pool, where the walls stand and no enemy army of 8 is near.

**The first 16 games with `flag_won`** (`lb16x`, the eight maps of `space` from both seats, to 3,600 s): 10 won, 6 lost, none drawn. There is no control, so this says little about the score. What it shows:

- The walls came at 723 and 782 s on EVAK and at 931 and 1,231 s on Scarred Sands, by `AloneOnPlanet`, with Q-Uber still landing there. Both games on Scarred Sands were lost from a lead of 38 to 27 and 44 to 31 extractors: a home with walls builds fewer land units, and 36 Umbrellas.
- So where the storage stands, `AloneOnPlanet` no longer counts, and `flag_won` asks for 80 extractors in all and an enemy army of less than 0.35 of ours. In fl13 the games that Legion won ended with a median of 53 extractors, and the draws had 92 at 1,500 s.

**Series sep4: the first 17 minutes again, with the walls in one place** (2026-12-30; base `lb16w` with `flag_won=80`, the seven maps with separate starts, 16 versions, 112 games to 1,020 s, no game decided). Again none of the eight reaches 1.5 standard errors in the lead, so none goes in:

| Change | Settings | Lead | sep3 | Both |
|---|---|---|---|---|
| The home army leaves in groups of eight | `cross_off=8` | +1.4 | | |
| Fewer fighters in orbit | `sky=12` | +0.9 | | |
| One radar less | `radar_mex=99` | +0.7 | | |
| Umbrellas at the walls later | `fort_mex=36` | +0.5 | +1.1 | +1.1 |
| A larger guard at home | `rest_army=40 rest_mex=1.5` | +0.3 | +0.5 | +0.6 |
| Fewer Umbrellas at the walls | `fort_umb=6` | +0.1 | | |
| Ten factories in a quiet home, not five | `rest_fac=10` | +0.1 | | |
| Advanced extractors first | `deep_first=5` | -0.8 | +0.3 | -0.4 |

(In standard errors.) In the 112 games Harrow has 0.96 times Q-Uber's extractor income at 1,000 s and 1.5 times its land army. So the first 17 minutes are even, 224 games have found nothing that changes it, and no more series are played on them. What is left are whole games.

**Where the metal goes in whole games** (the 14 of `lb16w`, metal a second; missiles as if every launcher that stands loads):

| | Harrow makes | builds | interceptors | missiles | Q-Uber makes | builds | missiles |
|---|---|---|---|---|---|---|---|
| 900 to 1,100 s | 658 | 599 | 21 | 0 | 734 | 639 | 70 |
| 1,300 to 1,500 s | 1,228 | 1,056 | 150 | 267 | 1,114 | 940 | 170 |
| 1,900 to 2,100 s | 1,870 | 912 | 72 | 894 | 1,637 | 1,254 | 478 |
| 2,300 to 2,500 s | 2,078 | 1,081 | 101 | 846 | 1,653 | 1,254 | 604 |

From 1,300 s on Harrow makes more, and from 1,500 s on it builds less than Q-Uber, because up to half of its metal goes into missiles that won none of these games.

**An engine moon in detail** (`lb16za` on Piratical, recorded in the client on 2026-12-30). The transport lands on Clew at 341 s. The advanced air factory is begun at 429 s and has made the first advanced fabber by 615 s, and then one every 85 s, though its own arm needs 48 s for one. The three engines are begun at 847, 1,093, and 1,215 s.
From 850 to 1,050 s about 200 of Harrow's 530 metal a second went into the first engine, and in the same time it began an anti-nuke at home, which takes 35,600 with its interceptors: nearly an engine. So a planet engine is slow because it has to share.

**Harrow holds the planet in between and doesn't get to the enemy** (`lb16za` on Demon's Den, the same day). At 1,297 s it had 350 land units there against Q-Uber's 34, and 34 extractors against 8. No engine was begun on Hell Raiser, where nine fabbers stood without work from 760 s on.

- **An enemy transport shuts a small moon.** One of Q-Uber's hung there from before 457 s to the end, close to the ground. Once Harrow's own base had grown towards it the base was on alert, and then the AI gives its ordinary fabbers nothing to build. In 24 recordings an enemy unit is in orbit over Harrow's other planets for 40 to 100% of the time.
  On the small moons Harrow's fabbers have no work for 82 to 100% of that time, and on larger planets for about half of it, the same with and without an enemy above. Umbrellas at 345 and more from the transport didn't shoot it down, and orbital fighters reach only 200.
- **The land units were too few before that.** Of `OtherPlanetCanReceiveLandUnitAssistance` nearly every check failed in the logged games, because Harrow's own threat on the other planet outweighs what it has seen of the enemy there. So `cross_off` sends little.

**New settings.** All are off by default:

- `rest_out=1`: only the planet of the Commander rests (`quiet`). On the other planets land units and factories have no cap, as the enemy's whole army comes to the one in between.
- `sky_go=N`: orbital fighters go to a planet that asks for them, N at a time, while as many stay. Without it 40 to 57 of them stood idle at home. On Demon's Den Harrow lost 71 with it, and Q-Uber 72.
- `halley_hands=N`: so many basic fabbers where the engines go. One spends 10 to 13 metal a second for 150 to 225, an advanced one 50 to 70 for 2,000 to 2,400.

**Series shb and fe33: whole games on both kinds of start, written before their first game** (2026-12-30). Legion against Q-Uber, 16 versions each, a draw at 45 minutes. The base of both is `lb17`: `lb16w` with `flag_won=80`.

| shb: `space`, shared starts, 128 games | fe33: the seven maps with separate starts, 112 games |
|---|---|
| `quiet`: `quiet=0` | `silo`: `silo=0` |
| `ferry`: `ferry_air=0 ferry_land=0` | `anti`: `guard_all=150` |
| `riot`: `works2=bot guns2=4 hold2=0` | `early`: `halley=28 halley_works=14 cata=35 cata_deep=4` |
| `silo`: `silo=0` | `hands`: `halley_hands=14` |
| `anti`: `guard_all=150` | `out`: `rest_out=1` |
| `won`: `flag_won=0` | `riot`: as in shb |
| `early`: as in fe33 | `off`: `cross_off=8` |
| `laser`: `lasers=40 yard_max=6 yard_fab=3` | `army`: `rest_army=40 rest_mex=1.5 rest_fac=10` |

- shb takes `lb17` apart: five of its changes are what `lb17` has and `lb15` hasn't, turned back one by one. In fl12 and fl13 the games with `lb15`'s two changes stood at 77% (64 games, chosen afterwards), and that is the mark to hold.
- The score decides, the lead is reported. 1.5 standard errors or more above zero: in. Between 0.5 and 1.5: played again from the other seats and read together. Below: out.
- `riot` builds the advanced bot factory for Riot Bots. On the bench Shanks with Riot Bots kept 0.49 to 0.59 more of their metal than an equal army of Q-Uber's kind (0.20 to 0.48 when it was repeated), and Shanks with assault bots, which is what Harrow has, 0.18 at best. In 114 games of fl13 Harrow had no advanced fighter by 900 s.
  Series fl1 tried it on Land (+6% ±9) and Hybrid maps (-16% ±12), with fewer advanced fabbers and an earlier factory.
- `silo`, `anti`, `riot`, and `early` are in both. They are read with the weights of the gate, 36 games with shared starts and 28 with separate ones.

**shb** (128 games, none void, 2026-12-30): **52%** (67 of 128), far below the mark of 77%, and below fl13's 64% on the same maps.

| Change | Score, ±8% | Lead, in standard errors | By the rule |
|---|---|---|---|
| `won`: `flag_won=0` | +14% | +2.5 | in |
| `laser`: `lasers=40 yard_max=6 yard_fab=3` | +9% | +1.7 | played again from the other seats |
| `ferry`: `ferry_air=0 ferry_land=0` | +3% | +0.9 | out |
| `riot` | +2% | -0.2 | out |
| `quiet=0` | 0% | 0.0 | out |
| `anti`: `guard_all=150` | -2% | 0.0 | out |
| `early` | -8% | -0.4 | out |
| `silo=0` | -9% | -2.0 | out: the launchers stay |

- Two of these are larger than what the settings can do. Launchers need 90 extractors, and yet the games without them have a third less income at 900 to 1,500 s. `flag_won` changes one entry, for the walls: they stood in 18 of 64 games with it and in 27 of 64 without. So part of both figures is luck.
- **What costs the points wasn't among the eight changes.** Against fl13, on the same maps, all versions of shb open worse: 10.4 land fighters against 15.9 at 300 s and 30 against 41 at 600 s, and 22.6 extractors against 25.3 at 600 s. No change of shb moves these figures by more than one and a half standard errors.
- **It's the land scouts.** `eyes_land=2`, in the settings since the versions for separate starts, keeps two scout bots alive, and the bot factory builds them before its fighters. They die and are built again: 2.7 of them by 200 s and 9.9 by 600 s, 1,490 metal, with 4.6 assault bots fewer at 200 s and 12.5 fewer at 600 s. The storage that marks a shared start is another 500 metal at 273 s (median).
  By 600 s Harrow has spent 53.7 thousand metal against 57.2 in fl13.

**The mark tells the two kinds of start apart.** With `flag_mark=900` a storage goes up where the enemy's Commander or its economy is seen on Harrow's own first planet. It stood in 128 of the 128 games with shared starts, at 273 s in the median and by 633 s at the latest, and in 2 of 238 games with separate ones (sep3, sep4, and the whole games of `lb16w`).

**So the reading of fe33 changes** (written on 2026-12-30 while its first games ran, before a look at any result): each kind of start can have its own settings, by a test for the mark. The ones for shared starts come from shb and what follows it, and the ones for separate starts from fe33. `silo`, `anti`, `riot`, and `early` are no longer read with the weights of the gate.
A setting that acts before the mark can stand has to be the same for both, or wait. fe33 runs with the land scouts in all of its versions, so its changes can be compared, but its score isn't the next version's.

**The generator can do this now.** `legion.near.lasers=40` is a setting for games in which the enemy starts on the same planet. The faction's entries are built twice, those that are alike stay single, and the others ask whether the mark stands. The platoons are the same for both.
As a check, `lb17` was built with every setting of `lb15` behind `near`. Without the tests for the mark, the marked side has the 347 entries of `lb15` and the other side the 432 of `lb17`, each of them alike.
Two more settings let things wait that cost the opening: `eyes_land_mex` for the land scouts and `mark_mex` for the mark, both by the number of extractors.

**The version `lb18a`** is `lb17` with `eyes_land_mex=14 mark_mex=12 near.eyes_land=0 near.flag_won=0`. Its opening is back: in 16 games of 640 s on `space` it has spent 57.3 thousand metal by 600 s, 15.8 of them on land fighters (fl13: 57.2 and 16.2, shb: 53.7 and 13.0).

**Series sc1: whole games on shared starts, written before its first game** (2026-12-30). `lb18a` against Q-Uber, `space`, 16 versions, 128 games, a draw at 45 minutes. Its eight changes only count once the mark stands (`legion.near.`):

| Change | Settings | Why |
|---|---|---|
| `laser` | `lasers=40 yard_max=6 yard_fab=3` | shb asked for a second look |
| `guard` | `anti_pri=904 anti_all=45 guard_all=45 anti_step=0 anti_n=2 anti_field=0` | the anti-nukes of `lb15` |
| `power` | `pw_first=0` | the advanced power of `lb15` |
| `bank` | `bank=0.15 bank_n=2` | Legion leaves 20 to 49% of its metal unused from 1,200 s on |
| `riot` | `works2=bot guns2=4 hold2=0` | nothing in shb, but the advanced factory comes late, so it's here together with `adv` |
| `adv` | `adv_all=18` | nothing in fl10, with tanks |
| `sting` | `sting=8` | `sting=4` was the best change of fl10 |
| `core` | `core=0.25` | above zero in fl10 and nothing in fl11 |

It's read as shb was: the score decides and the lead is reported; 1.5 standard errors or more above zero goes in, 0.5 to 1.5 is played again and read together, and anything below stays out. `laser` is read together with shb, 256 games. `riot` and `adv` go in together or not at all if only the games with both are better.

**fe33** (112 games on separate starts, ten void ones played again, read on 2026-12-31): **41%**, 29 won, 50 lost, 33 drawn. The gate asks for 50% here.

| Change | Score, ±7.5% | In standard errors | By the rule |
|---|---|---|---|
| `out`: `rest_out=1` | +11.6% | +1.56 | in |
| `hands`: `halley_hands=14` | +8.0% | +1.07 | played again |
| `early` | +4.5% | +0.59 | played again |
| `army` | +4.5% | +0.59 | played again |
| `off`: `cross_off=8` | +0.9% | +0.12 | out |
| `riot` | -0.9% | -0.12 | out |
| `anti`: `guard_all=150` | -6.3% | -0.83 | out |
| `silo`: `silo=0` | -11.6% | -1.56 | out: the launchers stay |

`out` is just over the line, and it's the best of eight. So the next series has it in all of its versions, and the next version answers for it.

- **What ends these games is a planet at full thrust.** On the five maps with a moon that can be moved Harrow got there in 22 of 80 games: 17 won, 2 drawn, 3 lost. The other 58: 10 won, 18 drawn, 30 lost. The three losses are planets that hit Harrow's own home (gap G52).
- **Few games get that far.** Of 16 games a map, with one engine and with all of them: Pax 10 and 9, Monday Night 8 and 6, Piratical 7 and 4, Zaphod 6 and 3, Demon's Den 1 and 0.
- **On Annihilator, where Catalysts move the homes, it's a race that Harrow loses**: it had a Catalyst in 14 of 16 games and all five in one. It won 2, drew 2, and lost 12.

**Why so few engines** (probe games with `probe=3`, which logs why a base on another planet takes no builds, and a bench where 18 advanced fabbers are put down on the moon; 2026-12-31):

- **Hell Raiser has no room for them where the AI lands.** Harrow's base there was in order the whole game, and advanced fabbers asked for an engine thousands of times from 900 s on. No clearance from 0 to 8 had a site. Of twelve places on that moon five have room at the usual clearances, all on the side away from the landing, and in six recordings the base was always on the near side.
  Even at a good place the bench got one engine in 260 s and never a second, and the moon needs three. So no setting brings Demon's Den its engines, and the way there isn't worth its metal.
  This corrects what was written above: the fabbers on Hell Raiser stood idle for want of room. The enemy's transport explains the other seat, where the base was on alert from 700 s on.
- **A negative clearance doesn't help.** The test for room passes at -25 to -35, and nothing was built in 240 s, not even at places that have room.
- **Clew has room at every clearance. There it's a lone fabber.** The first one to land begins the advanced air factory, 4,800 metal, at 10 metal a second. When it dies the next one begins again: at 400, 1,100, 1,300, and 1,400 s in one game.

**The new settings for this** (all off by default): `halley_first=N` puts a basic factory on that planet first, and the advanced one waits for N basic fabbers and for a site that an engine fits on. `doom_help=N` is the fewest helpers for engines and Catalysts (4 so far). `doom_lend=1` lets fabbers help there at any energy level.
`halley_air=N` (fighters over the moon) and `doom_fits=N` (more clearances) answer causes that the logs don't show, so they stay off.

**Annihilator: full stores and slow Catalysts** (two debug games with `doom_help=16 doom_lend=1`, both lost). In one of them metal and energy were at 95% or more from 1,000 to 1,600 s, and still a Catalyst (40,000 metal) took 210 to 270 s. Q-Uber's took 120 to 270 s. So hands are the limit, and the two settings didn't bring them.

**What fe33 says about full thrust** (its 64 games on Pax, Monday Night, Zaphod, and Piratical, read afterwards, on 2026-12-31). A planet had all of its engines by 1,500 s in 25% of them. In standard errors:

- `rest_out=1`: +19 points (+1.8), and the first advanced air fabber, the one that builds engines, comes 200 s earlier (+3.5). So the rule for a quiet home had kept the factories on the other planets idle, those for fabbers too.
- `silo=0`: +25 points (+2.5). A launcher with its missile takes 44,400 metal, more than an engine, and it's begun just before them. Over all seven maps the launchers were worth their metal. So they shouldn't go, but wait where a crew for engines is at work: `silo_wait=N` holds them back while N advanced air fabbers live.
- `halley=28 halley_works=14` with the earlier Catalysts: -12 points (-1.2).

**Series ch1: the way to the engines, a screen, written before its first game** (2026-12-31). Legion against Q-Uber on the four maps with separate starts whose moon has room for its engines (Pax, Monday Night, Zaphod, Piratical), every combination of four changes, 64 games, ended at 1,500 s. The base is `lb18a` with `rest_out=1`.

| Change | Settings | Why |
|---|---|---|
| `early` | `halley=28 halley_works=14` | the engines and the works for their crew are asked for from fewer extractors on |
| `hands` | `halley_hands=14 halley_first=4` | a basic factory first, and the advanced one waits for four basic fabbers |
| `push` | `doom_push=8 doom_help=8 doom_lend=1` | those fabbers help the works and the engines at any energy level |
| `wait` | `silo_wait=2` | the launchers' metal goes into the engines |

- **What is read first:** in how many games a planet has all of its engines by 1,500 s. Then the engines that stand at 1,500 s, over those that the planet needs.
- **What goes into the next version:** a change that is 1.5 standard errors or more above zero in the first or the second of these, and not more than one below zero in the lead (standing metal at 1,300 and 1,500 s, engines and Catalysts left out). If only two changes together do it, both go in.
- A screen decides nothing about the score. The version with its changes plays whole games against Q-Uber before the gate, and there the score decides.

**What a recording of Annihilator adds** (two games of `lb18a` with `rest_out=1 doom_help=16 doom_lend=1`, 2026-12-31, one drawn and one lost). Both sides began their first Catalyst at 1,090 to 1,100 s in the second game, and Harrow began its third sooner than Q-Uber (1,414 and 1,536 s). Q-Uber had its fifth at 1,789 s.

- **Harrow's crew walks.** The five sites lie round the whole planet. The advanced fabbers that Harrow makes for the Catalysts are tank fabbers, which cover about 10 a second, and in the second game they were under way or standing in 726 of 1,016 readings. The two or three that fly, at 30 a second, were at work in nearly all of theirs.
- **So the crew should fly:** `cata_air=N` makes N advanced air fabbers for the Catalysts, and an advanced air factory for them, both from `cata_works` extractors on. Ten of them add 600 metal a second, half of what Harrow earns at 1,200 s.
- In the 16 games of fe33 on this map Harrow had 0 to 3 advanced fabbers that fly at 1,200 s, and 6 to 12 others.

**Series cw1: the air crew, a screen, written before its first game** (2026-12-31). Annihilator only, whole games against Q-Uber, undecided at 2,400 s, every combination of three changes, four games each, 32 in all. The base is `lb18a` with `rest_out=1`.

| Change | Settings |
|---|---|
| `air` | `cata_air=10 cata_works=36` |
| `early` | `cata=36 cata_deep=4`, from 50 and 10 |
| `push` | `doom_push=8 doom_help=8 doom_lend=1`, as in ch1 |

- **What is read first:** the Catalysts that stand at 1,500 s, and the time of the fifth.
- **What goes into the next version:** a change that is 1.5 standard errors or more above zero in one of these two, and not more than one below zero in the score. One map can't say more. The version then plays whole games on all the maps with separate starts.

**Reading of cw1** (32 games, 2026-12-31): 1.5 Catalysts stood at 1,500 s on average, the fifth was seen in 4 games, and the score is 31%.

| Change | Catalysts at 1,500 s | Time of the fifth | Score | In? |
|---|---|---|---|---|
| `air` | +1.62 (+4.0) | -204 s (-2.2) | +38 points (+2.7) | yes |
| `push` | +0.75 (+1.6) | -122 s (-1.3) | +12 (+0.8) | yes, by its Catalysts |
| `early` | -0.62 (-1.3) | +92 s (+0.9) | -31 (-2.1) | no |

A fifth that wasn't seen counts as 2,400 s. `air` and `push` without `early` won 6 of 8 games, and Harrow won 2 of 16 on this map in series fe33. Beginning sooner takes the metal from the army: Harrow lost 7 of the 8 games with `early` alone or with `push`. So `cata_air=10`, `cata_works=36`, `doom_push=8`, `doom_help=8`, and `doom_lend=1` go into the next version, and `cata=50` and `cata_deep=10` stay.

**Teleporters on the enemy's home** (33 to 35 recorded games with separate starts, several versions, read 2026-12-31). Armies of 100 land units and more came through a teleporter onto Harrow's home in 13 of 33 games, and Harrow lost 8 of these and won 1. These are 8 of its 11 recorded losses. So the question was why Harrow's own army seldom gets through.

- Economies are no reason: extractors bring 287, 521, 826, and 1,134 metal a second at 600, 900, 1,200, and 1,500 s for Harrow, and 273, 535, 819, and 1,099 for Q-Uber.
- In a game Q-Uber begins 9.8 teleporters on Harrow's home and Harrow 5.1 on Q-Uber's. Half of them live 10 to 12 s, on both sides. 52 of Q-Uber's 344 and 12 of Harrow's 180 stood for 60 s or more.
- One that stands for two minutes brings an army: 20 units or more in 4 of 4 cases for Harrow and in 15 of 27 for Q-Uber. One that lives less than 30 s brings none. In one game 207 units came through in 43 s.
- Both sides have as many bombers at home (Harrow 9, 20, and 29 at 600, 1,000, and 1,500 s, Q-Uber 12, 24, and 29) and as many scouts.

**How long a finished one stands** (bench: a version against itself, from 520 s on a finished enemy teleporter every 40 s on each home, at 25 places apart from each other):

| Home defended by | Teleporters | Stood 60 s or more |
|---|---|---|
| `lb18a` with `rest_out=1` | 128 | 48% |
| and `eyes=4` | 139 | 50% |
| and `eyes=12` | 65 | 54% |
| and `radar_mex=99` | 106 | 53% |
| and both `eyes=4` and `radar_mex=99` | 116 | 48% |
| and three advanced radars | 65 | 49% |
| and `sting=8 sting_n=6` | 71 | 51% |

Scouts, radar, and larger groups of bombers change nothing. The number of bombers does: half of the teleporters live 107 s against fewer than 8 bombers, 75 s against 8 to 12, 52 s against 12 to 16, 42 s against 16 to 24, and 31 s against more.

**Who builds it decides whether it's ever finished.** A teleporter costs 1,000 metal, and what works on it is shot at from the first seconds. Metal put in by the builders' orders, 14 recordings, both sides (Harrow finished 21 of 84, Q-Uber 25 of 159):

| Builder | Metal a second | Seconds for one | Begun | Finished |
|---|---|---|---|---|
| Basic vehicle fabber | 13 | 77 | 33 | 4 |
| Basic bot fabber | 9 | 111 | 19 | 0 |
| Basic air fabber | 10 | 100 | 84 | 5 |
| Orbital fabber | 45 | 22 | 79 | 30 |
| Advanced fabber | 50 to 70 | 14 to 20 | 11 | 7 |

Harrow sends basic fabbers by transport: 18.7 transports a game by 1,500 s in series fe33, and 0.6 orbital fabbers.

**A landed fabber often begins a factory first.** The AI works out where a basic factory fits before anything else, so on a new base `Opening Works` passes while the teleporter still has no room. Of Harrow's ground fabbers on the enemy's home 13, 21, 20, and 36% began a factory first in four sets of recordings, and they live 21 to 32 s there. A transport that flies over a planet founds a new base there about once a second, 15 to 25 in one landing.

Two settings come from this, both off by default:

- `gate_ahead=1`: where neither the Commander nor a teleporter of Harrow's is, basic factories wait for the teleporter.
- `gate_crew=N`: so many orbital fabbers, from `gate_crew_mex` extractors on, that go one at a time to a planet without a base of Harrow's, the enemy's home too, and raise a teleporter there. Transports for such a planet let them go first.

**The army stands far from its own teleporter** (32 recordings, at 700 to 2,500 s, the median unit of the army at home). It waits about 100 from a land factory on both sides, and 204, 244, 331, 384, and 496 from the only teleporter there at 400, 800, 1,200, 1,600, and 2,000 s. Q-Uber's stands 236 to 401 away. A teleporter on the enemy's home stands for another 10 s at the median once it's finished, and the army needs 20 to 40 s to come. Where half of the army stood within 130 of its teleporter, the first units crossed after 10, 15, 21, and 26 s in four cases, and in two the other end was gone first. An army takes the nearest teleporter, so more of them at home bring it closer:

- `gate_homes=N`: up to so many teleporters on a home planet without the enemy, from `gate_homes_mex` extractors on, one in each base with land factories and 200 from the next.

**No teleporter is begun where an Umbrella reaches.** Of 266 teleporters that both sides began on the other's home, 248 were more than 350 from the nearest Umbrella, the reach of one, 7 were nearer, and 11 came before there was any (14 recordings). The Queller documentation says why: neither a transport nor an orbital fabber lands within a base radius of a known weapon against orbit. Harrow has 13 Umbrellas at home at 1,200 s, all of them around the Commander, and these reach over 28% of the planet. Q-Uber has 5.6, and they reach over 41%.

What the same number would cover when each stands beside an extractor or a power plant and 200 from the next (the 14 recordings, home planets with a radius of 500):

| Umbrellas | At 700 s | At 900 s | At 1,200 s |
|---|---|---|---|
| 4 | 42% | 46% | 42% |
| 8 | 67% | 68% | 69% |
| 12 | 76% | 81% | 83% |
| 16 | 77% | 85% | 89% |

- `umb_wide=N`: Umbrellas over the whole home planet until N stand there in all, those around the Commander included. They come from `umb_wide_mex` extractors on, one in each base and 200 from the next.

The first version had two faults that recorded games showed. It counted 14 in all, and the rules for the Commander, the works, and the forts had used up that number, so 28 stood in groups and covered 41% of the planet. And three were begun at the same moment, which then stood side by side, as the game doesn't count a building that is ordered but not begun when it measures the distance to the next. Now N is 45, and one is begun at a time with two to four helpers.

On Pax this still left half of the planet open (45 Umbrellas at 1,500 s, 51%), as 26 of them stood in five groups: the fort's 14 and the 16 that a rich home builds around the Commander. So with `umb_wide` the second kind is left out.

**Reading of ch1** (64 games, 2026-12-31): nothing goes in by its rule. A planet had all of its engines by 1,500 s in 7 games, and 0.15 of the needed engines stood on average.

| Change | All engines by 1,500 s | Engines over those needed | Lead | Score |
|---|---|---|---|---|
| `early` | +3 points (+0.4) | +0.07 (+0.9) | +0.23 (+1.6) | +11 points (+2.4) |
| `hands` | +3 (+0.4) | -0.04 (-0.5) | +0.18 (+1.2) | +8 (+1.7) |
| `push` | -3 (-0.4) | -0.06 (-0.8) | 0.00 | +5 (+1.0) |
| `wait` | -9 (-1.2) | -0.09 (-1.2) | +0.17 (+1.2) | +2 (+0.3) |
| `early` and `hands` together | +10 (+1.0) | +0.06 (+0.5) | +0.49 (+2.8) | +14 (+2.5) |

`early` and `hands` were due again after series fe33, and the score and the lead of this screen are a second reason to play them. They go into the next series of whole games as one change.

**On the planets in between** (12 recorded games on Zaphod, Monday Night, Pax, Piratical, and Demon's Den): the one who holds a moon at 900 s holds it to the end in nearly every game, and the other side goes on beginning teleporters there. An Umbrella reaches over most of a moon with a radius of 250 to 300. At 600 s only two of these planets had any.

- `umb_moon=N`: so many Umbrellas on a planet where neither side lives, once a teleporter stands there.

**Orbital fabbers don't do it either** (four recorded games with `gate_crew=2`, two maps, and four games with a log, 2026-12-31). The log says that the order for the teleporter passes at once where the fabber arrives. But it arrives on the near side of the planet, flies at a speed of 20 for up to 100 s to the place it was given, and is shot by fighters in orbit on the way, 210 away at the median. Eight arrived in two games, and six of them began nothing. One planet takes one trip at a time, so a fabber that can't finish holds up the next. An advanced fabber from a transport needs 14 to 20 s for a teleporter:

- `ferry_adv=N`: where the enemy lives on another planet, transports take only advanced fabbers as soon as N of them stand at home. Until then the basic ones go. Harrow has none of them at 600 s, 4 to 9 at 900 s, and 6 to 22 at 1,200 s, but on Gaf the first come at 1,050 s.
- `ferry_adv_mex=M`: these trips from M extractors on, before the planet's own works are done. Without it they waited for the extractors that `ferry` asks for.
- `gate_camp=N`: a second and third teleporter at home, within 50 of half of an army of N, and 100 from the next one. An idle army waits 100 from a land factory and 200 to 500 from the only teleporter, and has to walk that far while the teleporter on the other side is under fire.

**Recordings of the four changes together** (versions `tg5`, `tg8`, and `tg11`, six games in the client, up to 1,900 s, 2026-12-31). A trip means a fabber that arrives on Harrow's home, and a gate means a teleporter that Q-Uber begins there:

| Version | Map | Umbrellas aimed at | Trips | Gates | What came of it |
|---|---|---|---|---|---|
| `tg5` | Gaf | 45 | 10 | 3 | undecided |
| `tg5` | Pax | 45 | 17 | 7 | lost, one gate stood for 438 s |
| `tg8` | Pax | 45 | 3 | 24 | undecided, one air fabber began them all |
| `tg8` | Piratical | 45 | 13 | 0 | undecided |
| `tg11` | Pax | 34 | 14 | 14 | undecided, one gate stood for 369 s and 183 units came through |
| `tg11` | Piratical | 34 | 17 | 4 | undecided |

- `umb_wide` is dropped. Harrow's home saw about 9 gates a game, against 9.8 in the recordings without it, and 34 to 47 Umbrellas covered 46 to 51% of the planet, 71% once. It costs 34 to 47 thousand metal.
- `ferry_adv` does what it's for. Two advanced fabbers arrived. Their teleporters were finished 11 and 19 s later and stood for 43 and 161 s, and through the second one 144 units crossed. But Harrow went on sending basic fabbers too, from moons and on its trips to safe planets, and one planet takes one trip at a time. So with `ferry_adv` every kind of trip now waits for the advanced ones, once N of them stand on any planet. (Since 2026-12-31 the basic ones go on from home until N stand there, and everywhere below `ferry_adv_mex` extractors. The home also builds up to `ferry` transports of its own, however many stand elsewhere.)
- With `gate_camp` a quarter of the home army stands within 160 of a teleporter, against 235 to 367 before.
- `quiet_bombs=30` (14 before) is due for whole games. One reading spoke against it: `quiet_bombs=28` had -1.9% for the base game. In the recordings a gate on a home with fewer than 8 bombers stood for 107 s at the median, and with more than 24 for 31 s.

**Recordings of `tg12` and `tg14`** (2026-12-31, up to 1,900 s). `tg12` has all of the above but `umb_wide`. `tg14` also has `orb_lead=2 orb_mine=6 sting=8 moon_bombs=8 ferry_land=0`.

| Version | Map | Result | What came of it |
|---|---|---|---|
| `tg12` | Pax | won, 1,876 s | five Catalysts on the metal planet |
| `tg12` | Piratical | lost, 1,760 s | transports shut both free planets, see below |
| `tg12` | Gaf | undecided | |
| `tg14` | Zaphod | lost, 1,702 s | one air fabber of Q-Uber's began 18 teleporters on Harrow's home, and 188 units came through one of them |
| `tg14` | Zaphod, other seat | undecided at 1,904 s | 94 extractors against 74, one of two engines nearly done |
| `tg14` | Monday Night | lost, 1,646 s | 47 extractors at 938 s against 103: Harrow's landings on all three free planets began with an advanced factory |
| `tg14` | Piratical | lost, 1,041 s | a missile from a launcher begun at 703 s. Harrow's first anti-nuke was begun at 893 s |

Five things to change came out of these games:

- **An advanced factory was the first building on a new planet,** in 11 landings of 149 recorded games. It's the works for engines or Catalysts: the room for a factory is known sooner than the room for a teleporter. A lone air fabber needs eight minutes for it. On Monday Night one of them worked on it from 500 to 1,050 s, beside four free metal spots. With `gate_ahead=1` these works now wait for a finished teleporter too.
- **A lone air fabber goes on for as long as it lives.** In 26 recorded games Q-Uber's air fabbers came to Harrow's home 25 times. Half of them lived 108 s or less. The 11 that lived over 150 s began 119 of the 187 teleporters that Q-Uber began there. Harrow had two or three fighters at home. Its own air fabbers live 26 s on Q-Uber's home. `quiet_kites=N` keeps N fighters at a home without the enemy.
- **Bombers destroy teleporters on free planets.** Of 134 that Harrow began there on separate starts before 900 s, 106 fell in that time: land units were beside 57 of them, and bombers over 21. After 500 s, with enemy bombers on the planet, 24% of Harrow's and Q-Uber's teleporters stood for 100 s without anything against aircraft beside them, and 8 of 10 with it. On Zaphod three bombers kept Harrow's air fabber from finishing a teleporter for ten minutes. `gate_flak=N` builds N anti-air towers (225 metal) beside the teleporter, and the first of them before the teleporter where enemy aircraft are known.
- **`ferry_land=0` doesn't keep land fabbers off the transports.** `ferry_air=3` lets them board where the enemy was seen on the home planet, and before the walls stand a single fabber of his that lands there is enough. With `ferry_air=4` they wait for the storage that marks a shared home (`flag_mark`).

- **Many fabbers leave their landing place before they build anything.** In 70 recorded games with separate starts, 832 of Harrow's fabbers landed on the enemy's home. 375 never worked on anything. 162 of those lived for 20 s or more and travelled 354 at the median, measured along the ground. 80 of the 233 first teleporters stood 300 or more from the landing place. For Q-Uber it's 53 of 252. The item sorted the bases from the main one and drew the site towards it, and a new base has no known room for the first seconds. An advanced fabber finishes a teleporter in 11 to 19 s, so the walk decides. With `gate_near=1` the item takes the base nearest to the fabber, and only a base with a fabber in it.

One idea was wrong. An enemy transport that hangs over Harrow's home could have held the army and the bombers there, because its fabber counts as a threat to the base. But 220 enemy teleporters begun on such a home lived as long as 305 begun on others (10 and 20 s at the median, 6% and 7% of them over 120 s).

**Recordings of `tg15`** (2026-12-31, up to 1,900 s). It has the settings of `tg14` and `quiet_kites=8 gate_flak=1 ferry_air=4`. Eight games on Pax, Piratical, Monday Night, and Zaphod, from both seats: three lost (1,456 s, 1,461 s, and 1,787 s) and five undecided. One of the two on Pax has no positions.

- **Harrow is far behind in most of them.** At about 1,500 s on Monday Night it had 75 extractors and Q-Uber 190, and on Piratical 87 and 168. See "Extractors on separate starts" below.
- **Bombers on a held moon** came in four of the seven games with positions, at 683 to 1,275 s, two to 28 of them at the most. Where five or more were there, Q-Uber's teleporters lived 16, 20, 76, 109, and 273 s, and one that was begun at 1,200 s stood to the end 246 s later. Six cases aren't enough to say what the bombers are worth.
- **On Zaphod's free planet** an army of Harrow's took ten teleporters of Q-Uber's in 15 to 169 s each, without bombers.

**Extractors on separate starts** (2026-12-31). In the 112 games of fe33 Harrow had 71 extractors at 900 s and Q-Uber 69. In the 15 recordings of `tg5` to `tg15` it had 31 to 69, 50 at the median, and Q-Uber 53 to 108. On Monday Night it had 50 and 53, against 97 to 118 in recordings of older versions. So something that came since then holds the economy back, and no recording was read for it before.

- **Land fabbers stand idle.** From 400 to 1,000 s Harrow has 19 to 26 land fabbers on its home and Q-Uber 11 to 16. 23 to 35% of Harrow's are at work at any time, and 38 to 53% of Q-Uber's.
- **Air fabbers make most of the difference.** On Piratical and Pax about four air fabbers make half of Q-Uber's extractors there. Harrow's four or five make 27 to 31%, and work 34 to 37% of the time.
- **On islands nobody else can.** In a recording of `tg15` on Piratical, 15 to 31 land fabbers made one extractor in the whole game. From 550 to 850 s the home went from 26 to 30, with free spots 40 to 100 from the next extractor. While a base has open spots, the AI founds no other.
- **Harrow's advanced economy is later.** In fe33 it had 2 to 5 advanced extractors at 900 s on six of the seven maps, and Q-Uber 8 to 13.
- **`push` costs income on the maps with a movable moon:** -17% at 1,200 s in ch1, 1.9 standard errors. It came in through cw1, which only played Annihilator.

**Series ec1: the economy on separate starts, a screen, written before its first game** (2026-12-31). Legion against Q-Uber on the seven maps with separate starts, 224 games to 1,000 s, 16 changes, each on in half of the 32 versions. The base is `lb18a` with `rest_out=1 cata_air=10 cata_works=36`.

| Change | Settings |
|---|---|
| `push` | `doom_push=8 doom_help=8 doom_lend=1` |
| `adv` | `ferry_adv=3 ferry_adv_mex=45` |
| `camp` | `gate_camp=20` |
| `umb` | `umb_moon=2` |
| `orb` | `orb_lead=2 orb_mine=6` |
| `air4` | `ferry_air=4 ferry_land=0` |
| `eng` | `halley=28 halley_works=14 halley_hands=14 halley_first=4` |
| `kites` | `quiet_kites=8 quiet_bombs=30` |
| `sting` | `sting=8 moon_bombs=8` |
| `gate` | `gate_ahead=1 gate_flak=1 gate_near=1` |
| `late` | `pad_soon=9 pad_sf=3`, a launcher after more extractors |
| `wings` | `quiet_air=12 mine_air=8`, new: up to 12 air fabbers on a quiet home, and there the extractors come before everything else for them |
| `hands` | `quiet_fab=20 quiet_fab_r=0.4`, fewer land fabbers on a quiet home, from 36 and 0.8 |
| `deep` | `deep_first=5`, the first five advanced extractors come before power and factories |
| `advs` | `quiet_adv=8`, the first advanced factory from 8 extractors on, from 12 |
| `bank` | `rest_bank=0.7`, on a quiet home a full metal store makes more factories only from 70% on, from 40% |

- **What is read:** Harrow's metal income at 1,000 s, counted from the extractors that stand (7 for a basic one, 14 for an advanced one), and next to it the metal of everything that stands.
- **What follows from it:** a change of the economy (`late`, `wings`, `hands`, `deep`, `advs`, `bank`) with 1.5 standard errors or more above zero goes into the base of the next whole games. One of the others that costs 1.5 or more is narrowed or dropped, or has to earn it back in whole games. Nothing goes into a version from this series alone.

**What comes before the first advanced factory on separate starts** (176 whole games of fe33 and ch1, 2026-12-31). Harrow begins it at 693 s at the median and Q-Uber at 543 s, though Harrow has more extractors by then on every map. By that time Harrow has 11,400 metal in Umbrellas, 7,500 in basic factories, and 8,700 in fabbers. Q-Uber has 2,500, 3,500, and 5,000. The Umbrellas are the largest part of the gap, and they come from Harrow's own numbers: `fort_umb=14` wants five of them from 16 extractors on and 14 from 32 on, at priority 905, and the first advanced factory waits at 865. With `adv_up=47` it comes before them, and with `fort_umb_early=N` only N Umbrellas come before it stands. Neither has played yet.

- **Power plants:** up to 600 s Harrow's Commander builds 31% of them (73 of 236) and Q-Uber's 69% (143 of 206), in nine recordings of `tg14` and `tg15`. Fabbers build the rest.

**Reading of ec1** (224 games, one of them over before 1,000 s, 2026-12-31). At 1,000 s Harrow has 70 extractors, 6 of them advanced, and Q-Uber 81 with 15: 535 metal/s against 675. The basic ones are nearly even, so the gap is the advanced economy. fe33's games had 604 against 642 at that time.

| Change | Metal income | Advanced extractors | What follows |
|---|---|---|---|
| `deep` | +11% (+2.7) | +47% (+3.7) | goes into the base |
| `wings` | +10% (+2.2) | +21% (+1.6) | goes into the base |
| `camp` | +10% (+2.4) | +6% (+0.4) | not a change of the economy: whole games |
| `kites` | +7% (+1.6) | +24% (+1.8) | the same |
| `umb` | -9% (-2.2) | -37% (-2.8) | out |
| `gate` | -9% (-2.0) | +11% (+0.8) | split into its three parts in ec2 |
| `push` | -7% (-1.7) | -20% (-1.5) | out of the base. It may come back for Catalysts only |
| `hands` | -5% (-1.2) | -56% (-4.4) | out: with fewer fabbers the advanced factory waits longer |
| `late`, `eng`, `air4`, `sting` | -4 to -5% (-0.8 to -1.2) | -14 to +10% | whole games. `late` acts before the mark can stand, so it's read together with shared starts |
| `adv`, `orb`, `advs`, `bank` | -1 to +2% | -21 to +10% | nothing |

- **The first advanced factory doesn't wait for extractors:** `advs` lowered its threshold and changed nothing. It waits behind the fifteen entries above it.
- **What the metal stands in at 1,000 s:** 27,000 in Shanks, 20,000 in Umbrellas, and 15,000 in Avengers for Harrow. Q-Uber has 24,000 in advanced extractors.
- **`gate`** costs three basic factories and two and a half bombers, and its towers near the teleporters are shot down as fast as they are built.

**Series ec2: a second screen of the economy, written before its first game** (2026-12-31). As ec1, with `quiet_air=12 mine_air=8 deep_first=5` in the base, 224 games, 14 changes.

| Change | Settings |
|---|---|
| `tech` | `adv_up=47`, the first advanced factory comes before the Umbrellas, the launcher, and the basic factories |
| `lo` | `adv_lo=3`, it needs three helpers and not five |
| `per` | `adv_per=0.35`, more advanced factories by the number of advanced extractors |
| `crew` | `hands2=6`, six advanced fabbers early, from four |
| `deep2` | `deep_first=12 deep_n=8` |
| `comp` | `com_pw=0.7`, power plants for the Commander alone |
| `ahead`, `flak`, `near` | `gate_ahead=1`, `gate_flak=1`, `gate_near=1`: ec1's `gate` in three parts |
| `umbe` | `fort_umb_early=2`, two Umbrellas until the first advanced factory stands |
| `rich` | `umb_rich=6`, from 16: Umbrellas from a full metal store |
| `gun` | `fort_gun=2`, from 6 |
| `yard` | `rest_fac=3`, from 5: basic land factories on a quiet home |
| `sky` | `sky_rich=30`, from 120: Avengers from a full metal store |

- **What is read:** the same as in ec1, metal income at 1,000 s first.
- **The first six** are changes of the economy. With 1.5 standard errors or more above zero they go into the base of the next whole games.
- **`ahead`, `flak`, `near`:** a part that costs 1.5 or more is out. The others play whole games.
- **The last five save on protection, and what it protects against comes after 1,000 s.** This screen can only see what they save. So 1.5 or more gives such a change a place as a factor in the whole games and never one in their base.

**A limit for Legion on Orbital maps** (written on 2026-12-31 at 09:04 UTC, while ec2 played and before any look at it). Whole games against Q-Uber, with a draw as half a point, say where the work stands:

| Games | Separate starts | Shared starts |
|---|---|---|
| fl12, then fl13 (2026-12-29) | none | 72%, then 64%, of 128 each |
| `lb15` | 8% of 13 | |
| `lb16w` (2026-12-30) | 43% of 14 | none |
| fe33 and shb (2026-12-30) | 41% of 112 | 52% of 128 |
| sc1 (2026-12-31) | | 62% of 128 |

Engines and Catalysts brought separate starts forward once. Since then nothing has, and shared starts are no better than on 2026-12-29. Many fixes came from single recorded losses, and two of them turned out to hurt the economy. So the work gets an end:

1. ec2 is played to its end and read by its own rule.
2. Then one series of whole games on separate starts (112) and one on shared starts (128). No new setting comes from a recording in between.
3. From both, the score of the version with the changes that go in: the mean of the series and half of each such change's effect. Weighted as in the gate, 28 games on separate and 36 on shared starts, it must reach 65%, and 50% on separate starts. This number is on the high side, as the changes are picked by the same games. So a version that misses it isn't worth the gate.
4. If it reaches both, the gate is played once. If it misses either, or the gate does, Legion's Orbital level is parked, and the work goes on with the Exiles, who hold all three milestones. Legion comes back in the improvement rounds, with what these series found.

**Reading of ec2** (224 games, 2026-12-31; 24 were void at first and played again). At 1,000 s the average version has 682 metal/s against Q-Uber's 652, with 85 extractors against 79 and 13 advanced ones against 15. In ec1 it was 535 against 675, so what ec1 put into the base closed the gap at that time.

| Change | Metal income | Advanced extractors | By the rule |
|---|---|---|---|
| `tech` | +10% (+2.7) | +23% (+3.0) | goes into the base |
| `comp` | +5% (+1.2) | +15% (+1.9) | out |
| `per` | +3% (+0.9) | -4% (-0.4) | out |
| `deep2` | 0% (+0.1) | +15% (+1.9) | out |
| `lo` | -4% (-1.0) | +3% (+0.4) | out |
| `crew` | -7% (-1.8) | -2% (-0.3) | out |
| `ahead` | -1% (-0.2) | +23% (+3.0) | whole games |
| `flak` | -5.5% (-1.48) | 0% (+0.1) | whole games, by a hair |
| `near` | -6% (-1.6) | -8% (-1.0) | out |
| `gun` | +5.6% (+1.50) | +7% (+0.9) | a factor in the whole games, by a hair |
| `rich` | +5.5% (+1.48) | +4% (+0.5) | out, by a hair |
| `yard`, `sky`, `umbe` | +5, +2, and -1% (+1.3, +0.6, -0.2) | +7, -14, and +11% | out |

**Series gt1 and sc2: the whole games of the limit, written before their first game** (2026-12-31). Legion against Q-Uber, 16 versions each, a draw at 45 minutes. gt1 plays the seven maps with separate starts, 112 games. sc2 plays the eight of `space`, 128 games.

One tree plays both kinds of start, so both have the same base: `lb18a` with `rest_out=1 cata_air=10 cata_works=36 quiet_air=12 mine_air=8 deep_first=5 adv_up=47`. `deep_first`, `adv_up`, and `fort_gun` keep their old values on shared starts (`near.`), where nobody has tried the new ones.

| Change | Settings | Plays in | Earlier |
|---|---|---|---|
| `orb` | `orb_lead=2 orb_mine=6` | both | op19 +2.9 standard errors |
| `sting` | `sting=8` | both | op19 +2.1, sc1 +0.6 |
| `late` | `pad_soon=9 pad_sf=3` | both | op20 +2.3 |
| `camp` | `gate_camp=20` | gt1 | ec1 +2.4 |
| `hold` | `quiet_kites=8 quiet_bombs=30` | gt1 | ec1 +1.6 |
| `eng` | `halley=28 halley_works=14 halley_hands=14 halley_first=4` | gt1 | fe33 +0.5 and +1.0 for its two halves, ec1 -1.2 |
| `army` | `rest_army=40 rest_mex=1.5 rest_fac=10` | gt1 | fe33 +0.6 |
| `gun` | `fort_gun=2` | gt1 | ec2 +1.5 |
| `ahead` | `near.gate_ahead=1` | sc2 | op19 -0.7, op20 +0.2 |
| `bank` | `near.bank=0.15 near.bank_n=2` | sc2 | sc1 +1.0 |
| `deep` | `near.deep_first=5` | sc2 | ec1 +2.7, on separate starts |
| `tech` | `near.adv_up=47` | sc2 | ec2 +2.7, on separate starts |

`camp`, `hold`, `eng`, and `army` can't act on a shared start: every new condition of theirs asks for the wall, or sits beside one that is true without it. There is no room for `flak`, for `ahead` on separate starts, or for `moon_bombs`, `ferry_air=4`, and `ferry_adv`. They wait for the improvement rounds.

- **What goes in, by the score:** 1.5 standard errors or more above zero. `orb`, `sting`, `late`, `camp`, and `hold` have passed a screen, so for them 0.5 is enough if the lead isn't below zero.
- **`orb`, `sting`, and `late`** act before the mark can stand, so each gets one effect from both series, weighted by the inverse square of its error. That effect counts for both kinds of start. `army` is read in the same way with fe33, and `bank` with sc1.
- **The fitted score, corrected.** The limit added half of the effect of each change that goes in. That is wrong in two ways. A change that stays out needs its half taken away. And the sixteen effects of fe33 and sc1 have a spread of 6.3%, no more than their errors of 7.7% give by chance, so an effect counts at full size far too much. So: the mean of the series, plus half the effect of each change that goes in, minus half the effect of each that stays out. Each effect counts at a third of its size, or at half where two series are read together. That is what a true spread of 5% would give, about the most that the sixteen allow.
- The marks stay: 65% weighted as in the gate, and 50% on separate starts.

**Reading of gt1 and sc2: Legion misses the limit, and its Orbital level is parked** (2026-12-31, 239 games on build 124761).

| Series | Won | Undecided | Lost | Points |
|---|---|---|---|---|
| gt1, separate starts | 34 | 28 | 49 | 48.0 of 111, 43.2% |
| sc2, shared starts | 64 | 23 | 41 | 75.5 of 128, 59.0% |

| Mark | Needed | Reached |
|---|---|---|
| Fitted score, weighted as in the gate | 65% | **59.2%** |
| Fitted score on separate starts | 50% | **48.7%** |

The fitted score on shared starts is 67.4%. One game of gt1 on Piratical was stopped for want of memory and wasn't played again: with a win there the two marks would come to 60.0% and 50.0%, so it can't change the decision. The gate isn't played.

| Change | gt1, separate | sc2, shared | Read as | Lead | Goes in |
|---|---|---|---|---|---|
| `late` | +3% ±8 | +20% ±7 | +12% (+2.3) | +1.3 | **yes** |
| `sting` | +10% ±8 | +7% ±7 | +8% (+1.5) | +0.8 | **yes** |
| `camp` | +6% ±8 | | +6% (+0.8) | +1.6 | **yes** |
| `orb` | -17% ±8 | +16% ±7 | +2% (+0.3) | -0.4 | no |
| `eng` | +5% ±8 | | +5% (+0.6) | -0.1 | no |
| `army` | +1% ±8 | | +3% (+0.5) with fe33 | +1.2 | no |
| `gun` | -3% ±8 | | -3% (-0.3) | -0.5 | no |
| `hold` | -5% ±8 | | -5% (-0.6) | -0.8 | no |
| `bank` | | -1% ±7 | +3% (+0.6) with sc1 | +1.4 | no |
| `deep` | | -5% ±7 | -5% (-0.8) | -0.5 | no |
| `ahead` | | -10% ±7 | -10% (-1.4) | -0.3 | no |
| `tech` | | -12% ±7 | -12% (-1.6) | -2.3 | no |

The numbers in brackets and in "Lead" are standard errors. What to take from it when Legion comes back in the improvement rounds:

- **The version to start from** is the base of these series with `sting=8 pad_soon=9 pad_sf=3 gate_camp=20`. `deep_first` and `adv_up` keep their old values on shared starts: `tech` cost Harrow points and lead there, and `deep` brought nothing.
- **`orb` helps on shared starts and hurts on separate ones.** The two effects lie 33% apart, 3.1 standard errors. It acts before the mark can stand, so today one tree can't have it for only one kind of start. Even with that, the fitted score would be about 62%, with 52% on separate starts and 70% on shared ones. A way to know the kind of start sooner would be worth more than another setting.
- **Separate starts are where Legion falls short.** 43% of the points, no better than the 41% of fe33 with an older version. At 1,000 s its income had grown from 604 metal/s against 642 in fe33 to 673 against 687 in gt1, with 12 advanced extractors against 15 instead of 6 against 14. Its army had shrunk from 76,000 metal against 68,000 to 61,000 against 69,000. So the version is richer and has fewer units by then, and wins no more games.
- By map, won/undecided/lost: Pax and Annihilator 8/0/8 each, Demon's Den and Zaphod 4/4/8, Piratical 4/5/6, Monday Night 4/7/5, Gaf 2/8/6. EVAK 13/2/1, Experiencia 12/1/3, Roc 11/0/5, Hemlock 8/3/5, Basilica 7/5/4, EVAK-TWO 5/5/6, Scarred Sands 4/6/6, and Duelist System 4/1/11, the worst of all.
- Still to be tried: `flak`, `ahead` on separate starts, `moon_bombs`, `ferry_air=4`, `ferry_adv`.

**Harrow's Commander works less than Q-Uber's** (12 recorded games of Legion on separate starts, `tg14` and `tg15`, 2026-12-31). The share of its time, from positions and work orders:

| Time | Harrow: works | under way | stands | Q-Uber: works | under way | stands |
|---|---|---|---|---|---|---|
| 0 to 300 s | 56% | 32% | 13% | 86% | 8% | 6% |
| 300 to 600 s | 60% | 26% | 14% | 70% | 23% | 8% |
| 600 to 1,000 s | 40% | 32% | 28% | 47% | 49% | 4% |

In the first five minutes the Commander is much of what an AI builds with, so its long ways cost the opening. Nothing was changed for it, by the limit. It is the first thing to try for all factions in the improvement rounds: what it is sent to first, and how far.

**Where the first trips go** (37 recorded games on seven maps, up to 600 s, 2026-12-31). On Zaphod, Gaf, Annihilator, and Piratical, 26 of Harrow's 27 first trips went to the enemy's home, though a free planet was there on three of these maps. Q-Uber did the same in 21 of 27. The engine gives each planet points for the enemies known there, and at that time nothing is known. No test in an entry names the target planet, so Harrow can't choose. The next trip sets off for a free planet, usually within 30 s, so the order is left as it is. Whether that fabber gets out is another matter: see the reading of op19.

**What kills an enemy's teleporter on a moon** (116 recorded games on nine maps, all factions and versions, 2026-12-31). In the recording of `tg8` on Pax Harrow had 65 to 75 land units on the moon and the first of its two engines finished at about 1,260 s. Q-Uber had begun a third teleporter there at 1,235 s, 280 away from the army. A single basic fabber finished it, and from 1,361 s on 296 units came through. The second engine was some 100 s short.
In these games a side began a teleporter 377 times on a planet where neither lives and where the other had 15 land units or more. 115 of them lived longer than 100 s, and through 67 an army of 20 or more came. A logistic regression on what stood there about 15 s after the start says, in standard errors:

| What the holder has | Teleporter lives over 100 s | An army comes through |
|---|---|---|
| its nearest land unit is farther away | +5.1 | +2.4 |
| more bombers there | -4.6 | -4.2 |
| more land units there | -2.4 | +1.0 |
| a radar satellite within 300 | -1.7 | -0.6 |
| a unit or building that sees it | -1.2 | +0.2 |
| a radar tower within 500 | -0.2 | +0.6 |

The median number of bombers was 4 where a teleporter lived up to 60 s, and 1 where it lived over 150 s. This is what goes together, not a proof of a cause: a planet with many bombers is also one with many buildings.

- `moon_bombs=N`: so many bombers on a planet where neither side lives and one of Harrow's teleporters stands, and an air factory there for them, from `moon_bombs_mex` (20) extractors in all on. They attack from six on, as those at home do.

**Reading of sc1** (128 whole games on shared starts, base `lb18a`, 2026-12-31): 72 won, 40 lost, and 16 undecided, 62% of the points. Nothing goes in yet.

| Change | Score | Standard errors | What follows |
|---|---|---|---|
| `bank` | +8% | +1.0 | again |
| `sting` | +5% | +0.6 | again |
| `riot` | +3% | +0.4 | out |
| `core` | 0 | 0.0 | out |
| `power` | -2% | -0.2 | out |
| `guard` | -3% | -0.4 | out |
| `laser` | -5%, and +2% with series shb | +0.4 | out |
| `adv` | -9% | -1.1 | out |

By map, won, undecided, and lost: Roc 12, 1, 3; Hemlock 11, 2, 3; EVAK 11, 2, 3; Scarred Sands 10, 1, 5; Experiencia 9, 4, 3; Duelist System 9, 2, 5; Basilica 5, 2, 9; EVAK-TWO 5, 2, 9. EVAK-TWO is Harrow's weakest shared start in both series, 8.5 points of 32. There it has made 27.1 thousand metal of units and buildings by 450 s, and Q-Uber 34.1. On the other seven maps it's 31.8 and 33.1.

**On shared starts Harrow's teleporters come 100 s late, by its own order of building** (28 recorded games with shared starts, versions up to `lb15`, read 2026-12-31). A side's first fabber on another planet began with this:

| Side | Landings | Factory first | Teleporter first | Teleporter begun after landing |
|---|---|---|---|---|
| Harrow | 52 | 41 | 2 | 86 s for ground fabbers, 108 s for air fabbers |
| Q-Uber | 52 | 5 | 38 | 11 to 22 s |

The reason is the one found on separate starts: the room for a basic factory is worked out before the room for a teleporter. On EVAK-TWO and Basilica, where Harrow scores least, Q-Uber then holds one of the two other planets, with 23 to 34 thousand metal of buildings against 0 to 10 at 900 s in six of nine games. `gate_ahead=1` puts the teleporter first here too.

Before 330 s a single sniper bot, for 150 metal, stood beside 36 of the 45 extractors and 22 of the 35 ground fabbers that Harrow lost in these 28 games. It walks from extractor to extractor while Harrow's army of about 17 stands 300 to 800 away. Q-Uber lost 8 extractors and no ground fabber. Patrols, lone raiders, and towers were tried in earlier series and brought nothing.

**Series op19: Legion's opening on shared starts, written before its first game** (2026-12-31). The eight maps of `space`, 256 games to 640 s, 16 changes, each on in half of the 32 versions. The base is `lb18a` with `rest_out=1` and the changes of cw1.

| Change | Settings |
|---|---|
| `ahead` | `gate_ahead=1` |
| `pad` | `pad_soon=4 pad_sf=1` |
| `orb` | `orb_lead=2 orb_mine=6` |
| `boats` | `ferry=2` |
| `few` | `fab_early=3 fab_free=3 fab_max=6` |
| `vfab` | `vfab=1` |
| `bank` | `bank=0.15 bank_n=2` |
| `sting` | `sting=8` |
| `tower` | `tower=0.1` |
| `lend` | `lend=0.3` |
| `fac` | `fac_per_mex=0.35 fac_alone=0.5` |
| `mines` | `mine_pri=872` |
| `radar` | `radar_mex=99` |
| `land` | `ferry_land=30` |
| `air` | `air_fab=3` |
| `power` | `pw_mex=0.55` |

It's a screen, read by the chance to win that the state at ten minutes gives. A change that is 1.5 standard errors or more above zero plays whole games on shared starts next, and nothing goes into a version from this series alone. `ahead`, `bank`, and `sting` play whole games in any case. A change of the opening that passes there also needs a look at separate starts, because the opening is the same for both.

**Reading of op19** (256 games, none void, 2026-12-31). The state at ten minutes gives a 40% chance to win on average.

| Change | Chance, ±3.4% | In standard errors | Income at 630 s against Q-Uber's, in standard errors | By the rule |
|---|---|---|---|---|
| `orb` | +9.7% | +2.9 | +2.5 | whole games |
| `sting` | +6.9% | +2.1 | +0.9 | whole games |
| `tower` | +4.0% | +1.2 | +1.6 | out |
| `lend` | +1.2% | +0.4 | +1.3 | out |
| `boats` | +0.9% | +0.3 | +0.3 | out |
| `power` | +0.5% | +0.1 | +0.2 | out |
| `land` | +0.2% | +0.1 | +0.3 | out |
| `few` | -0.1% | 0.0 | +0.5 | out |
| `mines` | -0.7% | -0.2 | -0.5 | out |
| `fac` | -1.1% | -0.3 | -0.8 | out |
| `radar` | -2.3% | -0.7 | -0.3 | out |
| `ahead` | -2.5% | -0.7 | -0.7 | whole games in any case |
| `air` | -3.3% | -1.0 | -0.1 | out |
| `bank` | -4.5% | -1.3 | -1.7 | whole games in any case, but only from the mark on |
| `vfab` | -5.4% | -1.6 | -1.5 | out |
| `pad` | -14.8% | -4.6 | -4.3 | out |

- **An orbital fabber behind the first transport pays,** on seven of the eight maps: Basilica +20%, EVAK +18%, Roc +13%, EVAK-TWO +12%, Experiencia +10%, Duelist System +6%, Hemlock +3%, Scarred Sands -5%. Basilica and EVAK-TWO, where Harrow scores least, are among them. An earlier series had it in front of the transports or in their place, and lost 18% with it.
- **A launcher even sooner costs a lot,** above all on Duelist System (-61%), Hemlock (-25%), and Scarred Sands (-16%). `pad_soon` has been 6 all the time, so later may be better still. Nobody has tried that for Legion.

**Series op20: the next step of the opening, written before its first game** (2026-12-31). The same maps and length, 16 versions from both seats, 256 games. The base is op19's with its two best changes, `orb_lead=2 orb_mine=6 sting=8`.

| Change | Settings | Why |
|---|---|---|
| `late` | `pad_soon=9 pad_sf=3` | a launcher sooner cost 15%, so one later may pay |
| `more` | `sting=12` | eight bombers were better than four |
| `mine` | `orb_mine=12` | the orbital fabber stays longer on its planet's metal |
| `tower` | `tower=0.1` | +1.2 standard errors in op19 |
| `air` | `ferry_air=1` | air fabbers alone: land fabbers hang over Experiencia's and EVAK-TWO's second planet |
| `vfab` | `vfab=3` | one vehicle fabber fewer cost 5% |
| `wing` | `air_fab=7` | two air fabbers fewer cost 3% |
| `ahead` | `gate_ahead=1` | a second look, now that an orbital fabber builds the first teleporter |

It's read as op19 was. The two changes of its base play whole games on both kinds of start whatever it says.

**Reading of op20** (256 games, none void, 2026-12-31). The state at ten minutes gives a 47% chance to win on average, against 40% in op19, whose best two changes are in this base.

| Change | Chance, ±3.2% | In standard errors | By the rule |
|---|---|---|---|
| `late` | +7.2% | +2.3 | whole games |
| `more` | +4.6% | +1.4 | out |
| `wing` | +1.5% | +0.5 | out |
| `ahead` | +0.5% | +0.2 | whole games in any case |
| `mine` | -1.6% | -0.5 | out |
| `tower` | -2.3% | -0.7 | out |
| `vfab` | -2.6% | -0.8 | out |
| `air` | -2.8% | -0.9 | out |

- **A later launcher pays** on five of the eight maps: Hemlock +23%, Basilica +21%, Duelist System +14%, Experiencia +7%, Scarred Sands +2%. On EVAK, EVAK-TWO, and Roc it's -3 to -4%. It's the other side of the loss in op19, where a sooner one cost 15%.
- `tower` had +1.2 standard errors in op19 and has -0.7 here: together nothing.
- `ahead` had -0.7 in op19 and has +0.2 here. It costs the opening nothing that can be seen, with an orbital fabber or without.

**A transport with a land fabber shuts Piratical's two free planets to its own side** (2026-12-31). In the recording of `tg12` there Harrow sent its first two transports, each with a vehicle fabber, to planets 2 and 3 at 339 and 360 s. Both stopped over water, and stood there to the end at 1,754 s. No other trip went to these planets, Harrow stayed at 31 extractors at 900 s against 57, and lost.
In 70 recorded games none of 1,984 air fabbers hung on another planet for 90 s or more. Of the land fabbers these did:

| Planet | Sides of a game that sent one there | With one that hung |
|---|---|---|
| Piratical System, 2 | 15 | 11 |
| Piratical System, 3 | 15 | 11 |
| Experiencia, 1 | 25 | 16 |
| Demon's Den System, 3 | 7 | 4 |
| EVAK-TWO, 1 | 28 | 6 |

`ferry_land=12` lets land fabbers board below 12 extractors in all, because they are ready sooner. `ferry_land=0` sends air fabbers from the start where the enemy lives elsewhere, and would leave both planets of Piratical to Harrow alone while Q-Uber shuts itself out.

### Networks of Harrow's own

The game asks a neural network when a group of land units, bombers, or fighters may attack, when it turns back, and what it goes for. A tree without a `neural_networks` folder gets the game's own three. `net=1` gives Harrow three of its own ([nets.py](../tools/nets.py)). They aren't trained: each is one comparison, how strong a group is
against the enemies at a place. The form of the files was read from the game by a subagent, which reported no weight and no value of the game's networks.

- **A land group** attacks from 0.6 times the enemies' strength on, half of it health and half damage, and turns back below 0.3 times. Where it has less than 0.3 of all units and buildings at a place it counts as weaker, so a small group stays away from a base.
- **Targets:** a Commander in reach first, then whatever is closest. Bombers go for fabbers, then factories, then extractors and power. Fighters go for bombers first.
- **What they can't see:** the engine gives own / max(own, enemy) for each figure, so a lead of three to one looks like an even fight, and enemy towers only show in the count of all units and buildings.

**Series net1** (base game against Q-Uber, the 16 maps of `ground`, undecided at 1,500 s; 32 games with the game's networks and 32 with Harrow's, 2026-12-29, build 124761):

| Networks | Score | Win comes at (median) |
|---|---|---|
| the game's | 67% | 1,006 s |
| Harrow's, `net=1` | 81% (13 of 16) | |
| Harrow's, bolder: `net_go=0.35 net_run=0.1 net_few=0.1` | 69% (11 of 16) | |
| Harrow's, both together | 75% | 913 s |

Against the game's networks that is +8% ±9 in score, +0.18 ±0.16 in lead, and +7% ±7 in the chance at ten minutes: three times above zero, and none of them sure. The bolder one is no better, so a group that holds back a little is the base.

**Series net2** (base `net=1`; Canyon, Haze, Lost Temple, Threshold, Meso, Skaro, Outreach, and Pacific, undecided at 1,500 s; 256 games) has eleven changes: `net_go=0.8`; `net_run=0.45`; `net_few=0.5`; `net_aim=mines` (fabbers and extractors before the closest target); `net_mode=Range` (attacks that keep their distance);
`net_com=0.5` (0.8 times the strength before a group goes for a Commander); `rain_go=0.3 rain_run=0.1 rain_few=0.1` (bolder bombers); `rain_aim=com` (bombers go for the Commander first); `kite_go=0.8 kite_run=0.5` (careful fighters); `att_min=8 att_mid=40` (larger groups); and `beh_band=2.0 beh_host=4` (the odds are left to the network).

How it is read (written before its first result): a change goes in if score and lead are both above zero, one of them by at least one and a half standard errors. Then the version plays 128 games against the same one with the game's networks.

It gave **80%** over 255 games (one void), Land 91% and Hybrid 69%. No change passes:

| Change | Settings | Score, ±4.1% | Lead, ±0.08 | Chance at ten minutes, ±3.3% |
|---|---|---|---|---|
| Small and middle groups go against better odds | `beh_band=2.0 beh_host=4` | +4% | +0.11 | +2.4% |
| An attack from 0.8 times the strength on, not 0.6 | `net_go=0.8` | +4% | 0.00 | +1.5% |
| Larger groups | `att_min=8 att_mid=40` | +1% | -0.07 | -0.1% |
| Turning back sooner | `net_run=0.45` | 0% | -0.02 | -2.1% |
| Fabbers and extractors first | `net_aim=mines` | 0% | -0.03 | -2.6% |
| Bolder bombers | `rain_go=0.3 rain_run=0.1 rain_few=0.1` | -1% | -0.01 | -0.1% |
| More units and buildings of its own before a place counts as even | `net_few=0.5` | -3% | -0.01 | -0.8% |
| Careful fighters | `kite_go=0.8 kite_run=0.5` | -3% | -0.15 | -4.7% |
| Attacks that keep their distance | `net_mode=Range` | -3% | -0.05 | -1.3% |
| Bombers go for the Commander first | `rain_aim=com` | -4% | -0.03 | -0.7% |
| More strength before a group goes for a Commander | `net_com=0.5` | -5% | -0.02 | -4.0% |

So the first form of the networks stays. Its numbers were a guess, and none of the eleven changes moves the score by more than 5%.

**Series nn1** compares it with the game's networks: `a11nb` (`a11` with `net=1`) against `a11`, both with the base game's army, on the 16 maps of `ground`, four times from each seat, undecided at 1,500 s. How it is read (written before its first result): Harrow's networks go into the tree if their score is above 50% by at least one and a half standard errors (about 56%),
and no faction loses by them in a series of its own.

It gave **50%** ±4 over 128 games: 49 wins, 29 draws, and 50 losses for Harrow's networks. So they are as good as the game's trained ones and no better, and by the rule they **stay out**. The +8% ±9 of net1 was chance. The option `net=1` stays in the generator, because it's the only way to change what a group goes for.

### The Bugs on Orbital maps

b3's Orbital milestone against Q-Uber was stopped after 41 of 48 games, because 60% was out of reach: 19 wins, 16 losses, and 6 draws, **54%**. By map: Roc 5.5 of 6, Experiencia 3 of 4, Scarred Sands 3 of 4, EVAK-TWO and Hemlock 2.5 of 6, Basilica 2 of 5, EVAK 2 of 6,
Duelist System 1.5 of 4.

| Seconds | Extractors | Advanced ones | Fabbers | Power plants | Land army, thousands of metal | Umbrellas |
|---|---|---|---|---|---|---|
| 600 | 26 against 21 | none | 16 against 8 | 19 against 14 | 8 against 7 | 2.9 against 0.5 |
| 900 | 39 against 29 | 0.1 against 0.4 | 27 against 10 | 30 against 19 | 24 against 14 | 5.5 against 1.4 |
| 1,200 | 50 against 32 | 4.0 against 3.9 | 36 against 12 | 44 against 29 | 43 against 23 | 8.5 against 2.5 |
| 1,500 | 58 against 32 | 20 against 11 | 42 against 14 | 68 against 42 | 78 against 40 | 10.7 against 3.6 |

So Harrow is ahead on average, and has three times the fabbers. Two things stand out:

- **Fabbers at a quiet home.** 29 of the 36 at 1,200 s are land fabbers. `quiet_fab` allows 36 on a planet without an enemy. Legion, which plays with `quiet=0`, has 9.
- **Radars.** The entry for radars away from the first one has no upper limit: one every 190 units once a base has 14 extractors. The Bugs' radar uses 300 energy a second. On Orbital maps they take 11% of Harrow's power at 900 s and 14% at 1,500 s. In the milestone games on Land and Hybrid maps it was 25% at 900 s, and about
  30% at 1,200 to 1,500 s. One game on EVAK-TWO ended with 187 radars. Q-Uber's Bugs have none until 1,500 s.

In the three draws on Duelist System nothing changes on the ground after 1,800 s: each side holds its own planet. Series fb5 tests both points, with the changes that helped Legion on Orbital maps.

**Series fb5** (`races=bugs`; the eight Orbital maps up to 2,700 s, an undecided game as half a point): **60%** over 109 counted games. Sixteen were stopped for memory, ten of them on Experiencia. Lead is the logarithm of the ratio of extractors and armies at 900 and 1,200 s.

| Change | Settings | Score, ±8% | Lead, ±0.17 | Chance at ten minutes, ±4.7% |
|---|---|---|---|---|
| **No radar but the first** | `radar_mex=99` | **+14%** | +0.31 | +9.2% |
| No quiet home | `quiet=0` | +11% | +0.03 | +1.1% |
| Umbrellas for the Commander and fighters in orbit, as Legion has them | `umb_com=2 umb=0.1 sky=24` | +5% | +0.16 | +1.7% |
| Five air fabbers, and more power | `air_fab=5 pw_mex=0.7` | +4% | +0.14 | +6.0% |
| Hover tanks for raids | `rovers=4` | 0% | +0.09 | +3.6% |
| Extractors before factories | `mine_pri=872` | -5% | +0.07 | +5.0% |
| An advanced factory at 28 extractors in all | `adv_all=28` | -5% | -0.12 | -0.5% |

The Bugs take the first four lines, which is version b4.

### The Bugs' long games

After [counted series 7](#counted-series) failed on Orbital maps, the development games of b4's milestone and of series fb5 were sorted by who was ahead (extractors and land army at least 1.3 times the other side's) and who was behind (fewer than 0.77 times its extractors):

| Time, seconds | Ahead: won, drawn, lost | Even | Behind |
|---|---|---|---|
| 600 | 40, 3, 2 | 48, 12, 37 | 0, 0, 15 |
| 900 | 46, 5, 3 | 15, 8, 11 | 2, 2, 36 |
| 1,200 | 31, 8, 3 | 3, 3, 6 | 1, 4, 33 |
| 1,800 | 3, 9, 4 | 0, 3, 3 | 0, 3, 12 |

**A won game that never ends.** Whoever is ahead at 20 minutes and hasn't won by 30 hardly ever wins. On Experiencia Harrow had 1,310 Needlers and 415 Scorchers at the end, 585 thousand of metal against 51, and drew. In a debug log of that map the enemy Commander is on the third planet, and Harrow never has a
teleporter there. Its army can only go where one stands, so it waits on the other two planets. Transports don't get through: up to 49 were lost in one game. Meanwhile Q-Uber builds nuclear launchers, 3 to 18 of them in 17 of 22 long games that Harrow lost, and Harrow has none, and at most three anti-nukes. The
entries that build an anti-nuke against a launcher on another planet belong to the quiet home, and b4 has none (`quiet=0`). Two options go for this:

- `silo`: nuclear launchers, once the land at home is won.
- `guard_all`: anti-nukes near the Commander without a quiet home.

A third one, orbital fabbers that raise a teleporter on the enemy's planet once the army stands idle, was built twice and taken out again. Both ways fail by how the engine works, as three logged games on Experiencia showed:

- With `OrbitalFabberMoveToPlanet`, no fabber was ever built. The task needs `PlanetWithoutPresence`, and that is false nearly all game, because a transport that never unloads counts as presence on the enemy's planet.
- In a platoon with `TransferOrbitalToPlanet`, two or three orbital fabbers were built and never left, with 170 Needlers waiting. The enemy's planet did ask for orbital units, but a unit type that a fabber entry names as its builder is kept out of the pool that platoons draw from. Harrow's orbital fabbers raise Jigs and teleporters, so they are.

**A game lost early.** Of the 16 losses in b4's milestone, 11 were behind at 900 s. By then Harrow has lost 35 to 50 fabbers and 15 to 47 extractors in them, and Q-Uber 3 to 18 fabbers. It isn't only so in lost games:

| Fabbers lost by 900 s | Air | Land | Extractors lost |
|---|---|---|---|
| Bugs, games lost | 20.8 | 17.9 | 28.7 |
| Bugs, games won | 14.7 | 10.0 | 20.1 |
| Legion (l5), games lost | 9.6 | 14.1 | 31.2 |
| Legion (l5), games won | 6.7 | 7.5 | 20.8 |
| Q-Uber against the Bugs, games it lost | 2.7 | 7.4 | 16.6 |

**What kills them.** Six games recorded in the client (b4 against Q-Uber on Basilica, Hemlock, and Duelist System, from both seats, up to 1,100 s) show which enemy unit was in reach when a fabber or an extractor died, up to 900 s:

| Lost in a game | Harrow | Q-Uber | Harrow's fell to | With no other unit of its side within 150 |
|---|---|---|---|---|
| Air fabbers | 20.5 | 1.0 | fighters 83%, mobile anti-air 16% | 35% |
| Land fabbers | 20.7 | 5.8 | Needlers 26%, bombers 23%, Rippers 21%, Belchers 10% | 50% |
| Extractors | 34.5 | 9.5 | Rippers 37%, Needlers 27%, bombers 21%, Belchers 8% | 70% |

An air fabber of the Bugs has 25 health, costs 225 metal, and lives about 110 s. Seven of ten die on the planet where both sides start. Harrow has five at a time and replaces each one. So by 900 s about 4,600 metal of air fabbers is gone, and Q-Uber, which has two, loses one. The settings came from Legion, whose air fabbers live longer.
Early fighters are few on both sides: 0.3 against 2.4 at 240 s, 5.4 against 6.3 at 600 s.

**Where the metal goes** (b4's Orbital games, thousands by 600 s): 59.9 against 52.3 in all. The land army gets 16.4 against 15.1, Umbrellas 2.6 against 0.2, orbital fighters 5.4 against 2.5, air fabbers 3.3 against 0.6, and power 7.8 against 5.6. Harrow has the better economy and spends the surplus on everything but the army.

**The army crosses in circles.** In 26 of 55 lost Orbital games, Harrow has at least 1.25 times Q-Uber's land army at 900 s, and in 11 of those 26 fewer than 0.8 times its extractors. (133 games of series fb5 and b4's milestone that lasted that long. Of five more games with that army and those extractors, three were won and two drawn.)
The recordings show where the army is. One game on Basilica, where both sides start on planet 0:

| Seconds | Planet 0, units | Planet 1 | Planet 2 | Harrow's units that crossed since the last line |
|---|---|---|---|---|
| 600 | 48 against 57 | 44 against 14 | 20 against 0 | |
| 750 | 106 against 83 | 62 against 35 | 77 against 0 | 78 from 0 to 1, 70 from 1 to 0 |
| 900 | 123 against 118 | 160 against 25 | 233 against 0 | 252 from 0 to 1, 192 from 1 to 0 |
| 1,050 | 201 against 139 | 402 against 21 | 331 against 0 | 144 from 0 to 1, 152 from 2 to 0 |

Both planets with an enemy ask for help all the time, so each sends the other what it has. A teleporter has one link, and theirs stay linked to each other. So the army on the third planet, 400 units at 1,000 s, can't come through. On Hemlock, Harrow sent 94 units away from the planet with its own Commander, and was left there with 28 against 76.
Q-Uber's units only ever cross to the planet with the Commanders.

`cross_in` ends this. A group crosses only to a planet that matters more than its own (`OtherPlanetNeedsLandUnitAssistance` sees no other when the planet has a request itself), and a planet with an enemy on it sends some only below that threat ratio. With `cross_in=0.5`, 284 units crossed towards planet 0 on the same map up to 1,050 s, and four away from it.

A test of the launchers alone (`silo=8 silo_mex=40 guard_all=45`, six games) changed nothing: Experiencia was won at 21 minutes before a launcher was due, and Basilica and EVAK-TWO were lost with 15 to 28 extractors against 30 to 38 at ten minutes.

**Series fb6** (the Bugs' version b4; the eight Orbital maps up to 2,700 s, an undecided game as half a point): **68%** over 128 games, 80 won, 35 lost, and 13 undecided. The best map is Scarred Sands (75%), and the worst Duelist System (53%).

| Change | Settings | Score, ±8% | Won | Lost | Undecided |
|---|---|---|---|---|---|
| Less in orbit: no Umbrellas but the Commander's, and fewer fighters | `umb=0 umb_max=0 umb_mex=30 sky=6` | +7% | +9% | -5% | -5% |
| **Units cross only to a planet that matters more** | `cross_in=0.5` | +5% | +6% | -5% | -2% |
| Fewer ships | `sea_max=2 sea_share=0.25` | +5% | +3% | -8% | +5% |
| Fewer support units early | `core=0.25` | +4% | +3% | -5% | +2% |
| Fighters before more air fabbers | `wing=4` | +2% | 0% | -5% | +5% |
| One air fabber, and more bomber raids | `air_fab=1 dive=2` | +1% | 0% | -2% | +2% |
| Extractors only where it is safe | `mine_safe=10` | -5% | 0% | +11% | -11% |
| Fewer fabbers | `fab_early=3 fab_free=3 fab_max=5` | -7% | -9% | +5% | +5% |

No change stands out from chance by itself. The first two together won 24 of 32 games, lost 6, and left 2 undecided (78%). For `cross_in` there is also a mechanism that the recordings show. The Bugs take the first four lines, which is version b5. Since then the option is on or off for each faction, `cross_in=1`, and the threat ratio is the shared `cross_safe=0.5`. The groups are the same (compared with the build that fb6 played).
Its milestone on new games decides whether that holds.

At 20 minutes Harrow's army is worth 59 to 75 thousand of metal against 21 to 32 thousand, and still more than a third of the games isn't won. A minute before the end Harrow had at least 1.5 times the enemy's army in four of the 35 lost games (three of them on Experiencia) and in seven of the 13 undecided ones.
In five of these eleven games Q-Uber had 3 to 14 launchers, the first one at 1,290 to 1,950 s, and Harrow never more than one anti-nuke.
On Experiencia it lost with 418 thousand against 44, and no launcher: the Commander died in a minute in which eight other units were lost, so the army wasn't there. The headless server's script can't read where a unit stands, so this needs recordings from the client.

b5's Orbital milestone against Q-Uber isn't complete: 24 wins and 8 losses in 32 counted games (75%), and 16 void ones, 15 of them stopped for memory. They weren't played again, because the leads that don't turn into wins came first.

**Series fb7** (`races=bugs`, which is b5; Basilica, Experiencia, EVAK-TWO, Roc, and Duelist System, both seats, up to 60 minutes): **61%** over 40 games.

| Change | Settings | Score, ±14% |
|---|---|---|
| Launchers where the land is won | `silo=8 silo_mex=40` | +8% |
| Anti-nukes round the Commander | `guard_all=45` | +18% |

With or without launchers, 12 of 22 leads of two to one in land army (60 thousand of metal at least, after 600 s) became wins: 6 of 11 each. All three leads on Duelist System ended undecided at 60 minutes, and those three games show what holds a lead up late.

**What holds a lead up late.** Three rules of Harrow's own, and none needs the enemy:

1. **The unit limit.** `ai_config.json` allows an army 4,000 mobile units, and at that number the factories only replace what is lost, so fabbers and transports have to share those places. Harrow's land units had no limit of their own. The launchers in the two games with launchers on Duelist System are another matter: one missile hit at 2,160 and 2,400 s, and the others, seven and six in the end,
   had none for the last 20 minutes, against an enemy with 34 and 21 units and no extractor. This page first put that down to the limit. That was wrong, see "The unit limit by itself" below.
2. **No fabbers for the transports.** The entry for land fabbers counts aircraft too, and where no metal spot is left five air fabbers fill it. At the end of all three games Harrow had 5 air fabbers and no basic land fabber, the only kind that a transport takes.
3. **Transports that don't come back.** An empty transport stays where it unloaded. Four of them on the enemy's planet are the four that Harrow allows, so no more are built. The end of these games has four each, and a recording of b4 on the same map shows four empty ones over the enemy's planet.
   On top of that, transports went to a planet with an enemy only from 80 extractors on, and that map's first planet has 49.

`army_top` stops the land units of a planet at a number, and `ferry_won` keeps land fabbers for the transports where the land is won, counts only the transports on the planet, and sends them to an enemy's planet too. Both are off until a series has tested them.

**That isn't the whole answer.** In those three games the lead came at 813 to 1,411 s and the unit limit at 2,131 to 2,430 s, so something else held it up for 12 to 22 minutes. Of 141 leads in series fb5 to fb7 and in b4's and b5's milestones, 92 were won, 62 of them within five minutes. Of the 49 others, 17 ever reached the limit. (Harrow reached 3,900 units in 71 of its games of 25 minutes and more, and won 6. That says little by itself, as only games that don't end live that long.)
Five minutes after the lead Harrow has 7 to 11 land fabbers in the median game and two or three transports. What differs is the enemy:

| Means, Harrow against Q-Uber | Land army, thousand of metal | Extractors | Teleporters | Orbital fighters | Advanced factories |
|---|---|---|---|---|---|
| At the lead, won later | 63-9 | 63-20 | 2.5-1.2 | 10-2 | 0.6-0.7 |
| At the lead, not won | 65-18 | 60-41 | 2.0-1.8 | 15-9 | 1.6-2.3 |
| Ten minutes later, not won | 180-52 | 83-57 | 2.0-1.7 | 24-17 | 5.4-7.7 |

So the leads that aren't won are those where Q-Uber lives on another planet too, with 40 extractors, and Harrow doesn't get there. In all twelve recorded games Q-Uber has a teleporter on a second planet by about 485 s, and in ten of them by 245 s. `ferry_won` is one answer to that.
The recordings also show what the first transports do. Harrow makes two to four at 125 to 260 s for one or two free planets. In nine of the twelve games some that wait at home are gone by 312 s, nearly always with an enemy orbital fighter near, and in one game all four went before a fabber was aboard.

**The unit limit by itself.** Four games of b5 against itself with `unit_cap` set to 300 (Duelist System and Experiencia, up to 40 minutes). On Duelist System one side just reached it. On Experiencia both sides did in both games, and in the longer one a side stayed there from about 720 s to the end at 2,400 s: its mobile units moved between 290 and 404, while its structures grew from 178 to 481 and its extractors from 72 to 172. So the limit holds mobile units only, and isn't sharp.

**Missiles are built at the limit.** This page first said that they aren't, from hit rates: Q-Uber's Bugs hit 2.8 times an hour for each launcher below their limit and 0.3 times at it. The developers then said that by the code only factories that build units stop, and nuclear launchers go on, with each stored missile counted as a unit. A test on 2026-12-28 agrees with them.
Two copies of Harrow without attacks played an idle enemy on Haze with four times the economy (build 124758), one with a limit of 150 and one with 4,000, and the log showed when a launcher had a free slot. The first stood at 165 to 167 mobile units from 607 to 1,502 s and lost two of them, a scout and a fabber. Its first two launchers were loaded about 340 s after their orders, against about 300 s in the other game.

The hit rates come from the enemy's size. In the same games of the Bugs, counting a launcher from 400 s after it stands:

| Q-Uber's launchers | Launcher hours below its limit | Hits an hour | Launcher hours at its limit | Hits an hour |
|---|---|---|---|---|
| Enemy with 600 units or more | 46 | 5.8 | 2 | 4.5 |
| Enemy with 150 to 599 | 2.5 | 5.2 | 1.9 | 0 |
| Enemy with fewer than 150 | 0.7 | 0 | 8.8 | 0 |

Most of the time at the limit is against an enemy with hardly anything left. A launch needs a known enemy building with economy value, so that is one likely reason, and scouts, which stop at the limit too, are another. Neither was tested.

**Version b6** is b5 with all four changes: `army_top=700 ferry_won=3 silo=8 silo_mex=40 guard_all=45`. Before it plays its milestone, eight games tried whether the parts work together (against Q-Uber, both seats): six headless ones on Duelist System, Experiencia, and Basilica, and two recorded ones on the first two maps. Harrow won all eight, after 684 to 2,144 s.
In both recordings the whole chain works. On Duelist System the first transport lands at 164 s, a teleporter stands on the second planet from 730 s on, up to 8 thousand of metal in army crosses, and Q-Uber's Commander, which moved there at about 660 s, dies at 1,273 s, with its army at home as strong as Harrow's. On Experiencia Harrow holds all three planets from 360 s on.

### The Exiles on Orbital maps, build 124763

From here on every game is on build 124763, and no score is put together with one from 124761. The Exiles have all three milestones against Q-Uber as `a12`, with 60% on Orbital maps, and the gate asks for 60% over 64 games with at least 50% on the seven maps with separate starts.

**Two versions were tried first** on those seven maps (2026-12-31, whole games to 2,700 s, one seat):

- `x0` is `a12` with `deep_first=5`, which fe31 had found.
- `x1` is `x0` with what Legion's series found for separate starts: the wall and the mark, a quiet home, anti-nukes, 14 Umbrellas, air fabbers in transports, launchers, engines and Catalysts, `late`, and `camp`. `x2` is `x1` with the generator as it is since PR #36, which changes two files. It played 11 games with marks for the log.

| Version | Games | Won | Undecided | Lost | Score |
|---|---|---|---|---|---|
| `x0` | 7 | 0 | 4 | 3 | 29% |
| `x1` | 7 | 1 | 2 | 4 | 29% |
| `x2` | 11 | 3 | 0 | 8 | 27% |

What the games show:

- **All four wins came from planet engines,** two engines each on Pax and Zaphod at 1,443 to 1,549 s, and three on Demon's Den at 1,879 s.
- **A large army stands idle.** On these maps `x0` has 653 to 1,018 land fighters at 1,000 s and Q-Uber 59 to 303, and it still won none of the seven. `x1` and `x2` have 58 to 391 against 39 to 303. In the recordings they wait on planets without an enemy.
- **From then on the metal has nowhere to go.** `army_top=700` stops the land factories at 700 fighters on a planet, and Harrow's spending falls to 2 to 36% of its income in exactly those minutes. Before that it's 80 to 100%.
- **The metal goes to different things.** Over 18 games of `x1` and `x2` Harrow put 34% into land units and ships and 9% into orbital units. Q-Uber put in 24% and 26%.
- **The economy is even until 600 s.** At 900 s Harrow has 84% of Q-Uber's extractors and 44% of its advanced ones.

**Shared starts first got a baseline too:** `x0` on the eight maps of `space`, both seats, won 8 of 16, with 3 undecided (59%).

**Five recorded games of `x2`** (2027-01-01, whole games in the client, separate starts) show why a lead isn't turned into a win. Harrow lost both on Gaf, at 2,239 and 2,263 s, to missiles on its Commander, with about 700 land fighters at home. The games on Demon's Den, Monday Night, and Piratical stayed undecided, although at 1,400 s Harrow had 196 extractors against 82 and 1,147 land fighters against 257 on Monday Night, and 193 against 93 and 494 against 253 on Piratical.

- **Harrow's launchers stood there for nothing.** `salvo=8` holds every missile back until eight launchers stand on one planet. They stood on two, four to eight on each, so 8 to 15 launchers waited for 900 s on Gaf and two other games never saw a missile. Q-Uber fired each missile as soon as it was ready, from about 1,030 s on, and had no anti-nuke before about 1,300 s.
- **Three or four anti-nukes stood 200 to 500 from Harrow's Commander** when about ten missiles came together. Each covers 300.
- **The Catalysts had one to seven builders.** On Monday Night the first was begun at 1,217 s and the third at 1,768 s, of five. On the same planet 46 basic fabbers and 720 land fighters had nothing to do.

**Landing the army on Q-Uber's home was tried in benches and dropped.** Harrow had 340 to 870 land fighters at 1,000 s and was given three finished teleporters 800 from Q-Uber's home, or advanced fabbers that build them:

- The teleporters lived for 20 to 60 s in most games, less time than the army needs to walk to its own teleporter.
- The test that failed nearly all the time was `OtherPlanetCanReceiveLandUnitAssistance`. Where it passed for 70 s, on Zaphod, about 190 units crossed and died against 340 to 510.
- Scout satellites over Q-Uber's Commander didn't change that.

**Launchers alone don't decide it either.** Two or four launchers given at 900 s, which fire in pairs, won 2 of 13 games, lost 3, and left 8 undecided at 1,700 s.

**`x3` and `x4`** answer what the recordings showed, and played the seven maps once each:

- `x3` is `x1` with a land limit of 250 fighters on planets without the enemy (`flag_top`), larger crews for engines and Catalysts, launchers that fire in pairs, and five anti-nukes: 3 won, 2 undecided, 2 lost (57%).
- `x4` is `x3` with up to 14 advanced fabbers per planet while extractors can still be improved (`deep_hands`). At 2,000 s `x0` had 8 advanced extractors against Q-Uber's 58, and 5 advanced fabbers against 17. It won none, with 1 undecided and 6 lost (7%).

Seven games of one version say little about it. What `x4` did show is a game that stops growing: no new base on the home planet for minutes, fabbers without a job, and free metal spots all around.

**Why the Exiles stopped founding bases.** Three games with probe entries in the log showed it (Zaphod, build 124763):

- On the home planet the last base was founded at 145, 205, and 402 s. At that moment the first orbital launcher was finished.
- From then on `BaseHasEmptyEnergySpot` was true at one base and `AllEnergySpotsFull` false. `BaseHasEmptyMetalSpotForBasic` was false at every base, and `UnableToExpand`, `BaseThreatened`, and `NoWhereToRun` stayed false.
- The Exiles' launcher makes the base game's orbital fabber, and that one can build the geothermal plant. None of the Exiles' own fabbers can. So the army counts as one that can build on energy spots, and the AI founds no new base while a small one still has such a spot free. Nothing in Harrow's entries ever built there.
- Legion and the Bugs aren't affected, because their orbital fabbers build only their own faction's units. The MLA builds the plants with any fabber.

A second thing may hold extractors back. By the documentation the answer to `CanFindMetalSpotToBuildBasic` is kept for each base and tick, whoever asks. That's reported there and not tested. A fabber that walks could then answer for one that flies or swims.

**Two options came out of it:**

- `orb_plant=N` keeps N orbital fabbers and lets them build the geothermal plant on free energy spots. The plant is worth it on its own: 1,000 metal for 12 metal/s and 3,000 energy/s.
- `spot_ways=1` writes every entry with a spot test once for each way of moving, each with its own variant of the test, so that the answers are kept apart.

**Games to 1,000 s on maps where it showed**, Zaphod, Piratical, and Monday Night, from both seats. A pause is the longest time without a new base on the home planet between 120 and 700 s, and the extractors are basic and advanced ones together:

| Version | Settings | Games | Mean pause | Pauses over 200 s | Extractors at 1,000 s, Harrow / Q-Uber |
|---|---|---|---|---|---|
| `x5` | `x4` with `mine_safe=0` | 6 | 216 s | 4 | 60 / 96 |
| `x6` | `x3` with `spot_ways=1` | 6 | 156 s | 2 | 68 / 108 |
| `x9` | `x3` with `orb_plant=1` | 6 | 151 s | 1 | 81 / 92 |
| `x10` | `x3` with both | 6 | 138 s | 2 | 94 / 67 |

In the whole games of `x0`, `x1`, `x3`, and `x4` on all seven maps the longest pause was over 200 s in 3, 4, 2, and 2 games of 7. In `x5` the extractor entries use the AI's other way to choose a spot (`mine_safe=0`), which changed nothing. Each version also played two games on a fourth map, Annihilator for `x5` and `x6` and Gaf for the others, with the same picture. With the plants Harrow's extractors catch up. Six games don't tell the versions apart, so both stay options until whole games have decided.

**`x10` in whole games** on the seven maps with separate starts, both seats (2027-01-01): 3 won, 1 undecided, 8 lost, which is 29%. One game was void, and one ran out of wall time at 2,420 s, undecided. The plants did cure the pauses. In 1 of 14 games the longest one was over 200 s, and in `x3`, whose other settings are the same, 2 of 7. It didn't win more games than `x3`, so it's a change to be tested, not a new base.

**How the games end.** Six of the seven games that `x1`, `x3`, and `x10` won ended as their engines or Catalysts hit Q-Uber's planet, at 1,125 to 1,879 s. Harrow lost ten games with `x3` and `x10`:

- In seven its Commander was killed, with 110 to 1,200 units left. Q-Uber then had 1 to 11 Omegas, 1 to 16 lasers, and 24 to 77 bombers. What kills it isn't clear from unit counts, so recordings follow.
- In two its planet was hit, on Annihilator and Monday Night.
- On Demon's Den it had no extractor left from 1,200 s on.

Seven of the ten came after 1,600 s, when Q-Uber earns twice as much.

**Where the economies part** (14 games of `x10`, unit counts):

| At | Metal income | Advanced extractors | Advanced fabbers |
|---|---|---|---|
| 600 s | 318 / 308 | 0 / 3 | 1 / 3 |
| 1,000 s | 616 / 755 | 8 / 22 | 9 / 10 |
| 1,400 s | 829 / 1,102 | 18 / 44 | 11 / 17 |

- **The first advanced factory comes at 553 s, and Q-Uber's at 402 s,** both at the median. The sixth advanced extractor comes at 852 and 672 s, the twelfth at 1,190 and 812 s.
- **From 600 to 900 s Harrow puts 12,700 metal in Umbrellas, towers, and anti-nukes** and 8,700 in advanced extractors. Q-Uber puts in 4,800 and 18,100.
- **Harrow's advanced fabber is the weaker one.** The bot builds with 30 metal/s for 1,500 metal and needs 60 energy for each metal. The tank builds with 60 for 2,250, needs 42, and hovers.
- **The Exiles' advanced power plant isn't worth it.** It gives 4,350 energy/s for 3,000 metal, the basic one 600 for 400. In the recordings it takes 7 to 27% of the advanced fabbers' time. `pw_first=20` came from Legion, whose plant gives 6,000 for 2,500.

**Series es1: a screen of the Exiles' economy, written before its first game** (2027-01-01). Base `x3`, the seven maps with separate starts, 16 versions, 112 games to 1,200 s, 6 changes. Where the enemy starts on the same planet, each keeps the old value, apart from `plant` and `grid`.

| Change | Settings |
|---|---|
| `plant` | `orb_plant=1 spot_ways=1`, as in `x10` |
| `early` | `adv_mex=20`, the first advanced factory from 20 extractors on, from 34 |
| `tank` | `works2=tank`, the advanced tank factory and its fabber |
| `grid` | `pw2=0`, no advanced power plants |
| `deep` | `deep_first=30 deep_first_n=6 deep_hands=12 deep_n=10`, advanced extractors come before nearly everything else |
| `umb` | `fort_mex=34`, the walls' Umbrellas and towers from twice as many extractors on |

- **What is read:** Harrow's metal income at 1,200 s from the extractors and plants that stand, and next to it the metal of everything that stands.
- **The first five:** with 1.5 standard errors or more above zero in the income, a change goes into the base of the next whole games, unless what stands falls by 1.5.
- **`umb`** saves on protection against what comes after 1,200 s. So 1.5 or more makes it a factor of the whole games and never a part of their base.
- **A screen can't show more wins.** Legion's income at 1,000 s grew from 535 to 682 metal/s in this way, and its score on separate starts stayed at 43%. Whole games decide.

**A minimum of helpers that holds the Exiles' fabbers back** (2027-01-01; it turned out not to be what costs the games, see the result below). Five games of `x10` recorded in the client (Annihilator twice, Zaphod, Pax, Monday Night; won the two with engines on a moon that needs two of them) show it on Annihilator, where Harrow lost both:

| Harrow's basic fabbers at home | With a job | Jobs begun a minute |
| --- | --- | --- |
| Before the first Catalyst, 580 to 780 s and 550 to 750 s | 35%, 37% | 24, 20 |
| While it is under construction, 800 to 1,179 s and 775 to 1,042 s | 10%, 9% | 1, 4 |

- Harrow's entry for a Catalyst sets `min_num_assisters` to 12. While fewer fabbers help, the others on that planet begin nothing of the same or a lower priority.
- The basic fabbers can't help. The Exiles' basic build arm sets `can_only_assist_with_buildable_items`, and a Catalyst isn't in their list. So 15 to 31 of them stood at home for five to seven minutes, while Q-Uber's army on the same planet grew from 12,000 and 19,000 metal to 29,000 and 34,000.
- Eleven more entries of the Exiles have such a minimum for a build that only advanced fabbers can begin: advanced power plants, anti-nukes, launchers, and engines. All have a higher priority than extractors. Of the other factions, only the combat fabbers have that limit.
- On a moon with engines 8 to 31 basic fabbers have nothing to do, while one to six advanced ones build.

**Other things in these games:**

- Advanced fabbers: Harrow's home makes no more than 3 to 6. In the 14 whole games it has 11 in all at 1,100 s and 7 at 1,900 s, and Q-Uber 12 and 25.
- From 1,200 s on Harrow begins units and buildings for 34% to 66% of its income, and Q-Uber for 80% (the 14 whole games). On Monday Night Harrow's land factories work 7% to 27% of the time, as its armies are at their limit, and Q-Uber's 60% to 76%.
- On Monday Night seven Omegas killed Harrow's Commander between 16 Umbrellas. An Umbrella of the Exiles does 100 damage a second within 200, and Legion's does 200 within 350, but both factions build 14.

**Series es1 was stopped** for this with 7 of its 112 games finished, and they aren't read. Its changes come back on a base without the fault.

**The test of the cure, written before its first result:** `f1` is `x3` with `help_min=0`, which leaves out the minimum on every build that only advanced fabbers can begin. `f1` and `x3` each play the seven maps from both seats to 1,200 s (14 games each). Read: metal income at 1,200 s and what stands. With a lead of 1.5 SE or more in income it goes into the base of the next series, and with less it becomes a factor there. New options for that series, all off: `doom_works` (more advanced factories for the engines' crew), `doom_n` and `cata_n` (so many engines or Catalysts at once), and `rich_hands` (advanced fabbers from metal that lies unused).

**Result** (18 games of `x3`, 17 of `f1`, which is more than planned, as seven were void for lack of memory and played again):

| Version | Metal income at 1,190 s, first 21 games | Replays | Together |
| --- | --- | --- | --- |
| `x3` | 708 ±105 (10) | 807 ±120 (8) | 752 |
| `f1` | 771 ±93 (11) | 980 ±179 (6) | 845 |

- The lead is 93 ±118, which is 0.8 SE. So the minimum isn't the cure, and `help_min=0` may become a factor at most.
- Two games of `f1` on Annihilator, recorded in the client, show that the hold itself is real. While a Catalyst was under construction, 37% and 21% of the basic fabbers at home had a job, and with the minimum 7% to 9%. Harrow lost the one that was played to its end.

**The engines' crew keeps leaving its engine** (2027-01-01, the same recordings, every job of each advanced fabber on the planet that gets engines):

| Game | First engine begun | Finished | Fabbers on it, by minute | Advanced fabbers there |
| --- | --- | --- | --- | --- |
| Zaphod, won at 1,220 s | 691 s | about 967 s | 1 to 5 | 2 to 10 |
| Pax, won at 1,426 s | 778 s | about 1,125 s | 1 for the first four, then 4 to 6 | 2 to 9 |
| Monday Night, lost | 783 s | about 1,283 s | 1 to 3 | 3 or 4 |
| Piratical, undecided | 771 s | never | none | 4, killed at about 780 s |

- "Power First", the advanced power plant, has priority 1012 and the engine 1004. Each time the energy store falls below half, the crew leaves the engine for a plant. Two or three of them do so once or twice a minute.
- Five advanced tank fabbers could build an engine in 133 s. These took 276 to 500 s.
- The first advanced fabber comes 100 to 240 s after its factory is begun, and one factory makes one more every 37 to 50 s.

**The test, written before its first game:** `x3`, `g1`, and `g2` each play Q-Uber on the five maps with a planet that engines move (Pax, Demon's Den, Monday Night, Piratical, Zaphod), from both seats, as whole games (10 each).

- `g1` is `x3` with `doom_pri=1013` (engines come before power), `doom_help=8` (eight helpers instead of four), `doom_works=3` (two more advanced factories there as soon as an engine is under way), and `doom_power=3` (basic fabbers, who can't help with an engine, build power plants beside it).
- `g2` is `g1` with `halley_works=8 halley=16` (from 8 and 16 extractors on, from 14 and 28) and `halley_first=4 halley_hands=8` (a basic factory first, and four of its fabbers build the advanced one).
- **Read:** when the first and the second engine are begun, when the planet hits, and the score. A version whose score leads `x3` by 1.5 SE goes into the base of the next whole-game series. With less, but the second engine 120 s sooner at the median and a score that isn't below, it becomes a factor there.

**Result** (2027-01-01, 10 whole games each):

| Version | Won | Undecided | Lost | Score | Games with two engines | First and second engine finished, median of those |
| --- | --- | --- | --- | --- | --- | --- |
| `x3` | 1 | 1 | 8 | 15% | 1 | 961 and 1,120 s |
| `g1` | 5 | 1 | 4 | 55% | 5 | 920 and 1,101 s |
| `g2` | 2 | 1 | 7 | 25% | 3 | 1,220 and 1,440 s |

- `g1` leads `x3` by 40 points, 2.1 SE, and won each game in which it finished two engines. By the rule its settings go into the base. Ten games say little about its true score.
- `g2` is out. Factories and hands for the engines at half the extractors made the engines later, not sooner.

**Landings on Harrow's home** (2027-01-01, recordings on Annihilator). In two of five games Q-Uber's first teleporter on Harrow's home, which stood from 286 and 331 s on, was left alone. Harrow had 25 to 60 fighters there, 400 to 1,300 away from it, and Q-Uber had 1 to 20 beside it. The entry for a large group waits for 40 waiting fighters (`att_mid=40`), and the small ones take six at most.

- `rout=N` adds an attack by the large group from N waiting fighters on, on a planet where the enemy's Commander isn't and where the enemy is weaker.
- `rt1` is `x3` with `rout=12`. In four recorded games to 900 s on that map it destroyed the first teleporter each time, and Harrow's home had 59 to 79 extractors at 850 s.
- On the other maps the first teleporter is mostly destroyed without it. So `rout` is a factor of the next whole-game series.

**Harrow wastes metal from 300 to 600 s** (2027-01-01). In the client recordings its first advanced factory takes 250 to 410 s from the first sight of it to its first unit, because one or two fabbers work on it. Ten could do it in 60 s. Entries that never build and only log their tests show the reason. Four games of `x3`, one each on Monday Night, Demon's Den, Pax, and Zaphod, share of 20-second steps:

| From | Metal store over 75% | Energy store under 25% | Energy store under 50% |
| --- | --- | --- | --- |
| 200 s | 5% | 50% | 70% |
| 300 s | 79% | 79% | 84% |
| 400 s | 100% | 80% | 95% |
| 500 s | 80% | 40% | 60% |
| 600 s | 50% | 61% | 72% |
| 700 s | 40% | 20% | 33% |

- While the metal store is full, income is lost. At the same time there's no energy to spend it with.
- "Lend a Hand", the only entry through which fabbers help another build, asks for an energy store over half (`lend=0.5`). So most fabbers without a build of their own stand idle, and the advanced factory has one or two builders.
- Power is limited by numbers, not by its tests: three plants at once from unused metal (`bal_n=3`), and two in an emergency (`pw_em_n=2`).
- Harrow has 23 fabbers at 400 s and 40 at 600 s, and Q-Uber 11 and 19 (37 games of `x3` and `x10`, medians). Up to 600 s both have the same metal and energy income. One basic plant feeds one fabber at work, and costs two to three times as much as the fabber.

**Series es2: the economy once more, written before its first game** (2027-01-01). Base `x3` with the engine settings of `g1`, the seven maps with separate starts, 16 versions, 112 games to 1,000 s, 8 changes. `early`, `tank`, and `umb` keep the old value where the enemy starts on the same planet.

| Change | Settings |
| --- | --- |
| `flood` | `bal_n=12 bal_cap=2 bal_e=0.6`, up to twelve power plants at once while metal lies unused |
| `lend` | `lend_rich=0.05`, a new option: with a metal store over 75% fabbers help from 5% energy on |
| `emer` | `pw_em_n=6 pw_pri=875`, six plants at once in an emergency, and power before extractors when it falls behind them |
| `fabs` | `fab_early=4 fab_free=4 fab_max=6`, fewer fabbers, from 6, 6, and 10 |
| `early` | `adv_mex=20`, the first advanced factory from 20 extractors on, from 34 |
| `tank` | `works2=tank`, the advanced tank factory and its fabber |
| `grid` | `pw2=0`, no advanced power plants |
| `umb` | `fort_mex=34`, the walls' Umbrellas and towers from twice as many extractors on |

- **Read:** Harrow's metal income, the mean at 800 and 980 s, and beside it the metal of everything that stands, compared with Q-Uber's.
- With 1.5 SE or more above zero in the income, a change goes into the base of the next whole games, unless what stands falls by 1.5 SE. `umb` saves on what protects later, so 1.5 or more makes it a factor there and no part of the base.
- Whole games decide whether a better economy wins more.

**Result of es2** (112 games, no void, 2027-01-01). Harrow earns 530 metal/s on average at 800 and 980 s, and Q-Uber 705. Effects, with their standard errors:

| Change | Harrow's income, metal/s | Standing metal, share | First advanced factory | In? |
| --- | --- | --- | --- | --- |
| `tank` | +48 (+1.6) | +12% (+1.4) | -15 s (-0.6) | yes |
| `flood` | +9 (+0.3) | -2% (-0.3) | +33 s (+1.5) | no |
| `umb` | -14 (-0.5) | -6% (-0.7) | -13 s (-0.6) | no |
| `early` | -15 (-0.5) | -2% (-0.2) | +21 s (+0.9) | no |
| `emer` | -21 (-0.7) | -5% (-0.6) | -61 s (-2.8) | no, played again |
| `lend` | -24 (-0.8) | -12% (-1.4) | +26 s (+1.2) | no |
| `grid` | -29 (-1.0) | -9% (-1.0) | +42 s (+1.9) | no |
| `fabs` | -65 (-2.2) | -18% (-2.2) | +35 s (+1.6) | no |

- Only `tank` goes into the base. The unused metal isn't cured by helping more or by more basic plants at once, though four recorded games had looked like it.
- Fewer fabbers make it worse, and so does power without advanced plants. So the opposite of both is worth a test.
- **The gap is extractors.** Harrow has 22 at 400 s, 38 at 600 s, and 57 at 800 s, and Q-Uber 24, 49, and 77, finished ones of every kind. Of Q-Uber's 77, nine are the base game's kind, which its orbital fabbers build on other planets. Harrow's transports are slower.
- **The recordings showed less of this gap.** Up to here the client games were against Queller 5.30.1 and AI Bugfixes 3.1.3, and the headless ones against 5.30.2 and 3.1.4. Queller's 5.30.2 lets the first advanced factory start sooner. In 17 recorded games Harrow had as many extractors as Q-Uber at 800 s. That also counts unfinished ones, and seven of the 17 were on Annihilator, so how much of it is the version isn't known. From now on both use the same versions.
- **The speed isn't the reason.** `g1` played 14 games to 800 s on these maps at 5 times normal speed, and 14 at 20 times. At 600 s Harrow has 42 and 44 extractors, and Q-Uber 48 and 50. At 800 s it's 60 and 61 against 72 and 74.

**Series es3: extractors, builders, and power, written before its first game** (2027-01-01). Base `g1` with `tank`, otherwise as es2: seven maps, 16 versions, 112 games to 1,000 s, 8 changes.

| Change | Settings |
| --- | --- |
| `more` | `fab_early=8 fab_free=8 fab_max=14`, more land fabbers, from 6, 6, and 10 |
| `air` | `quiet_air=0 air_fab=3`, fewer air fabbers, from up to 12 and 7 |
| `bots` | `tank_hands=1`, a new option: no basic bot fabbers while a tank factory stands |
| `orb` | `orb_lead=1 orb_n=2 orb_mine=12`, two orbital fabbers settle other planets before the transports do, with up to twelve extractors on each |
| `power` | `grid_e=0.8 pw_first_e=0.8`, advanced power plants while the energy store is under 80%, from 50% |
| `emer` | as in es2, read together with it |
| `crew` | `hands2=6`, more advanced fabbers, from 3 |
| `spare` | `quiet_fab=20`, at most 20 basic fabbers on a quiet home, from 36 |

- **Read:** as es2, the mean of Harrow's metal income at 800 and 980 s, and beside it the standing metal.
- With 1.5 SE or more above zero a change goes into the base of the whole games, unless what stands falls by 1.5 SE. `emer` is read over both series.
- **Changed at 05:08 UTC, before any game was finished.** `spare` took the place of `top` (`flag_top=120`), which goes straight into the whole games as a factor: it saves on what protects later, so this screen couldn't have put it into the base anyway. `orb` can't go in by this screen either, because Legion's lost 17% of the score on separate starts in spite of a better economy. The games played before the change were thrown away unread, and the series is called es3b.
- Each change is also read as Harrow's income minus Q-Uber's, because in es2 `tank` seemed to raise Q-Uber's income as well, which it can't. A change that has 1.5 SE only in Harrow's own income, and less than 0.5 in the difference, is played again.
- **Why `spare`** (13 recorded games of `x10` and `g1`, basic fabbers, means):

  | From | Harrow's | Of them without a job or walking | At power | At defence | At extractors | Q-Uber's | At extractors |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | 300 s | 22 | 13 | 3.3 | 0.9 | 1.9 | 10 | 1.1 |
  | 400 s | 32 | 19 | 4.2 | 2.7 | 1.7 | 12 | 1.2 |
  | 500 s | 40 | 23 | 5.6 | 4.5 | 1.5 | 17 | 1.3 |
  | 600 s | 47 | 29 | 4.2 | 6.2 | 1.7 | 22 | 1.6 |

  So Harrow's many fabbers don't bring more extractors. They go to power, which they need themselves, and to defence. Against it speak es2's `fabs` and Legion's `hands`, which both lost income with fewer fabbers, but those were fewer from the start.
- `more`, `air_fab`, `bots`, and `orb` act before the mark can stand, so they count for shared starts too. What goes in of them is tested there as well before it stays.

**The other factions have the same gap** (2027-01-01, `lb15`, the same logged tests, Basilica, Pax, EVAK, and Zaphod, four games each to 800 s):

| From | Legion: metal store over 75% | Energy store under 25% | Bugs: metal store over 75% | Energy store under 25% |
| --- | --- | --- | --- | --- |
| 200 s | 0% | 55% | 5% | 58% |
| 300 s | 40% | 90% | 22% | 78% |
| 400 s | 40% | 90% | 50% | 55% |
| 500 s | 50% | 20% | 50% | 55% |
| 600 s | 50% | 40% | 50% | 75% |
| 700 s | 40% | 50% | 55% | 25% |

Both earn more metal than Q-Uber until 700 s, and leave part of it unused. So what helps the Exiles here is tried for every faction in the improvement rounds.

**Result of es3b** (112 games, no void, 2027-01-01). Harrow earns 498 metal/s on average at 800 and 980 s, and Q-Uber 723.

| Change | Harrow's income, metal/s | Less Q-Uber's | Standing metal, share | In? |
| --- | --- | --- | --- | --- |
| `crew` | +26 (+0.9) | +52 (+1.0) | +12% (+1.3) | no, a factor of the whole games |
| `emer` | +7 (+0.2), -7 over both series | +13 (+0.3) | +5% (+0.6) | no |
| `spare` | +6 (+0.2) | +24 (+0.5) | +8% (+0.9) | no |
| `power` | 0 (0.0) | -19 (-0.4) | -6% (-0.7) | no |
| `air` | -38 (-1.3) | -7 (-0.1) | -4% (-0.4) | no |
| `bots` | -61 (-2.1) | -41 (-0.8) | -3% (-0.3) | no |
| `more` | -65 (-2.2) | -91 (-1.8) | -4% (-0.5) | no |
| `orb` | -82 (-2.9) | -138 (-2.8) | -15% (-1.6) | no, and no factor either |

- Nothing goes in. Over es2 and es3b one of 15 changes to the economy has helped. More early fabbers hurt, and so do fewer, so these numbers are about right, and the gap isn't in them.
- The saving in energy from tank fabbers alone doesn't show. Basic fabbers spend about 60% of their time walking, and the air fabbers, which cost the most, are the fastest.
- By map, Harrow's extractors stop growing where Q-Uber's don't: on Annihilator 37, 42, and 49 at 600, 800, and 980 s against 45, 67, and 80, and on Zaphod 30, 40, and 51 against 39, 66, and 87.

**Series ew1: whole games on separate starts, written before its first game** (2027-01-01). Base: `g1` with `tank`. The seven maps, 16 versions, 112 games, a draw at 2,700 s.

| Change | Settings |
| --- | --- |
| `gate` | `gate_ahead=1`, on an engine moon the first factory waits for a teleporter |
| `rout` | `rout=12`, the large group attacks a landing from 12 waiting fighters on |
| `orbit` | `sky=30`, up to 30 orbital fighters on a planet where the enemy is in orbit, from 6 |
| `field` | `umb_rich=45`, up to 45 Umbrellas on a planet from unused metal, from 16 |
| `hands` | `hands2=6 rich_hands=14`, more advanced fabbers, es3b's `crew` and some more from unused metal |
| `twin` | `doom_n=2 cata_n=2`, two engines and two Catalysts at once |
| `top` | `flag_top=120`, fewer land fighters on planets without the enemy, from 250 |
| `anti` | `anti_step=15 anti_n=8`, more anti-nukes, one for every 15 extractors, from 25, and up to eight, from five |

`orbit` and `hands` keep the old values where the enemy starts on the same planet.

- **Read:** the score decides. 1.5 SE or more above zero goes in, 0.5 to 1.5 is played again from the other seats and read together, and less stays out. The standing metal at 1,000 and 1,800 s is reported beside it.
- The level of all 112 games is also given by map: the four maps whose engines Harrow can finish, and Gaf, Annihilator, and Demon's Den, where it can't (wrong for Demon's Den, see below, so it's counted with the engine maps). The gate needs 50% over all seven.
- Added after about 40 games, before any result was looked at by factor: the number of games with two finished engines on the five engine maps is reported beside the score.
- `gate` and `rout` come from recordings against Queller 5.30.1, so they're factors and not in the base.

**Why four recorded games on Demon's Den had no engine** (2027-01-01; the first heading here said that none is ever finished there, which is wrong, see below). Three recorded games of `g1`, and a fourth with every test logged. The moon with engines there is Hell Raiser, a small planet of lava.

- In the three games six to twelve fabbers stood idle on it for the rest of the game.
- In the fourth it was one hovering fabber. The entry for an air factory passed all its tests 1,863 times in 400 s, its `CanFindPlaceToBuild` included, and nothing was built. An entry that passes like this keeps the fabber from everything below it. Why isn't known. (This said that the test doesn't ask whether the fabber can reach the place. By the engine's source it does.)
- An earlier bench, with Legion's larger engine, showed that only some places on this moon have room for one.
- **Correction** (2027-01-01, 06:24 UTC): of 22 whole headless games of the Exiles on Demon's Den six had a finished engine, and four of those six had two or three. So it depends on where on the moon the fabbers land, and Harrow can win there with engines. Harrow won three of the six, and two of the other 16.

**`g1` on shared starts** (2027-01-01, eight maps of `space`, both seats, whole games with a draw at 3,600 s): 9 won, 7 lost, 56%. `x0` had 59% over the same maps (16 games, draw at 2,700 s), so the changes for separate starts neither help nor hurt here as far as 16 games can tell.

- Both wins on EVAK-TWO and one on EVAK came with a finished engine of Harrow's, at 1,572 to 1,603 s. So engines win on shared starts, too, where a map has them.
- Of the seven lost games two ended by 1,215 s, and five after 2,000 s. In those five Harrow had one launcher or none until 2,000 s, except on Scarred Sands.
- At 1,000 s it has 49 extractors against 44.
- Together with separate starts at about 55% this isn't enough for the gate, which needs 60% over 36 shared and 28 separate starts.

**Engine works before a teleporter** (2027-01-01, one recorded game of `g1` on Piratical). With `doom_pri=1013` the entry for the first factory on an engine moon stands above the one for the moon's teleporter.

- Three times a single landed air fabber began an advanced air factory there, 3,600 metal, and was killed after about 170 s. No army came with it: without a teleporter on the moon none can.
- At that time 168 to 476 land units stood at home.
- `gate_ahead=1`, an option from Legion's rounds, holds these factories back until a teleporter stands on that moon. It's a factor of the next whole-game series.

**What stood against Harrow when it lost** (29 lost whole games of `x3`, `x10`, `g1`, and `g2` on separate starts). Three ended by 1,150 s. In the other 26 Q-Uber had 7 launchers, 7 to 8 Omegas, and 9 lasers at the end, medians, and Harrow 1 anti-nuke. Finished Catalysts or engines of Q-Uber stood in 10 of the 29. So most games are lost to what a larger economy pays for from 1,200 s on, and not to one weapon.

**Which builders Harrow makes** (2027-01-01, the first 62 games of es2, means). The Exiles' basic fabbers differ in what they build for their energy:

| Fabber | Metal | Builds, metal/s | Energy/s | Energy for each metal |
| --- | --- | --- | --- | --- |
| Tank (hovers) | 175 | 10 | 600 | 60 |
| Bot | 135 | 6 | 500 | 83 |
| Air | 300 | 9 | 800 | 89 |
| Advanced tank | 2,250 | 60 | 2,500 | 42 |
| Advanced bot | 1,500 | 30 | 1,800 | 60 |
| A factory at work | 600 | 15 | 675 | 45 |

- At 400 s Harrow has 9 tank, 8 air, and 5 bot fabbers, and Q-Uber 9, 2, and 2. At 600 s it's 16, 13, and 8 against 12, 4, and 6.
- So over half of Harrow's basic fabbers are of the two kinds that use the most energy, at a time when energy is what it lacks. By 980 s it has made 27 air fabbers for 8,000 metal.
- `quiet_air=12` brings most of them. Legion's rounds put it in, and Legion's fabbers have other figures.

**The moons in between, in recorded games** (2027-01-01, nine games of `g1` and `g3`, which is `g1` with `tank`, build 124763). When each side first has something on a moon that both want, its teleporter there, and its first land unit:

| Game | Moon | Harrow: lands, teleporter, land unit | Q-Uber: lands, teleporter, land unit | Extractors at 800 s |
| --- | --- | --- | --- | --- |
| Zaphod, g3 | the engine moon | 363, 538, 516 s | 363, 374, 549 s | 23 v 11 |
| Zaphod, g3 | the same | 276, 308, 417 s | 265, 276, 406 s | 0 v 26 |
| Demon's Den, g1 | moon 2 | 276, 298, 463 s | 364, 701 s, none | 37 v 0 |
| Piratical, g1 | moon 2 | 381, 403, 554 s | 208, 468, 586 s | 52 v 3 |
| Pax, g1 | moon 3 | 414, 606, 596 s | 327, 338, 574 s | 0 v 13 |
| Pax, g1 | moon 4 | 381, 489, 563 s | 197, 219, 511 s | 0 v 38 |
| Demon's Den, g1 | moon 2 | 243, 330, 396 s | 341, 341, 396 s | 34 v 7 |
| Demon's Den, g1 | moon 0 | 176, 285, 361 s | 143, 154, 285 s | 25 v 20 |

- The side whose land units are there first gets the moon in six of the eight. In one both came at once, and in one the moon stayed shared.
- In both games on Zaphod Harrow began an advanced factory, 3,600 metal, on the moon before its teleporter was finished, and no extractor for minutes. In the second game 13 landed units destroyed all of it at 470 s, and 49 land units stood at home.
- On Annihilator, which has no moon with engines, `g3` had the larger economy in both recorded games: 86 extractors against 61 and against 80 at 1,000 s.

**Is a game in the client like a headless one?** The two kinds had looked different: in 24 recorded games Harrow had 3 extractors more than Q-Uber at 600 s, and in es2 and es3b 10 fewer. The files and both personalities are the same in both (compared by hash). Two other things explain it. Half of the recordings are on Annihilator, and es2 and es3b also count the changes that hurt. The recorded versions themselves, `g1`, `g2`, `g3`, `f1`, and `x10`, in 96 headless games:

| Maps | Headless at 600 s | Headless at 800 s | Recorded at 600 s | Recorded at 800 s |
| --- | --- | --- | --- | --- |
| Annihilator | +2 ±4 | -3 ±7 | +3 ±4 | -1 ±6 |
| Zaphod | 0 ±3 | -7 ±6 | +4 ±7 | +8 ±22 |
| The other five | -9 ±2 | -15 ±4 | +4 ±4 | +1 ±11 |

Extractors of Harrow minus Q-Uber's. On Annihilator and Zaphod the two agree. On the other five the recordings are 13 better at 600 s, nearly three standard errors, with ten recorded games. So a difference there is possible, and the next recordings are compared the same way.

**From the landing to the teleporter** (2027-01-01, 13 recorded games of `g1`, `g3`, and `g3g`, which is `g3` with `gate_ahead=1`; build 124763). Medians, for planets other than a home:

| | Harrow | Q-Uber |
| --- | --- | --- |
| Launcher begun | 175 s | 87 s |
| First unit on another planet | 286 s | 208 s |
| From the first fabber on a planet to its teleporter, `g1` and `g3` | 108 s (7 landings) | |
| The same, `g3g` | 70 s (8 landings) | |
| The same, all games | | 11 s (18 landings) |

- Q-Uber began 12 of 19 planets with a teleporter, and four with an extractor. Harrow began 1 of 20 with a teleporter.
- Without `gate_ahead` the first fabber began a factory (8 of 8). With `gate_ahead=1` it began a power plant instead (9 of 12). In the two landings looked at more closely that took the lone fabber 43 and 54 s.
- The teleporter's entry stands above both. But a new base works out the room for two kinds of building at a time, about every two seconds (Queller docs, "A new base can't build everything at once"). Until it has come to the teleporter, that entry finds no room, and the fabber takes what does have room.
- This explains only a part of the lost moons. A lone fabber needs about 85 s for the teleporter itself. In the two games above, on Monday Night and Zaphod, the enemy's first land units came 11 and 33 s after the teleporter was begun, and the fabber died with it. Without the plant the teleporter would have been finished at about the time when they came, and the army would still have been at home.
- So Harrow has to land sooner, too. It lands 78 s after Q-Uber.
- `gate_ahead=2` is new: on another planet power waits for the teleporter, too, and so does the basic factory of `halley_first`. Extractors don't wait, as one takes 13 s. Planets on which no teleporter is ever built get no basic power or factory with it, so it has to be tested before it goes in.

**Six recorded games with `gate_ahead=2`** (`g5`, 2027-01-01, on Monday Night, Zaphod, and Demon's Den, to 1,100 s). `g5` is `g3` with `gate_ahead=2`, `halley_first=4 halley_hands=8`, and `doom_early=1`, which is new: the further advanced factories for the engines' builders as soon as the first one is finished, before any engine. Four changes at once show how they work, and not what each is worth.

- **The order is right now.** Of 12 landings 4 began with the teleporter, 8 with one extractor, and none with a factory or a power plant. The teleporter was begun 33 s after the landing at the median, against 70 s with `gate_ahead=1`.
- **Engines.** On three of the six engine moons an engine was begun, at 686, 746, and 881 s. In the six games of `g3g` it was on two, at 790 and 1,024 s. One game isn't the same map as another, so this is no measure.
- **The side that lands first still gets the planet** in most of these games. On Zaphod Harrow landed 98 s after Q-Uber in one game and lost the moon. On Demon's Den it landed 76 s after it on moon 0 and lost that.
- **A moon can be lost although Harrow was there first.** In the other game on Zaphod the teleporter stood from about 380 s on, and 19 to 47 land units stood at home. Q-Uber's fabber landed at 384 s and its first four land units came at 482 s. Harrow's army got no order to cross until then, and the teleporter fell at about 520 s. Land units cross only to a planet with an open request for them, and a finished teleporter of its own keeps that request closed until the known enemy there is strong enough (Queller docs, "TeleportLandToPlanet"). So a moon needs something of its own that holds until the army comes.
- **On Hell Raiser the two fabbers stood idle for 400 s.** At their landing place no site for a teleporter has room with the usual clearance. `gate_fits=N` is new: N more clearances for it.
- At 800 s Harrow has 22 extractors fewer than Q-Uber in the 12 games of `g3g` and `g5`, plus or minus 5, and at 400 s as many.

**Where the gap in income comes from** (2027-01-01, the first 60 whole games of ew1, metal a second by source, means of all versions):

| Time | Harrow | Basic extractors | Advanced | Q-Uber | Basic | Advanced | Built by its orbital fabbers |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 400 s | 161 | 161 | 0 | 149 | 116 | 0 | 30 |
| 600 s | 323 | 306 | 12 | 344 | 249 | 27 | 65 |
| 800 s | 483 | 403 | 74 | 584 | 399 | 91 | 91 |
| 1,000 s | 590 | 459 | 127 | 802 | 513 | 170 | 115 |
| 1,200 s | 674 | 468 | 200 | 1,069 | 610 | 295 | 157 |
| 1,500 s | 845 | 491 | 352 | 1,491 | 747 | 500 | 215 |

- Up to 600 s the two are even. From 800 s on Harrow's basic extractors stop growing, because its own home is full and the other planets are Q-Uber's. Q-Uber's grow on.
- Harrow's land army is as large as Q-Uber's at 800 s (16,200 against 18,100 metal) and 1,000 s (27,300 against 31,100), and most of it stands at home.
- So the planets in between decide the economy, and the time of the landing decides who gets them.

**The Exiles' launcher is late by a setting of Legion's.** `pad_soon=9 pad_sf=3`, a launcher only from nine extractors and three factories on, came into the Exiles' base with the other changes of Legion's series. It was never tested for the Exiles alone.

**The launcher's time, against an idle enemy** (2027-01-01). Zaphod, Monday Night, Pax, and Piratical, from both seats, 330 s. Base: `g3` with `gate_ahead=2`. Medians of the finished launcher, the first transport, and the extractors at 200 and 300 s. Differences below about 30 s aren't resolved with 6 to 8 games each.

| Launcher from | Priority | Helpers wanted | Launcher | Transport | Extractors |
| --- | --- | --- | --- | --- | --- |
| 9 extractors, 3 factories (Legion's setting) | 871 | 0 | 189 s | 202 s | 9, 14 |
| 9, 3 | 995 | 3 | 183 s | 180 s | 8, 14 |
| 6, 2 | 871 | 0 | 165 s | 174 s | 10, 16 |
| 6, 2 | 995 | 0 | 226 s | 236 s | 8, 15 |
| 6, 2 | 995 | 3 | 200 s | 210 s | 9, 13 |
| 4, 1 | 871 | 0 | 164 s | 178 s | 9, 13 |
| 4, 1 | 934 | 0 | 186 s | 196 s | 10, 18 |
| 4, 3 | 995 | 3 | 160 s | 179 s | 8, 12 |
| 4, 2 | 995 | 0 | 135 s | 145 s | 7, 11 |
| 2, 1 | 995 | 0 | 110 s | 110 s | 6, 10 |

- A launcher before about 160 s costs extractors. Asking for helpers doesn't bring it forward.
- **2 extractors and 1 factory is too early.** In a recorded game against Q-Uber on Zaphod it was begun at 77 s, and the first fabber began a teleporter on the next planet at 188 s. The home teleporter came at 99 s, as soon as the launcher stood. Both, with four transports, took the metal of the first two minutes: 6 extractors at 276 s against 11. So the home teleporter should wait for the one on the other planet (`gate_any=1`).

**The home teleporter second** (2027-01-01). The same bench to 480 s with `gate_any=1`, where the home teleporter waits until one is begun on another planet. Medians over the four maps, both seats.

| Launcher from | Priority | Launcher | First and second teleporter | Extractors at 200, 300, 400, 470 s | Metal/s then |
| --- | --- | --- | --- | --- | --- |
| 9 extractors, 3 factories | 871 | 174 s | 347, 386 s | 10, 16, 24, 32 | 50, 80, 120, 160 |
| 6, 2 | 871 | 173 s | 326, 424 s | 10, 16, 26, 34 | 50, 82, 130, 172 |
| 4, 1 | 871 | 150 s | 340, 405 s | 8, 16, 24, 26 | 42, 78, 120, 132 |
| 4, 1 | 995 | 154 s | 354, 381 s | 8, 12, 22, 30 | 38, 62, 110, 150 |

- An earlier launcher doesn't bring the first teleporter forward, and it costs extractors. The first transport has to be built, loaded, and flown in any case.
- Six extractors and two factories are at least as good as nine and three, so that is what the next series tests.

**Hell Raiser takes no teleporter at the usual clearance, and a hovering fabber often can't build there** (2027-01-01). One fabber put by the script at each of 12 places of the moon at 40 s, against an idle enemy, 200 s, four clearances in the list (`gate_fits=3`).

| Fabber | Teleporter finished by 200 s | `CanFindPlaceToBuild` passed hundreds of times and nothing was built | Other |
| --- | --- | --- | --- |
| Flying | 5 of 12 | 0 | 6 where it passed once, so probably still at work, 1 without room |
| Hovering | 3 of 12 | 8 | 1 without room |

- With a `buffer` of 4, the only one until now, there was no room at any place. With 2 there was room for 22 of the 24.
- At eight places the test passed for the hovering fabber at every check, and the AI gave it nothing else to do. Three places, all of them 600 from the first, worked. The missing route to the middle of a site ([gap G76](documentation-gaps.md)) would explain all eight: 4.9 to 5.1 passes in each second of game time mean that the task did find a site (read on 2027-01-02). The twelve places are one point and eleven more at 200, 400, and 600 from it, and all eight are within 400. So this doesn't say how often it happens on the moon.
- So the list of clearances is now 4, 2, 1, 0, and `gate_fits=1` adds the 2.
- In the recordings Q-Uber's hovering fabbers stood idle there too.

**The army that stays at home while the next planet is lost** (2027-01-01). Headless games of `g3` with `gate_ahead=2` against Q-Uber to 900 s, with every answer about land requests logged (`probe=1`), one game on each map:

| Version | Zaphod | Monday Night | Pax |
| --- | --- | --- | --- |
| with three gun towers at the teleporter | teleporter on Beta at 424 s, lost at 563 s, never more than one fighter there | Bacon held from 560 s, Hotshot and Money Ball lost with their teleporters standing for 150 s and 60 s | Petram and Imperator held, with no more than 4 extractors |
| with a radar there (`gate_eye=1`), the home teleporter second | on Beta at 480 s, lost at 673 s, no fighter there, 40 or more at home | Bacon and Money Ball held, 32 extractors on Money Ball | Imperator held, 10 fighters and 24 extractors |
| and `cross_off=8` | Beta held to the end, 40 fighters and 24 extractors | Bacon held, Money Ball lost at 696 s | Imperator held, 40 fighters and 32 extractors |

On Piratical all three versions still had their base on Clew and the one on Port Royal at 900 s.

- In the recorded game on Zaphod before these, the base on Beta fell at 700 s to about 50 land units. Harrow had about 130 at home then, and a teleporter at both ends.
- `Crossing Now` wants 1.5 fighters at home for each extractor, so 36 to 48 of them. `Crossing` wants a home planet with no enemy on the ground, and one landed fabber is an enemy on the ground.
- `cross_off=8` sends groups of eight from a home with walls, unless an enemy army is near the base. Legion's series had it at +0.9% and it went out, because few planets asked for units there. With a radar at the teleporter they ask as soon as the enemy lands.
- The home teleporter was finished at 333 to 372 s, and as late as 500 s when it waits for the other one. Nobody can cross before.

**What tells the winner early** (76 whole games of ew1, 10 won and 61 lost): the chance that a won game has the larger value than a lost one.

| At | Income | Standing metal | Land army |
| --- | --- | --- | --- |
| 700 s | 0.91 | 0.80 | 0.84 |
| 900 s | 0.93 | 0.86 | 0.78 |

**Series es4: the first 900 s on separate starts, written before its first game** (2027-01-01). Base: `g1` with `tank`, as in ew1. The seven maps, 16 versions, 112 games, each stopped at 910 s.

| Change | Settings |
| --- | --- |
| `gate` | `gate_ahead=2 gate_fits=1`, on another planet the teleporter before everything else, with a second clearance |
| `any` | `gate_any=1`, the home teleporter once one is begun elsewhere, and not as soon as the launcher stands |
| `eye` | `gate_eye=1`, a radar beside the first teleporter |
| `off` | `cross_off=8`, groups of eight leave a home where the enemy doesn't live |
| `guns` | `gate_guns=3`, three small gun towers beside the first teleporter |
| `pad` | `pad_soon=6 pad_sf=2`, the launcher from six extractors and two factories on, from nine and three |
| `first` | `halley_first=4 halley_hands=8`, on a moon with engines a basic factory and four fabbers before the advanced factory |
| `land` | `ferry_land=0`, only flying fabbers in the first transports |

- **Read:** the lead in income, ln(Harrow's / Q-Uber's), the mean at 800 and 900 s. 1.5 SE or more above zero goes into the base of the next whole games, 0.5 to 1.5 becomes a factor there, and less stays out. A change that costs 1.5 SE or more of the standing metal doesn't go into the base.
- This screen can't show more wins. Whole games decide.
- `gate`, `any`, `off`, and `pad` act before the mark of a shared start can stand, so what goes in has to pass on shared starts too.

**Result of ew1** (112 whole games, 2027-01-01; those that were void for lack of memory were played again): Harrow has 18 of 112 points, **16%**.

| Change | Score | Standing metal at 1,000 and 1,800 s | In? |
| --- | --- | --- | --- |
| `twin` | +5% ±6 | +0.02 ±0.12 | no, played again from the other seats |
| `rout` | +4% ±6 | +0.10 | no, played again from the other seats |
| `orbit` | +2% ±6 | +0.08 | no |
| `hands` | -2% ±6 | +0.14 | no |
| `top` | -2% ±6 | -0.10 | no |
| `gate` | -4% ±6 | +0.06 | no |
| `field` | -4% ±6 | -0.07 | no |
| `anti` | -4% ±6 | -0.01 | no |

By map: Piratical 4 of 16, Demon's Den 3.5, Annihilator and Pax 3, Zaphod 2.5, Gaf and Monday Night 1. So no map stands out, and the maps with engines (18%) are hardly better than the two without (13%).

- **Two engines or Catalysts:** 11 of the 56 games with `twin` had two finished, and 10 of the 56 without. They brought 7.5 and 3 points.
- Q-Uber finished an engine of its own in 20 of the 80 games on the five engine maps, and Harrow lost 16 of those.
- `g1`'s 55% in ten games was luck.

**Result of es4** (112 games to 900 s, none void, 2027-01-01): the chance that the sides' standing metal gave Harrow at ten minutes is 42%, as before.

| Change | Income at 800 and 900 s | Standing metal | Next |
| --- | --- | --- | --- |
| `off` | +0.15 ±0.08 (1.8 SE) | +0.08 ±0.08 | into the base of the next whole games |
| `any` | +0.05 ±0.08 (0.6 SE) | +0.01 ±0.08 | a factor there |
| `first` | +0.01 ±0.08 | +0.01 | out |
| `pad` | 0.00 ±0.08 | -0.06 | out |
| `eye` | -0.08 ±0.08 | +0.02 | out |
| `guns` | -0.08 ±0.08 | -0.07 | out |
| `land` | -0.09 ±0.08 | -0.06 | out, the transports stay as they are |
| `gate` | -0.16 ±0.08 (-1.9 SE) | -0.06 | out |

- `off` is the change that had shown the same in the games with a land request: groups of eight leave a home that nobody attacks, instead of waiting for twenty.
- `gate` is the surprise. The teleporter before everything else on the next planet looked right in the recordings, and it costs 79 metal a second at 800 s (420 and 498). The teleporters do stand earlier (2.0 and 1.4 at 500 s), but the factories there wait: 5.8 and 7.2 at 500 s, with 15 and 21 basic fabbers, and at 800 s 42 basic extractors instead of 56.
- With eight changes, one is expected to pass 1.8 SE by luck in about one series of four. `off` had shown up before in other games, which is why it counts for more than that.

**What the gate needs.** It asks for 60% over 64 games, 36 on shared starts and 28 on separate ones. Shared starts stand at 56 to 59%. With that, separate starts have to bring about 17.5 of 28, which is 62%, and not only the 50% that the gate names for them.

**The limit for the Exiles on Orbital maps, set before gr1, es4, and the next whole-game series have a result** (2027-01-01): these three are the last ones from this base. If the best combination of their changes stays below 40% on separate starts in whole games, by the sum of the effects and by its own games, the Exiles are parked as Legion is, and the improvement rounds begin with what was learned.

**How fast both sides grow when nobody stops them** (2027-01-01). A new bench: the seven maps with separate starts, an idle enemy behind 54 gun towers and 14 anti-air towers that the script puts round its Commander, one seat, 900 s. Without the towers Harrow's army landed and won at 623 to 1,209 s, before any engine was begun. `g1` with `tank` and Q-Uber, 7 games each, one for each map:

| At | Harrow: metal/s | Q-Uber: metal/s | Extractors, basic and advanced | Advanced fabbers |
| --- | --- | --- | --- | --- |
| 200 s | 55 | 44 | 11, 0 / 9, 0 | 0 / 0 |
| 400 s | 130 | 144 | 26, 0 / 26, 0 | 0 / 0 |
| 600 s | 269 | 384 | 52, 1 / 57, 5 | 1 / 4 |
| 800 s | 476 | 730 (6 games) | 78, 6 / 101, 14 | 5 / 9 |

Metal that Harrow has put into each kind of thing by 600 and 800 s, in thousands: land army 8 and 25, Umbrellas 6 and 10, basic fabbers 10 and 15, land and air factories 6 and 10, advanced factories 4 and 7, advanced fabbers 3 and 10, advanced extractors 1 and 8, power 14 and 25.

- Harrow's income at 400 s is nearly as large as Q-Uber's, and then it spends on an army, Umbrellas, and fabbers that nothing asks for. An advanced extractor costs 1,300 metal and pays that back in 130 s.
- It can't show what the army and the Umbrellas are worth against an enemy. Two things make it useful all the same: games take 80 s, and their spread is small.

**The same bench for the released factions** (2027-01-01): release 1.2.0 and Q-Uber of each faction, against an idle enemy behind 54 laser towers and 14 anti-air towers of the base game, the same seven maps, one seat, 42 games, 900 s. Metal a second, Harrow / Q-Uber:

| At | MLA | Legion | Bugs | Exiles (`g1` with `tank`) |
| --- | --- | --- | --- | --- |
| 300 s | 133 / 104 | 121 / 96 | 133 / 98 | 97 / 88 |
| 400 s | 212 / 166 | 163 / 165 | 209 / 145 | 130 / 144 |
| 500 s | 301 / 260 | 235 / 283 | 305 / 212 | 189 / 243 |
| 600 s | 386 / 406 | 357 / 439 | 432 / 350 | 269 / 384 |
| 700 s | 511 / 617 | 500 / 641 | 559 / 488 | 359 / 560 |
| 800 s | 674 / 819 | 630 / 800 | 704 / 662 | 476 / 730 |
| 890 s | 831 / 998 | 744 / 960 | 815 / 846 | 596 / 849 |

What stands at 800 s, Harrow / Q-Uber:

| | MLA | Legion | Bugs |
| --- | --- | --- | --- |
| Extractors, basic | 83 / 83 | 88 / 79 | 99 / 84 |
| Extractors, advanced | 5 / 15 | 1 / 17 | 0 / 5 |
| Advanced fabbers | 3 / 8 | 0 / 9 | 1 / 5 |
| Metal put into land armies so far | 36,000 / 23,000 | 82,000 / 18,000 | 96,000 / 31,000 |

- With every faction Harrow opens faster, has as many basic extractors, and then falls behind because its advanced fabbers and extractors come late or not at all. Legion is level at 400 s and behind after that, as the Exiles are.
- Harrow's order follows the faction's results: the Bugs, the strongest against Q-Uber, are behind last, and the Exiles and Legion, which fail on Orbital maps, first.
- This is no proof that an earlier advanced economy wins. Legion's `tech` raised its income in the screen and not its score. It shows where an improvement round has something to try, on maps where the enemy can't come by land.

**Screen gr1: growth without an enemy, written before its first game** (2027-01-01). Base `g1` with `tank`, the seven maps, 32 versions, 224 games to 810 s, 16 changes.

| Change | Settings |
| --- | --- |
| `push` | `adv_push=6`, a new option: until the first advanced factory stands, six fabbers help with it, whatever the energy store holds |
| `early` | `adv_mex=22`, the first advanced factory from 22 extractors on, from 34 |
| `army` | `rest_bank=0.9 rest_mex=0.3`, a smaller army at a quiet home, and more only when the metal store is nearly full |
| `umb` | `fort_umb=4 umb_rich=4`, four Umbrellas, from 14 and 16 |
| `fabs` | `fab_max=6 quiet_fab=24`, fewer basic fabbers, from 10 and 36 |
| `air` | `quiet_air=4 air_fab=4`, fewer air fabbers, from 12 and 7 |
| `hands` | `hands2=8`, more advanced fabbers, from 3 |
| `deep` | `deep_first=40 deep_first_n=8 deep_n=10`, advanced extractors before nearly everything else, eight at once |
| `more` | `adv_metal=0.05 adv_per=0.2`, more advanced factories |
| `orb` | `orb_lead=2 orb_mine=6 orb_n=2`, two orbital fabbers after the first transport |
| `plant` | `orb_plant=1 spot_ways=1`, geothermal plants, and a spot test for each way of moving |
| `gate` | `gate_ahead=2 gate_fits=1`, as in es4 |
| `any` | `gate_any=1`, as in es4 |
| `pad` | `pad_soon=6 pad_sf=2`, as in es4 |
| `emer` | `pw_em_n=6 pw_pri=875`, as in es2 |
| `guard` | `guard_all=90 anti_step=60`, anti-nukes from twice as many extractors on |

- **Read:** Harrow's income from extractors, the mean at 700 and 800 s, on a logarithmic scale. A change with 2 standard errors or more above zero goes into one package, `grow`. That package is one factor of the next whole-game series. Nothing goes into the base from this bench.
- es2 and es3b found next to nothing in the economy against Q-Uber, with standard errors of 6% of the income. This bench should have 3 to 4%.

**Result of gr1** (224 games, none void, 2027-01-01): no change reaches 2 standard errors, so `grow` is empty and ew2 has no factor from this bench.

| Change | Income from extractors, 700 and 800 s (±4.2%) | Basic / advanced extractors at 800 s, without and with | What it did |
| --- | --- | --- | --- |
| `plant` | +6.5% (1.5 SE) | 73, 9 / 77, 11 | |
| `umb` | +5.0% | 74, 9 / 76, 11 | |
| `fabs` | +5.0% | 74, 10 / 76, 10 | 44 basic fabbers and 35 |
| `army` | +3.8% | 75, 10 / 75, 11 | 115 fighters and 101: a small cut only |
| `more` | +2.3% | 74, 10 / 76, 11 | |
| `air` | +2.2% | 74, 10 / 76, 10 | |
| `any` | +1.2% | 74, 10 / 76, 10 | |
| `orb` | +0.8% | 77, 9 / 73, 11 | |
| `emer` | +0.1% | 76, 10 / 74, 11 | |
| `early` | -0.4% | 75, 11 / 75, 10 | nothing: the first advanced factory stands at 487 s without it and 512 s with it |
| `pad` | -1.3% | 75, 10 / 75, 10 | |
| `deep` | -2.6% | 76, 10 / 74, 11 | |
| `guard` | -2.7% | 75, 10 / 75, 10 | |
| `push` | -3.1% | 78, 9 / 72, 12 | the first advanced factory at 459 s, from 543 |
| `hands` | -3.7% | 77, 10 / 73, 11 | |
| `gate` | -6.1% (-1.5 SE) | 80, 10 / 70, 11 | as in es4 |

- **How it was read.** The tool's own figure, the lead over the other side, is no use here. It's held within ±1.5, and against an enemy without extractors it stands at 1.5 in nearly every game. So the rule's measure, Harrow's income from extractors, was worked out from the samples, with the map and the seat taken out. With the geothermal plants counted too, `plant` has 1.99 SE, which is below the line as well.
- **`early` tested nothing.** At a quiet home the first advanced factory may begin from 12 extractors on (`quiet_adv`), so `adv_mex` has no say there. What holds it back is the test `HaveEcoForAdvanced`, or what is ahead of it in the queue.
- **`push` is the real test of an earlier advanced factory:** it came 84 s sooner, and by 800 s it had brought three advanced extractors more and six basic ones fewer. The income was the same.
- So the economy can't be moved by these settings one at a time. Each one shifts metal from one kind of growth to another.

**Series ew2: the last whole games for the Exiles on separate starts, written before its first game** (2027-01-01). Base: `g1` with `tank`, and `cross_off=8` from es4. The seven maps, both seats, 8 versions, 112 games, a draw at 2,700 s.

| Change | Settings |
| --- | --- |
| `any` | `gate_any=1`, the home teleporter once one is begun elsewhere (es4: 0.6 SE of income) |
| `twin` | `doom_n=2 cata_n=2`, two engines or Catalysts at once (ew1: +5% ±6) |
| `rout` | `rout=12`, as in ew1 (+4% ±6) |

- **Read, for each change:** `twin` and `rout` by ew1 and ew2 together, each series weighted by its precision, and `any` by ew2 alone. 1.5 SE or more of the score goes in, and everything else stays out. There's no further round for what is undecided.
- **Read, for the limit:**
  1. The sum: what the base has in ew2 without any change, plus the effects that passed. Effects that didn't pass don't count, because the largest of several uncertain ones is mostly luck. Below 40% the Exiles are parked, and no more games are played.
  2. At 40% or more, that combination plays 28 fresh games, the seven maps twice from both seats. It needs 11.5 of 28 (41%). Its games in ew2 don't count for that, because it was chosen by them.
  3. Both have to hold. Then `off` and what else passed go to shared starts, before anything is frozen.
- **What to expect:** ew1 had 16%. `twin` and `rout` would bring that to 25% if both are as good as they looked, and es4 and gr1 have measured income, not wins. So the likely result is that the Exiles are parked.

**Result of ew2: the Exiles' target against Q-Uber is parked** (2027-01-02). All 112 games count: 24 won, 74 lost, and 14 drawn, 31 points, 28%.

| Change | ew1 | ew2 | Both | Standard errors |
| --- | --- | --- | --- | --- |
| `any` | | +7% ±7 | +7% ±7 | 1.0 |
| `twin` | +5% ±6 | +0% ±7 | +3% ±5 | 0.6 |
| `rout` | +4% ±6 | +5% ±7 | +4% ±5 | 1.0 |

- Nothing reaches 1.5, so the sum is the base alone: 22%, and 40% was asked for. Even all three effects together would bring it to no more than 36%.
- By map, out of 16: Monday Night 7, Pax 6.5, Demon's Den 6, Annihilator 4, Piratical 3.5, Gaf 2.5, and Zaphod 1.5.
- `off` stays in, as es4 decided.
- This base has the fault that zs2 found a day later: an empty energy spot stops new bases on the home planet. That isn't a reason to count the series again. The improvement rounds begin now for all four factions, and the repair is the first change in them. When a repaired version is played on separate starts for another reason and reaches 40%, the target is taken up again.

**Openings that stop growing** (2027-01-01). About 1 in 100 of Harrow's whole games has seven extractors or fewer at 300 s, and most of those are on Monday Night and Zaphod. 32 openings of `g7` on Monday Night, 400 s long, against an enemy that does nothing, with probe entries in the log, show the same cause as the pauses on Zaphod ([G73](documentation-gaps.md)):

| What Harrow's bases on the home planet had | Time in the log | New bases there |
| --- | --- | --- |
| An empty metal spot | 442 s | 488 |
| No empty metal spot, but an empty energy spot | 213 s | 1 |

- 14 of the 32 openings got into the second state, soon after the first orbital launcher, and most stayed in it. Eight of them had 8 to 16 extractors at 300 s and the same number, or one more, at 395 s. The others grew by about half in that time.
- In gr1 `plant` was worth +6.5% (1.5 standard errors) over seven maps. Only some home planets have such a spot, so a series on those maps is the right test.

**Series pl1, written before its first game** (2027-01-01). Three versions, the maps Monday Night, Zaphod, Annihilator, and Piratical, both seats, six games each, 144 games to 700 s against the idle enemy behind towers:

| Version | Settings |
| --- | --- |
| `g7` | the base |
| `p1` | `orb_plant=1 orb_plant_lo=2`, an orbital fabber that builds the plant, with two helpers or more |
| `p2` | `orb_plant=1 orb_plant_lo=0`, the same without a fewest number of helpers. The Exiles' basic fabbers can't help with the plant, and by [G75](documentation-gaps.md) a minimum holds them back |

- **Read:** Harrow's metal income from extractors and plants on a logarithmic scale, the mean at 400, 550, and 700 s, with the map and the seat taken out.
- **In:** the better of `p1` and `p2`, if it has 2 standard errors or more over `g7`. It goes into the version after the one that plays Absurd now, and that version is checked again like any other.

**pl1: not in** (all 144 games counted). `p2` has +8.6% ±7.4, 1.2 standard errors, and `p1` +0.3% ±7.4. In metal/s, the mean at the three times:

| Map | `g7` | `p1` | `p2` |
| --- | --- | --- | --- |
| Annihilator | 186 | 240 | 242 |
| Zaphod | 165 | 169 | 198 |
| Piratical | 219 | 195 | 213 |
| Monday Night | 192 | 165 | 179 |

The plant seems to pay on Annihilator, and not on Monday Night, where most of the stalled openings are. So one orbital fabber that comes after the launcher isn't the answer to those. `p2` stays an option for the next round against Q-Uber, where a longer series can tell.

Until PR #40 `orb_plant_lo` was 2 where it isn't given, also in `x9`, `x10`, `es1`, and `gr1`. One orbital fabber can't have two helpers, so those games can have measured the plants too low. It's 0 now.

**The MLA's home planet stops, too, later on** (2027-01-01). Any fabber of the base game can build the geothermal plant, and Harrow has an entry for it, from six extractors on. But its priority is below extractors, power, and factories. One logged growth game on Annihilator (`pg1`, the idle enemy behind towers, stopped at about 800 s to free memory): from 450 s on the only empty spot at home was an energy spot for about two thirds of the time. In that state Harrow founded 3 bases in 28 s of the log's time, and before it 34 in 50 s.

`geo_open=934` adds an entry just above the extractors for a base without a free metal spot. A series on the growth bench decides about it.

**Series gm1, written before its first game** (2027-01-01). `g7` and `mo1` (the same with `geo_open=934`), MLA, the seven Orbital maps with separate starts, both seats, four games each, 112 games to 810 s against the idle enemy behind towers.

- **Read:** Harrow's metal income from extractors and plants on a logarithmic scale, the mean at 600, 700, and 800 s, with the map and the seat taken out.
- **In:** 2 standard errors or more over `g7`. Between 1 and 2, the series is played once more, and both halves together need 2. Below 1 it's out.
- If it goes in, it becomes part of the MLA's next version. The released one stays as it is until that version has passed its own games.

**Result: played once more.** All 112 games count. `mo1` has +6.9% ±5.6 more metal income than `g7`, 1.2 standard errors. From extractors alone it's +7.6% ±6.6. The mean income of the two in metal per second:

| Map | `g7` | `mo1` |
| --- | --- | --- |
| Annihilator System | 563 | 545 |
| Demon's Den System | 690 | 694 |
| Gaf System | 656 | 699 |
| Monday Night System | 630 | 632 |
| Pax | 577 | 568 |
| Piratical System | 459 | 522 |
| Zaphod System | 420 | 582 |

Most of the difference is on Zaphod, and four of the seven maps show almost none. The second half (`gm2`, the same 112 games again) waits until the counted games are over, because both need the computer's memory.

**Result of both halves: out** (2027-01-02). `gm2` alone has +4.7% ±2.9. Both together, 224 games, have +5.8% ±3.1, which is 1.85 standard errors, and the rule asks for 2. `geo_open` stays an option.

- A part of it isn't the plant. In one game of `g7` on Zaphod nothing grew after 120 s: three extractors, six fabbers, and the Commander without work until the end at 810 s. No other game of the 224 did that.

**Openings that stand still** (2027-01-02). That game isn't alone. Of 3,522 openings of Harrow in all saved games of 420 s or more, 15 had seven extractors or fewer at 420 s and at most one more than at 150 s. Q-Uber had 5 of 2,538. Zaphod's first seat has seven of them, most with the Exiles.

- **The cause, in one logged opening of the Exiles there** (`zs1`, build 124763): three extractors on four small bases, and one of those bases also has a free energy spot. Such a base keeps the AI from founding the next one (gap G73). Nothing of Harrow's fills the spot then: the base game's plant waits for six extractors, and the Exiles' launcher, which makes the only fabber that can build the plant, for nine. So it lasts to the end of the game.
- **The repair, version `p3`:** the plant (`geo_stuck=3`) or the launcher (`exiles.pad_stuck=3`) already from three extractors on, if the base has no free metal spot and the store is more than 60% full. `exiles.orb_plant=1` makes the fabber and builds the plant. The rest is `lbe1`.

**Series zs2, written before its first result:** 30 openings each of `lbe1` and `p3`, the Exiles on Zaphod's first seat, to 600 s against the idle enemy behind towers. Then both on the seven maps with separate starts, both seats, four games each, 112 games to 810 s, read as in gm1.

- **In:** none of `p3`'s 30 openings has fewer than ten extractors at 600 s, and on the seven maps its income isn't lower than `lbe1`'s by more than one standard error. It repairs a fault, so it doesn't have to gain anything on average.

**zs2: the first half is passed, and the fault is far more common than the stalled openings** (2027-01-02). Most of these games have it: once a base on the home planet has the free energy spot, `lbe1` founds no base there any more, and grows on other planets only. Means of 30 games each:

| Version | Bases founded on the home planet | Elsewhere | Extractors at 300 s | At 600 s | Fewest at 600 s |
| --- | --- | --- | --- | --- | --- |
| `lbe1` | 18.0 | 18.6 | 14.0 | 36.4 | 4 |
| `p3` | 30.1 | 15.7 | 13.0 | 39.7 | 14 |

- In 22 of `lbe1`'s 30 games the last base at home was founded before 400 s. All of `p3`'s games still founded some at 570 s or later.
- The plant comes late: at 450 s or so, in six games not before 600 s. The launcher stands at about 180 s. The orbital fabber costs 1,300 metal and is ready between 210 and 560 s. In the games where it's late, the launcher had begun a satellite before the spot counted.

**The second half: the repair goes in** (`pl2`, 2027-01-02, all 112 games count). `p3` has 19.6% ±8.6 more metal income than `lbe1` at 600 to 800 s, 2.3 standard errors. It was allowed to lose one. Metal per second, and the bases founded on the home planet:

| Map | Income, `lbe1` | Income, `p3` | Home bases, `lbe1` | Home bases, `p3` |
| --- | --- | --- | --- | --- |
| Annihilator System | 233 | 339 | 28 | 42 |
| Demon's Den System | 474 | 468 | 40 | 46 |
| Gaf System | 287 | 341 | 34 | 39 |
| Monday Night System | 258 | 314 | 19 | 31 |
| Pax | 353 | 392 | 45 | 45 |
| Piratical System | 305 | 425 | 30 | 43 |
| Zaphod System | 283 | 346 | 33 | 42 |

- **The 19.6% says too much.** It's a mean of logarithms, as the rule for this bench asks, and two games of `lbe1` that stood still at three bases to the end weigh most in it. By plain means `lbe1` has 356 metal/s and `p3` 396, which is 11% more, ±6. So the gain is mostly that the bad games are gone: 5 of `lbe1`'s 56 games have less than 200, and one of `p3`'s. The table above has means of logarithms too. The rule is met either way. Another session found this when it counted the same logs again.
- The plant was built in 27 of `p3`'s 56 games. On Pax no game needed one.
- `p3` is the base for the improvement round of all four factions. For the base game's army it only adds the same way out to the plant's entry, and nothing changes for Legion and the Bugs.
- The survey is played with `p3` in place of `lbe1`, decided before Harrow's first game in it. It looks for holes, and this one is known.

### The Exiles against Absurd

Under the rules of 2027-01-01 the Exiles can be released against Absurd alone, so that target comes first. `ew2` against Q-Uber is paused after 50 valid games of its 112. Nobody has read it, and it goes on later by its own rule.

**The check before the counted series, written when 4 of its first 32 games had ended (2 wins, 2 losses).** The version is `g7`: `g1` with `tank` and `cross_off=8`, the base of `ew2`. It plays development maps, both seats, both sides Exiles, to 60 minutes:

| Type | Maps | Games |
| --- | --- | --- |
| Orbital | the 16 maps of `space` and `space2` | 32 |
| Hybrid | `hybrid12` | 24 |
| Land | `land24` | 48 |

- **Go on** if the three types average 65% or more and none is below 55%. Then the version is frozen and tagged, and plays the 60 games of step 1. At those scores it would pass more often than not, and a series can be played only once for each version.
- **Otherwise** the weakest type gets improved first, and a changed version is checked again.

**The check is passed** (2027-01-01, build 124763, five Orbital games stopped for memory and played again):

| Type | Won-lost-drawn | Score |
| --- | --- | --- |
| Orbital | 23-6-3 over 32 | 77% |
| Hybrid | 22-2 over 24 | 92% |
| Land | 42-4-2 over 48 | 90% |

In the 14 Orbital games with separate starts it's 8-3-3, 68%. The losses are on Annihilator (2), Zaphod, EVAK, Styx, and Duelist System, and two of the three draws are on Gaf.

**Version lbe1 is the one that is frozen**, not `g7`. Its Exiles have every entry of `g7`. Its MLA, Legion, and Bugs are the ones of release 1.2.0 (`lb8`) again, where `g7` had the settings that Legion got in `lb15`, and "Crossing Rest" for the Bugs too. The only differences that are left between those three and `lb8` are in unit filters that none of their units meets: planet engines, which only the Exiles build, and the Meerkat.

- Legion's settings of `lb15` were no better in counted Orbital games (45% and 55%) than `lb8`'s (50% and 52%). They come back with Legion's own next round, and are at the tag `lb15`: `sting=4 adv_lo=5 army_top=1200 ferry_won=3 won_top=300 cross_in=1 cross_rest=12 beach=3`.
- **Known, and left for the next version:** the anti-nuke that guards the Exiles' planet engines has a lower priority than the engine. So it waits while an engine has fewer than eight helpers, and one missile can destroy the engines that stand.
- So this release changes nothing for the three factions, and their re-checks only ask what the new build did. A target that fails falls back by the rule, and the release doesn't wait for it.

**Before its counted series: the second half of the Orbital games.** The conditions of 2026-12-30 ask for 64 Orbital games before the counted series of any faction, 60% or more, and 50% with separate starts. `lbe1` plays all 64: the 16 maps from both seats, twice. That needs 38.5 points, and 14 of the 28 with separate starts. If either is missed, no counted series is played with this version.

**Changed at 13:53 UTC, when 12 of these games had ended with 10 points.** The plan had been to count `g7`'s 32 games too, because the Exiles' entries are the same. But those games were the reason to freeze this version, and the conditions ask for a fresh run. With them `lbe1` would have needed only 14 of its own 32 points. A review of PR #40 found this.

**The Orbital milestone is passed:** 53.5 of 64 points (51-8-5), 84%, and 22.5 of 28 with separate starts, 80%. Five games of the second half were stopped for memory and played again. Harrow won 2 of 4 on Roc and on Zaphod System, and 1 of 4 on Gaf System with two draws. On every other map it has at least three points of four.

**What follows it, written before its first game.** All of it is `lbe1` on build 124763, against Queller v5.30.2 and the base game with AI Bugfixes 3.1.4. The faction mods are Legion 1.35.2, Bugs 1.41, and Exiles 0.8.6, compared file by file with what Community Mods has.

1. The counted series of the Exiles against Absurd, step 1: 60 games, 60% overall and 50% on each map type.
2. The re-checks of the six targets of release 1.2.0, 60 games each, because the build changed: MLA step 4 against Absurd and step 2 against Q-Uber, the Bugs step 4 and step 3, and Legion step 1 against both.

If the Exiles don't pass, the re-checks are played all the same. They stand for the next version too, as long as it leaves the entries of those factions as they are.

**The Exiles pass step 1 against Absurd** (2027-01-01): 54 of 60, 90%. Land 19-1, Hybrid 18-2, and Orbital 17-3. Each lost game is on a map that Harrow won from the other seat: The Ardennes, Disparity, Hopper, Backbone, Ulmost, and PAX Frontier.

**In the real client** the packaged `lbe1` played Absurd on Bulkhead, Aquilaris, and Snowball from both seats, and won five of six. It lost Aquilaris from one seat. These games aren't counted.

**To try after release 1.3.0** (2027-01-02). Nothing of this is tested:

- **The Exiles' walls where both sides start on one planet.** With `near.flag_won=0` the two lasting conditions for the walls go, and so does the one that stops them once the storage that marks a shared home stands. `AloneOnPlanet` can pass for a moment while the enemy lands again and again, and one such moment is enough to build a wall, after which the AI takes the planet for its own. The setting came with the base from Legion, where series shb gave it +14% ± 8, and part of that is luck: it's the best of 16 versions.
- **Slower new bases, `exp_delay` above 0.** Harrow has no delay, and had 3 to 19 bases on the moon of the bench. With many bases a hovering fabber stalls at many more places, and a land fabber at hardly more (`documentation-gaps.md`, G76). So the Exiles and every other faction with hovering fabbers could gain, and only the fabber's time. All four factions share the personality, so every one of them has to be checked. The setting has been in a list of options once (45 s), without a series of its own.
- **The anti-nuke above the planet engine** for the Exiles, as named above.

## Settings of the recent versions

These are the arguments for `tools/build.py` as it was at commit `6cfe7f9`, where the defaults are `absurd-1` and anything not named keeps its default.
The scripts that read the game logs for this page are at that commit too. Commit `9f0d5cb` has every option of the series after m1, with m1 as the defaults.
The tag `m2d` has every option of the series after m2b, with m2c as the defaults. Since then, `build.py` holds only the options in use, and its defaults are version m2d.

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
- **p7:** p4 a, and then any of:
  - `Mex`: `dc_fac=2 deep_com=5 dc_m=0`
  - `Fleet`: `fleet_min=2 fleet_pool=3`
  - `Tower`: `tower=0.05 flak=0.1 flak_n=1`
  - `AirFab`: `air_fab=2 dive=4 wet_fab=3`
  - `AdvLate`: `adv_mex=14`
- **p8h:** p4 a and `fleet_min=2 fleet_pool=3 tower=0.05 flak=0.1 flak_n=1 adv_mex=14`, and then any of:
  - `Ship`: `frig=0.15 subs=0.4`
  - `Works`: `fac_per_mex=0.35 fac_hot=0.6`
  - `Power`: `pw_mex=0.42 pw_cap=0.75`
  - `Shore`: `shore=6 shore_fac=2`
  - `Later`: `adv_mex=20`
- **p8o:** p4 a and `fleet_min=2 fleet_pool=3 tower=0.05 flak=0.1 flak_n=1 adv_mex=14 won=0.35`, and then any of:
  - `Early`: `pad_mex=12`
  - `Sky`: `pads=2 fleet_sky=30`
  - `Yard`: `yard=1 lasers=6`
  - `Cannon`: `won_cannon=2 recon=1`
  - `Hold`: `won_hold=40`
  - `Follow`: `step2=1`
  - `Expd`: `expd=10`
  - `Away`: `com_away=1`
- **p9g:** p4 a and `fleet_min=2 fleet_pool=3 tower=0.05 flak=0.1 flak_n=1 adv_mex=20 shore=6 shore_fac=2`, and then any of:
  - `Later`: `adv_mex=28`
  - `Ships`: `sea_r=0.6 sea_max=8 shore=4`
  - `NoTow`: `tower=0 flak=0.04`
  - `Fabs`: `fab_early=8 fab_max=14`
  - `NoRaid`: `raid=0`
  - `Big`: `att_min=20 att_mid=40`
  - `NoBomb`: `bombers=0 air_more=0.2`
  - `Power`: `pw_mex=0.42 pw_cap=0.75`
- **p10o:** p4 a and `fleet_min=2 fleet_pool=3 tower=0.05 flak=0.1 flak_n=1 adv_mex=20 shore=6 shore_fac=2 won=0.35 won_cannon=2 recon=1 raid=0`, and then any of:
  - `Silo`: `won_silo=3`
  - `Hold`: `won_hold=40`
  - `Sky`: `won_sky=60`
  - `Beam`: `won_yard=2 lasers=10`
  - `Shld`: `won_shield=2`
  - `Guns`: `won_cannon=5`
  - `Crowd`: `crowd=1`
  - `Later`: `adv_mex=28`
- **p11o:** p10o's base with `adv_mex=28 gate_any=1 step2=1`, and then any of:
  - `Gate`: `gate_any=2`
  - `Step`: `step2=3`
  - `Two`: `settle_n=2`
  - `Crowd`: `crowd=1`
  - `Back`: `pads=2`
  - `Deep`: `hands2=4 deep_n=5`
  - `Lean`: `fac_per_mex=0.3 fac_hot=0.6`
  - `Hold`: `won_hold=40`
- **p10g:** p9g's base with `adv_mex=28 raid=0`, and then any of:
  - `Bank`: `adv_bank=0.5`
  - `Lead`: `adv_lead=0.6`
  - `Full`: `adv_full=10`
  - `Small`: `att_min=8 att_mid=20`
  - `Free`: `fab_free=5`
  - `Works`: `fac_per_mex=0.6 fac_hot=1.2`
  - `Nerve`: `neural=1.0`
  - `Mix`: `spark=0.6 gren=0.15 inferno=0.2`
- **m1, the first version for all three map types:** p10g's base with `Free`, `Nerve`, and `Mix`, p11o's `Gate` and `Crowd`, `step2=1 won=0.35 won_cannon=2 recon=1`, and
  `cross2=0`.
- **m2a, the first version to reach 60% against Q-Uber on Orbital maps:** `mine_buf=0 mine_area=1 hold2=5 hands2=4 deep_n=5 att_min=3 beh_band=1.2
  beh_host=2 stand=1 fab_early=4 fab_free=4 fab_max=8 air_fab=3 dive=5 eyes=1 eyes_land=0 lake=0.1 blue=3 blue_fab=2 sea_fab=3 step2=0 umb=0.25 umb_max=4
  ferry=2 pad_soon=6 pad_sf=2 gate_mex=8 gate_any=1 cross_go=20 cross_min=3 fac_per_mex=0.3 fac_hot=0.6 orb_fab=0 settle_n=0 gate_first=1 cross_keep=1.5`
- **m2b:** m2a and `first=tank deep_com=0 lend=0.5 late_m=0.4 late_mex=8 fac_alone=0.45`
- **m2d:** the defaults at the tag `m2d`, which are m2c's, and `umb_sky=1 umb_com=4 quiet=0.15 quiet_army=6 quiet_mex=6 rest_army=15 rest_mex=0.6 rest_fac=5 quiet_fab=36 quiet_hands=4 quiet_mine=14 far_mine=16 ferry=4 yard_max=6 yard_bank=0.2 yard_fab=3 lasers=40 escort=3 pads=3 laser_go=10 laser_home=1.0 rest_air=1 quiet_com=10 anti_all=45 quiet_adv=12 quiet_bombs=14 volley=spark cannon_all=12 rest_bank=0.4 umb_rich=16 sky_rich=120 yard=1 yard_mex=40 rich_mex=40 umb_mex=16 mine_up=60 quiet_com_hi=30 anti_n=2 anti_wide=1 quiet_cannon=12 cannon_rich=40 cannon_crews=3 gate_any=2 ferry_tank=1 ferry_safe=80`
