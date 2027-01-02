# Lessons

What Harrow's test games taught about play: units, factions, maps, and what wins. How the game's AI engine works isn't here. That belongs in the
[Queller AI documentation](https://github.com/Quitch/Queller-AI/tree/develop/docs), and what was missing there is in [documentation gaps](documentation-gaps.md).

## How to read it

- Each lesson is from AI against AI, with the same faction on both sides unless it says so. The opponent is Queller's Q-Uber or the base game's Absurd, and the builds are 124757 to 124763.
- **Tested** means a series of games with and without the change. **Seen** means that it was counted or watched in games that were played for something else, so there can be another cause.
- A lesson holds for an AI that plays like Harrow does. A change that lost here can win in another design.
- The full results, with their errors, are in [testing](testing.md). Search there for the name in brackets.

## Opening and economy

- **Ten minutes decide most games.** The state at 600 s puts a won and a lost game in the right order 93% of the time on Land and Hybrid maps, and 82% on Orbital maps. Extractors weigh most on Orbital maps, the army on the others.
- **Extractors before everything else helps some, and not all. Tested.** For the Exiles on Hybrid maps, extractors above land and naval factories gave +14 points in the chance to win (fe15). On separate starts the base game's faction had 38.7 of them at 510 s with extractors above everything but emergency power, against 28.0, but whole games with that economy went 4-8 (t4). It gained nothing on Land and Hybrid maps, and neither did the Bugs or Legion on Orbital maps (-5% and -0.7%, both within the error). Only one or two spots are open at a time, so it takes few fabbers from other work.
- **The cure for an empty energy store differs by faction. Tested.** For the base game's faction all three ways to build more power lost or did nothing (s2). What uses less energy won: helpers that stop while the store is below half, and no advanced extractors for the Commander. More plants helped the Exiles (+11% ±5 for 0.7 for each extractor, not 0.55; fe22) and, together with more air fabbers, Legion (+12% ±9; fl6). Fewer plants cost the Bugs 11% ±10 (fb2).
- **An early advanced factory loses on most maps. Tested.** At 16 extractors instead of 28 it cost the base game's faction 20 points, on every map type (s6), and the Bugs 17% ±10 on Land and Hybrid maps (fb2). At 420 to 600 s it cost the Exiles 38 on Hybrid maps (fe24). In lost games it's late too, but the late factory goes with the loss and doesn't cause it. Two cases are different. Legion gained 14% ±8 on Orbital maps when its 28 extractors were counted on all planets (fl2). And on separate starts it cost the base game's faction nothing from 12 extractors, +0.05 ±0.05 (s8).
- **More factories helped the base game's faction on Hybrid maps and hurt it on Orbital ones. Tested** (s2): +9.5 points and -8. They didn't pay for the Exiles on Land and Hybrid maps either: -11% ±6 in fe26, and -6% ±5 with fe24 together.
- **An orbital fabber can't replace the first transport.** It costs 1,300 metal and 1,500 energy a second. Sent in place of the first transport it left Legion with 8 extractors at 314 s and not 13, and cost 18 points in a hundred, ±9 (`orb_lead=1`). One that follows the first transport (`orb_lead=2`) gave 16 ±7 points more where the armies share a planet, and 17 ±8 fewer where they don't (sc2 and gt1).
- **Build power by plants per extractor, with a check of the storage.** With `PotentialEnergyEfficiency` as the only rule, Harrow had 9 plants and 6 extractors at 4:37 on Skaro, and its energy storage was full. That test assumes that every builder works all the time (gap G7).
- **Faster growth alone says little.** Legion's income at 1,000 s grew from 535 to 682 metal a second, and its score on separate starts stayed at 43%. Only whole games decide.

## Armies on the ground

- **An army without a scout stays at home. Tested.** The Bugs won 22% of 61 games without a land scout, and 83% of 36 with two Runners. On islands without room for a land factory, two fighters that scout do the same job for a fleet.
- **But don't keep building scouts on a shared planet.** Two land scouts kept alive cost Legion a third of its fighters at 300 s, because they die and the bot factory builds them first (shb).
- **It takes minutes to cross a planet.** Land units that move cover 6.5 to 8 a second at the median, though the specs say 10 for tanks and 14 to 20 for bots. An enemy teleporter on the far side of a planet of radius 400 to 520 has about two minutes.
- **Ships hold a land army at home.** In 863 games of the Exiles, a side with 1.25 times the enemy's land army at 600 s scored 74 to 78% when the enemy had fewer ships or hardly any, 39% with up to twice as many, and 16% beyond that. That is a link: a side that loses at sea can be losing for other reasons.
- **A land army can't finish an enemy on the water.** On Shard and Lost Temple an army worth 70,000 to 260,000 metal went on for 5 to 10 minutes while the enemy still had 2,000 to 3,000 in buildings. One game ended 30 s after the first dozen ships, and two were lost to a navy that came back. So build ships when the land is won and the enemy isn't gone.
- **Hovering ships need a group of their own,** or the whole fleet stays at home (gap G57).
- **Any mix of several basic units does about as well.** On the bench it changed little when one kind was left out of the Exiles' mix, or doubled: -0.14 to +0.12 against Q-Uber's army, with an error of 0.07. Armies of one or two kinds did worse, down to -0.82. Too many support units do matter: at 240 s they were 54% of Harrow's land army and 26% of Q-Uber's.

## Taking another planet

- **Who builds the teleporter decides whether it's finished.** On the enemy's home, 14 recorded games of Legion:

  | Builder | Metal a second | Begun | Finished |
  |---|---|---|---|
  | Basic vehicle fabber | 13 | 33 | 4 |
  | Basic bot fabber | 9 | 19 | 0 |
  | Basic aircraft fabber | 10 | 84 | 5 |
  | Orbital fabber | 45 | 79 | 30 |
  | Advanced fabber | 50 to 70 | 11 | 7 |

  An advanced fabber in a transport needs 14 to 20 s. In the games where Harrow tried it two arrived, and both teleporters were finished. Orbital fabbers look better in the table than they are. In two later games with a log, six of the eight that arrived began nothing: they fly for up to 100 s from the near side of the planet to their place, and fighters in orbit shoot them.
- **A landing is a race.** The enemy's bombers are over a new teleporter after 18 to 32 s, and the first soldiers come 30 to 55 s after it's begun. The side whose army comes through first wins. On the enemy's home, bombers destroy most teleporters and land units few. On free planets it's the other way round: of 106 that fell there before 900 s, land units were beside 57 and bombers over 21.
- **Teleporter or factory first on a new planet: it depends. Tested.** With a factory first the teleporter came 86 to 108 s after the landing. With the teleporter first it was 11 to 16 s (gap G68), and 33 s for the Exiles, where the test brought it down from 108. As the first building it gave the base game's faction +11% ±8 on Orbital maps (orb4). But it cost Legion 10% ±7 on shared starts (sc2), and the Exiles lost income with it in two series (1.9 and 1.5 standard errors; es4 and gr1), because the factories there wait for it.
- **The army waits far from its teleporter.** In 32 recorded games it stood about 100 from a land factory, and 200 to 500 from the only teleporter. With a second and a third teleporter near it, a quarter of the army stands within 160 of one. In Legion's whole games on separate starts that gave +6% ±8 in score and 1.6 standard errors in the lead, and Legion's next version has it (gt1).
- **Umbrellas keep teleporters away where they reach.** Of 266 teleporters on an enemy's home, 7 stood within 350 of one. But half of a planet isn't enough: with 34 to 47 Umbrellas over about half of its home, Harrow saw as many landings as without. Spread them out, one at a time.
- **On water or lava, send air fabbers.** A transport with a land fabber can hang over a place where it can't unload, for the rest of the game (gap G54).
- **Shooting down such a transport:** mobile anti-air within 150 needs about 25 s and an air fighter within 200 about 40 s. An Umbrella within 150 needs about 90 s, and one within 350 about 200 (gap G65).
- **The planet in between decides separate starts.** The side with 50 land units there by 600 s keeps it, in the recordings.

## Orbit

- **Lasers need something of your own on the ground there. Tested.** 12 orbital lasers and 40 Avengers over Q-Uber's home at 200 s, six systems. The Commander died in 4 of 6 games with two land fabbers beside them, 4 of 6 with two Skitters, 3 of 6 with two power plants, 1 of 6 with two Doxes, and 1 of 6 with nothing. In an earlier run it was 10 of 12 with fabbers and none of about 24 with nothing, and in a later one 9 of 24 and 3 of 30. At 700 s, when Q-Uber has fighters and Umbrellas, fabbers hardly help: 1 of 6 games twice, and none of 6 twice with nothing.
- **Legion's lasers don't do it** even so: none of 12 games, with 12 lasers and 20 fighters. One costs 5,000 metal. Legion's orbital titan, the Tyr, killed the Commander in all five finished games of the same kind. Dropped at 900 s it did so in 1 of 3. Started 1,000 away at that time, with 20 fighters, it did in 3 of 14.
- **More satellites don't pay. Tested.** With three, sent only from the Commander's planet, Harrow won 13% fewer games than without, ±8. Where a planet asked all the time, the army left home in small groups.
- **Lasers kill a Commander that has no Umbrellas.** In the first losses on separate starts 4 to 20 of Q-Uber's did it, at 1,068 to 2,345 s. In seven recorded losses of later versions, with more Umbrellas, none did: an army through a teleporter did it in three, Slammers from unit cannons in two, and in two nothing was near, as with nuclear missiles.

## Unit cannons

- **The best load isn't settled.** Three cannons at 290 s, six systems: the Commander was dead by 900 s in 3 of 6 games with 16 Sparks a load, and in none of 6 each with Slammers or Dox. Without cannons it was 1 of 6. Six cannons at 700 s: 4 of 6 with Slammers and 1 of 6 with Sparks when each fires alone, but 1 and 2 of 6 when three fire together. Harrow loads Sparks.
- **A few cannons don't replace an army, and more of them may help.** In 21 whole games with three or six of them Harrow won 6. A higher limit, 12, gave +10% ±9 on the maps with separate starts (s10). With that limit, an earlier teleporter, and safer transports it scored 61% over 14 games, and 57% with a limit of 24, against 37% for all of s10 (series u). But the next 20 games with the same cannons and a better economy went 7-12-1 (v1). Sparks from cannons stood beside the Commander in four of six recorded wins there.
- **Umbrellas near the Commander keep them off,** and a Commander that walks 700 away to build an extractor is where they hit it.

## Nukes and anti-nukes

- **The base game's nuke does 33% of its damage to a Commander,** 10,890 of its 12,500 health. So it takes two. With two launchers at 290 s Q-Uber's Commander was dead by 900 s in 6 of 12 games.
- **Launchers on their own don't win whole games.** The base game's faction won 3 of 21 with them. Waves of eight didn't pay for Legion either: no game of `lb16w` with a launcher was won. But don't take Legion's few late ones away. They gained nothing that can be measured in fl12 (+1% ±7), and the games without any scored 9 ±8 and 12 ±7.5 points lower in two later series (shb and fe33), though part of the first figure is luck. In a race of planet engines they only cost metal. The first one stands at 755 s at the earliest, and by the first strike Q-Uber had an anti-nuke in 18 of 21 games. Given to the Exiles at 900 s, two or four of them won 2 of 13.
- **Two anti-nukes near the Commander are enough.** On the bench one stopped as many missiles as it had interceptors, four, and two stopped sixteen. A wave against a covered base is 30,000 metal a missile for nothing.
- **They must stand where they cover something.** They reach 300. In 9 of 23 games with two enemy launchers Harrow had none near its Commander, because its home had no room at the place that the entry asked for.

## Planet engines

- **On separate starts engines end the games.** Of Harrow's wins there with Legion and the Exiles, most came within seconds of a planet's last engine: 17 of 22 games in which a planet got all of its engines were won (fe33), and six of the Exiles' first seven wins ended that way.
- **Engines at home won no game** in series h6-a. Twice the planet flew into the enemy's home after its Commander had left, and Harrow lost both games. Put them on a moon or a third planet.
- **A launched planet can hit your own home.** In 112 games with 19 launches it happened in 3: twice of 8 on Pax, where the moon and both homes circle one gas giant, and once of 5 on Monday Night System. The other launches there won.
- **They can stand for ever without a launch** where you have bases on the enemy's home yourself: 1,500 s on Zaphod System.
- **Look at the moon before you plan for it.** Five of twelve places on Hell Raiser have room for an engine, and Clew and Zaphod Beta have room everywhere (gap G67). For a teleporter a clearance of 4 fits nowhere on Hell Raiser, and 2 nearly everywhere.
- **One missile destroys the engines that stand,** so they need an anti-nuke of their own.

## Maps and starts

- **Shared and separate starts are two games,** and separate ones are harder: against Q-Uber, Legion scores 59% and 43%, and the Exiles 56 to 59% and 16 to 29%. What helps on one can hurt on the other. Tell them apart by what is seen at home early, and remember it: `AloneOnPlanet` also passes once the enemy has nothing left on a shared planet, which cost Harrow two games on Scarred Sands.
- **The same map can go either way.** On one map the chance alone moved a result by 44 points. So judge a change over all maps.
- **On islands, count ships.** Land units there have nothing to shoot at.

## The factions

- **Base game:** a tank factory first gave +7 points (s2), and 48 Avengers instead of 24 gave +10 on Orbital maps, ±7 (o7).
- **Legion:** wins Hybrid maps by trading better early on. Its opening on Orbital maps is weaker than the base game's. Its basic land factories use 45 energy for each metal, where the base game's use 25, and its radars 300 energy a second. Long games are won by attacking first and only then helping other planets, and by advanced air fabbers that land where the land is won (fl12, fl13).
- **Bugs:** they need a scout that they can build, because their air scout can't be built. More Belchers and no Bombardiers gave +11 points, ±10. Their only land fabber is a bot, so an entry that keeps a number of tank fabbers never stops: they had 18 fabbers at 600 s, and Q-Uber 7.
- **Exiles:**
  - Their extractors grow, from 5 metal a second to 7 after about 120 s and 9 after another 150, so one that is lost early costs more. That needs AI Bugfixes.
  - The same army and income are worth less to them than to Legion or the Bugs. At 600 s, 17% against 32 and 56.
  - Their radars and Meerkats take a fifth of their power. The advanced power plant gives no more for its price than the basic one, 4,350 energy for 3,000 metal against 600 for 400. But leaving it out didn't help: 29 metal a second less, which is one standard error (es2).
  - Their basic fabbers help only with what they can build themselves, so a minimum of helpers on an advanced building leaves them idle: 9 to 10% of them had a job during it, and 35 to 37% before. It cost less than it looks (gap G75).
  - None of their own fabbers can build the geothermal plant. A base game fabber from the orbital launcher can, and until one does, an empty energy spot stops new bases (gap G73).
  - A Gremlin (`stalker`) is only good against an army without a detector. On the bench it scored +0.83 against basic units, and -0.63 when both sides had 6% of their metal in Meerkats. In the recordings of version e9, Q-Uber's killed more of Harrow's fabbers and extractors than any other unit from 620 to 800 s on.
  - A tenth of submarines, large groups that wait for more units, small ones of at most six, and raiders in threes each helped a little on Hybrid maps (4 to 9%, ±5; fe29 and fe30). A fifth of submarines didn't (-6% ±5).
- **With every faction Harrow loses more fabbers than Q-Uber does** by 540 s, on land and in the air.
