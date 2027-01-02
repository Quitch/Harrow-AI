# Documentation gaps

What the [Queller AI documentation](https://github.com/Quitch/Queller-AI/tree/develop/docs) didn't answer, or got wrong, while Harrow was built from it.
The gaps are against the documentation as it stood on 2026-12-23. Unless an entry says otherwise, what was found comes from build 124757.

From 2027-01-01 on a gap is only what the Queller documentation is for: how the engine is built, what it reads and decides, and what its tests and tasks do. How well a unit, a faction, or a way to play does goes in [lessons](lessons.md).
Some of the entries below are of that second kind. What had gone into the Queller documentation from them was taken out again in [#496](https://github.com/Quitch/Queller-AI/pull/496).

Format: what I needed / where I looked / what was missing or wrong / how it was settled.

Now in the Queller AI documentation (2026-12-24): G1 ([#446](https://github.com/Quitch/Queller-AI/pull/446)); G3, G5, G11, G12, G14, G19, G21,
G24, G27 and G32 ([#447](https://github.com/Quitch/Queller-AI/pull/447)); G2 ([#448](https://github.com/Quitch/Queller-AI/pull/448)); G28,
G29, G30 and G31 ([#449](https://github.com/Quitch/Queller-AI/pull/449)), and G4, the rest of G21, G25 and G26
([#452](https://github.com/Quitch/Queller-AI/pull/452)), from the developers' answers of 2026-12-24. G7, G8, G13, G15, G17, G22, G23, G33, G34
and G35 are in [#455](https://github.com/Quitch/Queller-AI/pull/455). G36 to G48, and one line on G34, are in [#457](https://github.com/Quitch/Queller-AI/pull/457) (2026-12-25), and G50, G51, G52, and G54
in [#460](https://github.com/Quitch/Queller-AI/pull/460) (2026-12-26). G55 to G58 are in [#465](https://github.com/Quitch/Queller-AI/pull/465) (2026-12-27), G59
in [#470](https://github.com/Quitch/Queller-AI/pull/470) (2026-12-28), and G60 in [#473](https://github.com/Quitch/Queller-AI/pull/473) (2026-12-29). G61 to G72, and more on G52 and G54, are in
[#481](https://github.com/Quitch/Queller-AI/pull/481) (2026-12-31). G73 is in [#490](https://github.com/Quitch/Queller-AI/pull/490) and [#491](https://github.com/Quitch/Queller-AI/pull/491) (2027-01-01), which measured it with the stock AI. G75, the first half of G76, and three findings from `testing.md` about teleporters are in
[#495](https://github.com/Quitch/Queller-AI/pull/495) (2027-01-01).
Not asked yet: G18.

## Confirmed

### G1. A fresh game does not create its AI brains where the docs say
- Needed: the point at which an AI starts, to build a match runner.
- Docs: ai-engine.md section 1 ("The entire JavaScript-to-AI surface is one call, in `playing.js`"), the plumbing table
  ("the only entry point") and section 2 step 7.
- Found: in build 124757 both `createAIBrain` calls in `states/playing.js` (lines 1283 and 1376) are in the
  loaded-from-replay branch. In a fresh game the brain is made from the army descriptor's `ai` and `personality`
  when `playing_shared.js` `initArmyState` pushes it to `sim.armies`. The server log's `Loading unit map` lines
  come during `landing`, before `playing` starts.

### G2. No recipe for AI v AI matches
- Needed: many AI v AI games with results.
- Docs: testing.md covers probes and logs, but not how to run a match, headless or through a client.
- Found: `server.exe --headless --state <state> --scripturl <private server-script>/ --mount-zips [["/download/x.zip","/"]]`
  plays a full match with no client, at 10 to 20 times real time, five to seven at once on one PC. See `tools/`.
- Trap worth documenting: `--no-waiting` lets the sim outrun the AI. At sim 60 an Absurd mirror on Alloy had 4 and 5
  units, against 8 and 8 at speeds 3, 10 and 20. Speeds 3 to 20 match speed 1.
- Trap worth documenting: with `--mount-zips` the last zip mounted wins a file that two of them ship. A Legion side played beside a Bug
  side never built anything while the Bug mod's unit list was mounted after the merged one.
- Trap worth documenting: `sim.units` in a server script holds only the units the script made. Count with
  `army.unitsOfAnyType(['Mobile', 'Structure'])`. The call also adds what it returns to `sim.units`, each unit once, and dead units
  stay there: 389 of 622 after twelve minutes of an Absurd mirror on Shard (build 124761, 2026-12-29). So check `dead`. The call is
  in the LABS builds from 124757 on at least, and not on the developers' `main` yet (their answer of the same day).

### G3. No factory entry is shown, and `task_type` on one is not covered
- Docs: worked examples cover a fabber entry and a platoon entry only.
- Found (structure check): a factory entry has `name`, `to_build`, `builders`, `instance_count`, `priority` and
  `build_conditions`, and no `task_type`.

### G4. What `AreaBuild` does is not written down
- Docs: "`AreaBuild` - which sits on fabber entries - names a unit-map key". Nothing says what it does.
- Found: one `AreaBuild` extractor order holds the base's other metal spots. While one fabber is on it,
  `CanFindMetalSpotToBuildBasic` is false for the others, who then fall through to lower entries. In 4 openings per arm
  against Idle, dropping `task_type` from the extractor entries gave 78 against 74 metal/s at 3:00 and 150 against 142 at 5:00
  (small sample), and 3 extractors at 1:00 on Alloy against 1.

### G5. What a fabber does with an entry its builder can't build
- Docs: the refused order is described for factories only (`FactoryManager: Attempted to order a factory`). For a fabber they give the PA developers' reading,
  not run in a game: with a normal entry the fabber skips to the next one, and with `AreaBuild` it probably never reaches the entries below.
- **This entry first said that the fabber does nothing else after a refused order. That was wrong** for a normal entry. It came from one 15-minute game with
  1,300 refused orders, where nothing isolated the cause.
- Tested on 2026-12-24, build 124757, v Idle, four minutes on Canyon and Haze. Each version had one extra entry at the top of its fabber list, for an advanced
  vehicle factory that its named builder can't build:

  | Extra entry | Refused orders in the log | Extractors | Power plants |
  |---|---|---|---|
  | none | 0 and 0 | 13 and 13 | 7 and 6 |
  | default task, bot fabbers | 82 and 53 | 13 and 13 | 7 and 6 |
  | default task, the Commander | 31 and 50 | 13 and 13 | 7 and 6 |
  | `AreaBuild`, bot fabbers | 0 and 0 | 4 and 4 | 3 and 3 |
  | `AreaBuild`, the Commander | 0 and 0 | 9 and 7 | 6 and 7 |

- So a normal entry costs only the log line, and an `AreaBuild` entry stops its builder with nothing in the log.
- `CanFindPlaceToBuild` passes for a unit the builder can't build.

### G6. The base-status rule is documented, but not what it means for play
- Docs: ordinary fabbers only try Active bases, and any enemy `AntiSurface` reach over a base makes it Alerted.
- What a reader needs next: one cheap raider beside a base stops every ordinary fabber build there, so defending outlying
  bases early and raiding the enemy's early are economy choices. Harrow's income against Absurd was 88 metal/s at 5:00,
  against 150 with an Idle opponent, with only 2 to 9 units lost by then.

### G7. `PotentialEnergyEfficiency` is a poor trigger for power plants
- Docs: it is a worst case with every builder at full rate. They do not say what follows from that.
- Found: used as the only power rule, it built 9 plants (3,600 metal) by 4:37 on Skaro against 6 extractors, with energy
  storage full. A plant-to-extractor ratio with a storage check fixed it.

### G8. Squad types and `percent` have no meanings
- Docs: engine-vocabulary.md lists nine squad types and the squad key `percent`, each with `-` for a meaning. The section
  says only "The role a squad plays inside a platoon".
- Needed: which squad to put tanks, artillery, raiders and anti-air in. Harrow's choices are guesses from the names.
- Answered by the developers on 2026-12-24: each squad holds at the average range of its own units, or, in `Close`, just attacks. So two of Harrow's guesses were
  wrong. Its `General` squad mixed Dox (range 75) with Ants (100), and its anti-air was in `Escort`, which gets no orders in a fight.

### G9. The drain and demand personality fields have no units or range
- Docs: say what `metal_drain_check` and the other three back, not what a sensible value is or what 1.0 means.
- The answer can be inferred from `CanAffordPotentialDrain` ("efficiency that must remain"), so a value is a fraction of
  full efficiency. The table does not say so.

### G10. Nothing explains why an army that is twice the size does not finish the game
- Needed: what a `LandAttack` platoon does between forming and disbanding, and which outputs send it home.
- Docs: explain the condition, the inputs and the target pick. They do not give how a platoon moves between targets, when it
  ends, or a way to see where it is: the server log has no platoon lines even with `--ai-debug`, and the sim's script API has
  no unit positions.

### G11. A server mod with an empty `author` half-loads
- Found: with `"author": ""`, Community Mods lists the mod and lets it be enabled, but the engine logs `error parsing mod
  config` / `missing 'author'` and never mounts it. The lobby then asks for the mod's scene script and gets a 404, so the
  personality is absent with no message in the UI. Not an AI matter; worth a line in testing.md, which lists the checks
  for a mod that did not load.

### G12. A base with no room leaves no trace in the debug log, and the design consequence is not stated

`ai-engine.md` ("Which base an item is measured against") says that a base with no free spot for
the unit's footprint is skipped. It does not say that the skip happens **before** the entry's
conditions are read, so an entry with `debug` on prints nothing at all: no condition line, no
"failed" line. Seen on Riptide (build 124757, 2026-12-23): for the first 180 s of a game, Harrow's
bot and vehicle factory entries (priority 868/869, five fabbers and the Commander idle, metal full)
printed no line, while air and sea factory entries with the same builders printed at every update.
They first printed in the same update that logged `Creating a new base with id 12`, which was the
first base on dry ground.

The consequence for a build list: on a wet map `CanDeployLandFromBase` can be **true** (the planet has land
and no enemy is known yet) while no land factory can be placed at any base. An AI whose factory entries are split by
`CanDeployLandFromBase` alone then builds no second factory. Harrow stood on one air factory
until about 240 s. What worked: a lower-priority air and sea factory entry that shares the instance count of the land
entries and does not test `CanDeployLandFromBase`. On Riptide this moved Harrow from four losses in
four games (by 14 minutes) to three wins and one undecided in four (20 minutes, v Absurd).

### G13. Metal that a builder cannot reach

`BaseHasEmptyMetalSpotForBasic` true together with `CanFindMetalSpotToBuildBasic` false for that builder is the
signature of metal that this builder cannot reach (under water for bots and vehicles). The docs
describe both tests but not the pair, nor the use of it: ask for an air or naval fabber.

### G14. No worked example of an AI that plays on more than one planet
- Docs: describe each condition and task one at a time. Nothing puts them in order, and task types have no meanings.
- Needed in full 1v1 games: on Roc (client game, position log) stock Absurd moved its Commander to another planet at about
  18:40, and Harrow's 170 to 240 land units stayed on a planet with no Commander to kill.
- What worked on the first try, from the condition notes alone: a launcher entry on `PlanetWithoutPresence`; a factory entry for one orbital
  fabber; `OrbitalFabberMoveToPlanet` on a fabber entry with no `to_build` (condition: a factory or a teleporter on this planet);
  a teleporter by the orbital fabber where there is no factory, and one at home on `PresenceOnOtherPlanet`;
  `TeleportFabberToPlanet` on a basic-fabber entry with `PlanetWithoutFabberWithTeleporter`; `TeleportLandToPlanet` on
  a platoon entry with `OtherPlanetCanReceiveLandUnitAssistance`. A recipe like this in architecture.md would save the search.
- Trap found: an orbital fabber never counts as presence, so `PlanetWithoutPresence` stays true until a ground or air fabber
  has come through. The launcher entry needs its own cap on orbital fabbers.

### G15. No economy model: how much power an income needs
- Docs: say what each efficiency test measures. They give no way to size power against metal.
- Measured with `debug` probes on storage (6 maps, v Absurd): between 3:00 and 5:00 Harrow had energy storage above 10% for
  only 11 to 21% of checks, while metal storage was above 25% for 58 to 76% of them. It looked metal-starved from its unit counts and was short of power.
- From the unit specs, the energy it takes to spend 1 metal: 25 in a basic bot or vehicle factory (15 metal/s, 375 energy/s), 45 in an air factory
  (15, 675), 40 in a naval one (20, 800), 64 for a vehicle fabber (11, 700), 75 for a bot fabber (7, 525) and 89 for an air fabber (9, 800). So one energy
  plant (600/s) carries about 24 metal/s of bot or vehicle factory work but only 7 to 9 of fabber work. (The first version of this entry had the base game's
  675 for the land factories, not the TITANS 375.)
- Probes on `MetalStorageFrac` and `EnergyStorageFrac` are the cheapest way to see which of the two holds an AI back. The docs do not suggest it.

### G16. What a small raid costs an AI, and how to raid
- Docs: hold the parts (any enemy `AntiSurface` reach makes a base Alerted; ordinary fabbers build only at Active bases; a threatened base
  pulls every pooled unit into threat response). No page puts them together, and nothing says how to form raids or answer them.
- Seen in 20 headless games and 5 recorded client games v Q-Uber (build 124757): by 12 minutes Harrow had lost about 15.6 extractors and
  Q-Uber 6.2, although both sides had lost the same value (29k and 32k). The extractors fell to groups of 3 to 6 Sparks, Ants or Dox
  with no Harrow unit within 120 of them, 20 to 40% of the way to the enemy's start.
- `CanFindMetalSpotToBuildAdvanced` was false on half its checks while most extractors were still basic. The test runs per base, so this may only
  mean that some bases had none left to upgrade; whether raids play a part is untested.
- Extra fabbers (18 for 10) changed nothing: the extra extractors died too.

### G17. An advanced extractor stands on top of the basic one, and both stay
- Docs: say that nothing read in the code removes the old structure, that 47 of 49 pairs were seen in one save, and that the income of a pair was not measured.
- Seen with no enemy (Harrow v Idle on Canyon, build 124757): 12 advanced extractors went up and no basic one was counted as destroyed. The army
  ended with 97 extractors on a map with 90 metal spots. So a server script's destroyed count does not include upgrades.
- Both of the pair pay, by arithmetic and not by a direct reading: over 50 late stretches with 8 or more advanced extractors (from 94 headless games),
  a side spent 88% of its income if both pay and 114% if only the advanced one does, and nobody can keep spending more than they earn.
  So an upgrade adds 14 metal/s for 1600 metal and pays for itself in about 115 s. The docs' open question on the income of a pair can be closed with a
  direct reading of one army's metal income.

### G18. The order of the 77 network inputs
- Docs: list the 77 figures in groups, with counts. They do not give their order, or how the order was read.
- Without it nobody can write a small network by hand, or read what a stock one responds to. The dev team can answer it in one list.

### G19. An advanced factory needs the right kind of basic fabber, and nothing makes one
- Docs: give each factory's builders, but do not warn about the trap. A fabber cap that counts all kinds is filled by whichever factory comes first.
- Harrow opened with a bot works and capped fabbers at six, so its first vehicle fabber came anywhere from 90 to 810 s (presumably when a bot
  fabber died and made room). In 9 of 60 games it never had an advanced factory. Nothing in the log says why, because an entry with no idle builder leaves no line.
- Worth a line in architecture.md: give each advanced factory's own fabber kind an entry with its own count.

### G20. Nothing says when an AI has enough army
- `PlanetHighestEnemyArmyThreatRatio` is documented as a number, with no use for it on the production side. An AI whose land factories have an open-ended last entry spends
  everything on land units even when the enemy cannot be reached: on Basilica Harrow held 323k of land army for nothing, while Absurd's extractors grew to 103k against its 29k.

### G21. The task an advanced extractor needs depends on the builder: `AreaBuild` for an advanced fabber, the default for the Commander
- Docs: list `AreaBuild` with no meaning. architecture.md shows it in one example and explains only what `to_build` means there.
- Measured, Harrow v Idle, Canyon, economy 2, 900 s, one game each, the same entry for `AdvancedMetalExtractor`:

  | Entry | Advanced extractors | Times its conditions passed |
  |---|---|---|
  | default task | 7 | 5,655 |
  | no `placement_rules` | 6 | 5,199 |
  | `buffer` 0 | 8 | 4,229 |
  | no `threat` rule | 9 | 5,288 |
  | `task_type` `AreaBuild` | **21** | 18 |

- That table is for the entry whose builders are advanced fabbers. **The Commander is the other way round.** v Q-Platinum on 20 maps, Harrow had 1.35 and 1.70
  advanced extractors at 8 minutes with the Commander's entry on the default task (two arms, 20 games each) and 0.00 and 0.03 with it on `AreaBuild`
  (two arms, 40 games each), before any advanced fabber was out. The arms differed in other entries too.
- **The docs caught up the same evening** (Queller-AI `6ae8ba71`, "What a builder can carry out"): a Commander carries out only a normal build, `BuilderAssist`,
  `TransportToPlanet` and `TeleportFabberToPlanet`, and with `AreaBuild` as its top item it does nothing and probably does not reach the items below. That is marked as
  read from the code and not run in a game. The 0.00 and 0.03 above are game evidence for it. Still open: what `AreaBuild` does, and why an advanced fabber needs it.
- With the default task the entry passes, no build starts, and no log line says so, even with `debug` on. It held Harrow's income down in every game before this was found.
- The basic extractor does start with the default task, and gets there sooner: 5 against 2 extractors at two minutes on Canyon, 5 against 1 on Haze.
- **Answered by the developers on 2026-12-24:** `AreaBuild` is only for metal and energy spots, and queues every open spot of the base. With the default task, a
  ground fabber more than 1.5 base radii away asks for a route to the exact middle of the spot, where the AI's own basic extractor stands. There is none, so the
  task gives up and picks the same spot again. The developers call it a bug.
- **Tested the same day,** Harrow v Idle, 15 minutes, on Canyon and Haze: ground fabbers with the default task made 9 and 9 advanced extractors, flying ones 23 and
  11, and ground fabbers with `AreaBuild` 16 and 16.

### G22. A land army cannot finish an enemy that has moved into the water
- Docs: G10 above asked why an army twice the size does not finish the game. On maps with water this is a large part of the answer, and nothing says so.
- Seen on Shard and Lost Temple v Q-Platinum: the enemy's land base was gone and it held 2 to 3k of buildings, while Harrow's 70k to 260k of land army
  went on for 5 to 10 minutes more. One Shard game ended 30 s after Harrow's first dozen ships. Two others were lost, because the enemy rebuilt as a navy.
- That the enemy Commander stood in the water is inferred from this. The runner cannot read a unit's position.
- Worth a line in architecture.md: an AI needs an entry that builds ships when it is well ahead on land and the enemy still has a surface presence.

### G23. Reinforcements to another planet stop when the landing succeeds, and landed units sit still
- Docs: say that `OtherPlanetCanReceiveLandUnitAssistance` needs an open land request, and when a request is raised. They do not spell out what follows.
- Seen on Hemlock v Q-Platinum: the request closed once the landed army was three times what the AI had *seen* there, so the crossing stopped with 370k of army at home.
  On the new planet 80 to 120 units sat in the pool for four minutes: `CanAttackWithPoolUnitsLand` was true on 96 to 100% of checks, but the entry also asked for
  `EnemySurfacePresenceOnPlanet`, which stays false until something has scouted the planet.
- Worth a line: away from the Commander's planet, do not gate an attack on having seen the enemy there.

### G24. `CanDeployLandFromBase` can be true on a planet with almost no room for a land factory
- Harrow gated its air and sea advanced factories on that test being false. On Fractured Islands it was true all game, `HaveEcoForAdvanced` passed from 180 s, and
  no advanced factory was ever started, because there was no vehicle factory to make the fabber for the land one. Counting finished land factories works better than the test.

### G25. Whether the AI's nuke count allows for the Commander's armour
- Docs: the AI works out the missiles it needs as Commander health divided by the missile's direct `damage`. They do not say whether `armor_damage_map` is in the sum.
- It matters. The stock nuke does 33,000 but its map gives `AT_Commander` 0.33, so a Commander takes 10,890 of its 12,500 health and lives. Without the map the
  AI's answer is one missile, and with it two. (Harrow's own notes had used the raw 33,000.)
- Games, land attacks off, economy 5, build 124757:
  - v an Idle AI (a lone Commander) on Canyon, three games: launchers with one missile and with two sat loaded for 4 to 8 minutes and never fired.
  - v a stock Easy AI, which builds a base, a loaded launcher fired within 10 to 40 s. Canyon: 141 of 188 enemy units gone in one sample. Haze: 57 of 81.
    Both enemy Commanders lived. Whether they were inside the blast was not seen.
  - A platoon with two launchers did not wait for both: the first missile to finish was fired by itself.
- So the task seems to want a target worth more than a Commander alone. What it wants, and whether it ever aims two missiles at one Commander, is not written down.
- **Answered by the developers on 2026-12-24:** the map is in the sum, so a stock Commander needs two missiles. The AI aims only at places with a known enemy
  economy unit, which a Commander isn't. With two missiles ready it fires both. With one, it judges the base on its metal alone and doesn't wait for the second.

### G26. When the Commander-evacuation tests come true is not written down
- Docs: `WantCommanderOffPlanet` says only that it is false when the personality switches danger responses off, and `WantCommanderOffPlanetByTeleporter`
  that it is the same check for a teleporter. `ai-engine.md` says that a Commander leaves a planet only through a build item.
- `ai-engine.md` does describe a danger check: enemy `Land` and `Naval` threat within the base outer radius of the Commander, against half the Commander's own
  `Land`. It says that the Commander then keeps closer to its rally point. Whether the evacuation tests use the same check is not stated, so an author cannot tell a wrong entry from a test that
  never fires. It matters: Q-Platinum's Commander left through a teleporter at about 830 s in recorded games, and then lived on almost undefended for 10 minutes.
- **Answered by the developers on 2026-12-24:** the enemy's strength against the surface on the whole planet must pass the AI's own, and another planet must be
  clearly safer. The distance from the enemy to the Commander isn't read, and nothing is remembered.
- **Tested the same day** in four games v Q-Uber: never true on Canyon, which has one planet, and on Hemlock true in 2,786 of the 3,215 checks where the enemy's
  army was the stronger.

### G27. A parked orbital fabber does not stop `PlanetWithoutFabberWithTeleporter`
- Docs: the test is "true when another live planet has the AI's teleporter, but no fabber on it and none in transit to it". They do not say whether an orbital
  fabber counts, and the note on `PlanetWithoutPresence` is explicit that there it does not.
- **This entry first said that a parked orbital fabber seems to count. That was wrong**, and was marked as inferred. Tested on 2026-12-24 (G32): the test passed
  for minutes with an orbital fabber beside the teleporter on both other planets. It went false when a land fabber set off.

### G28. A teleport platoon whose conditions pass can stay at home, and nothing is logged
- In debug logs all the conditions of a `TeleportLandToPlanet` entry passed for thousands of ticks while no platoon left. In those games no other planet had
  a finished teleporter of Harrow's.
- Docs: they do not say that the task looks for its own destination after the conditions pass, or that a task without one is dropped with no log line.
- Worth a line: for each task that moves units between planets, what makes a planet a valid destination.
- **Answered by the developers on 2026-12-24:** the task goes only to a planet with an open land-unit request, and needs a finished teleporter on both planets.
  Without them the platoon disbands on its first step.
- **Tested the same day,** Harrow v Idle on Piratical System: the conditions of an entry that didn't ask for a request passed at about 3,900 checks and nothing
  crossed. The army left when the other planet asked, and not before.

### G29. What the priority rule on unit requests means for an army at home
- Docs: `OtherPlanetNeedsLandUnitAssistance` has the rule. A planet with its own request sees another's only if that planet's priority is strictly higher.
  The note on `OtherPlanetCanReceiveLandUnitAssistance` does not repeat it, and nothing says what follows from it.
- What follows: a home planet that still holds one enemy raid has an open request of its own, so a large army there can be refused the crossing for most of a game.
- **This entry first advised a second group that does not ask for a request. That was wrong.** Such a group can never cross (G28). What helps is to open the
  request on the other planet: scout it, because a known enemy Commander always opens one.

### G30. The `UnitCannon` task has no description
- The vocabulary lists the name and one use. The docs cover what a Unit Cannon builds and how it scores as a threat, but not when the task fires it, which planet
  it picks, or whether it needs to have seen that planet.
- Seen: Harrow's loaded cannons rarely fired.
- **Answered by the developers on 2026-12-24:** only a completely full cannon fires, and another one that is nearly full makes it wait. The target needs a known
  enemy, something of value, and no known Umbrella or Stingray within 200. Any planet will do. Not tested in a game.

### G31. How `NavalAttack` picks its target
- The docs say that `CanAttackWithPoolUnits` skips the neural network for this task. They do not say what the platoon heads for, or what it does against a target
  that stands on land out of its reach. This matters on every map with much water, where Harrow is weakest.
- **Answered by the developers on 2026-12-24:** the task searches again from where the platoon is, by strength and not by a network. It never picks a base far
  from water, and it can stop at the shore out of range, which is a known bug.
- **Checked in the eight recorded games** ([testing.md](testing.md#eight-recorded-games)): ships that stop out of reach are rare there, so this isn't why Harrow
  loses on water in the first 16 minutes.

### G32. Settling another planet: which test is true at which step
- Docs: each planet test has its own note, and nothing puts them in order. G14 asks for the same recipe.
- **This entry first said that `PresenceOnOtherPlanet` can't pass until land fabbers have crossed. That was wrong.** It was read from the notes, and the test
  below was run before it was published anywhere else.
- Tested on 2026-12-24, build 124757, with probes on Harrow's home planet in four games: Basilica v Idle, with and without Harrow's entries that send land fabbers
  across, and Basilica and Experiencia v Q-Platinum.

  | Step | `PlanetWithoutPresence` | `PresenceOnOtherPlanet` | `PlanetWithoutFabberWithTeleporter` |
  |---|---|---|---|
  | Launch pad up, nothing sent | true | false | false |
  | Orbital fabber on its way, or landed with no teleporter | true | **true** | false |
  | Teleporter finished there, orbital fabber parked beside it | true | true | **true** |
  | A land fabber on its way to, or on, every other planet | **false** | true | **false** |

- With the crossing entries taken out, the third row held to the end of the game.
- `UnitCount` of finished teleporters counts every planet, so it passes from the third row on.

### G33. A clearance around an extractor can leave fabbers asking for the same spot for minutes
- Docs: `buffer` is "extra clearance around the footprint". They don't say that `CanFindMetalSpotToBuildBasic` ignores it.
- Seen: Harrow's extractor entry had `buffer` 1. At times its test passed, no build started, and the fabber checked the entry again at once, hundreds of times a
  second. While that lasts, no entry below it is reached. The server log says nothing.
- Tested on 2026-12-24, build 124757, Harrow v Absurd on Canyon, Undergrowth, Haze, and Hyde, both seats, 8 games for each version, counting the checks of a higher
  entry in the first 480 s. `buffer` 1: 4,460 to 66,530, mean 21,800. `buffer` 0: 2,008 to 8,397, mean 5,500.
- Not known: which spots do it. A structure that stands close to the spot is a guess.
- It cost less than it looks. In eight recorded games Harrow's basic fabbers stood still with no new building near for 3% of the time from 200 to 600 s, and 9% to
  11% from 600 to 1,000 s, against 3% to 8% for Q-Uber's.

### G34. The base threat response keeps most of the army out of the attack groups
- Docs: "The unit pool" says that a base under threat pulls every mobile land and air unit out of the pool. It is one line among the ways a unit leaves, marked as
  read from the source. Nothing says how much of a game that covers, or what it means for the pool counts that attack groups wait for.
- Tested on 2026-12-24, build 124757, Harrow v Absurd on Canyon, Haze, and Castle, 15 minutes. Harrow had no land attack entry, so nothing else could take land
  units from the pool. In 178 of 201 readings with 20 or more land units on the planet, the pool held none or one of them, with armies up to over 100.
  Between those spells the whole army was back in the pool. In 135 of the 155 readings where `BaseThreatened` was false for the main base, the pool was still empty,
  so the main base's own status doesn't decide it. A threat at any base may be enough.
- What it means for an author: a group that waits for 28 or 55 units in the pool rarely forms once the enemy raids, however large the army is. It is a large
  part of the answer to G10.
- Answered by the developers on 2026-12-24: it takes the whole pool once a second, for a threat at any base, until no enemy threat is seen or remembered there, which
  can be minutes after the enemy has gone. It runs before the platoon builds, but they run ten times a second, and it takes new units before they have left their
  factory. When it ends, all its units are back in the pool at once.
- To add in the next docs batch: on `main`, only the wait for new units differs. The rest of the answer holds there too. That sentence was missing when #455 was
  written.

### G35. Unit count rules don't apply to extractors
- Docs: the `threat` rule "never applies to metal extractors or control points". Nothing says whether `unit_count_rules` do.
- Tested on 2026-12-24, build 124757, Harrow v Absurd on Canyon and EVAK, five minutes. Every extractor entry had the rule "at least 2 allied `Commander` within 200",
  which no site can meet. Harrow had 14 and 7 extractors at five minutes, as many as usual. So the engine doesn't apply them to extractors.
- What it means for an author: no placement rule keeps fabbers away from a spot that the enemy holds. Only the entry's conditions can.

### G36. `CanDeployNavalFromBase` can be false for the first minute on a planet that is all water
- Docs: before the AI knows where an enemy is, the test "is true when the planet has water", and on a mirrored map it tests a route to the mirrored start points.
  Nothing says that the answer can change while the first base is set up.
- Seen on 2026-12-24, build 124757, on Pacific, with Harrow's opening logged. From one of the two start points it was true on the first two checks, false on the
  next four or so, and true again once the base stood. In real time that was about 2.6 s of a game that runs at up to 20x. This happened in all four games from
  that start point in two runs of six. An opening that waited for it built an air factory first.
- Probable cause, not tested: the test starts from the base's rally spot, and that spot moves while the first base is set up.
- What it means for an author: don't put it on the first naval factory. `CanDeployLandFromBase` false, and `CanFindPlaceToBuild` for the naval factory, are enough.
  With those, on three copies of the entry with different clearances (G37), six of six games opened with a naval factory.

### G37. `buffer` counts when a base is checked for room, and not in the direction one expects
- Docs: "a base with no free spot for the unit's footprint is skipped, before the item's conditions are read". They don't say whether the entry's `buffer` is part
  of that footprint.
- Tested on 2026-12-24, build 124757, on Pacific, with three naval factory entries that differ only in `buffer`: 0, 2, and 5. In the Commander's first pick, only
  the entries whose base had room were logged. From one start point those were 0 and 2 (2 of 2 games), and from the mirrored one only 5 (4 of 4 games). So the clearance
  counts, and a larger one can have room where a smaller one has none. An entry with one clearance only, 2 or 5, opened with an air factory from the start point
  that it didn't suit, and could stay without room for over a minute.
- Not known: why the larger clearance fits where the smaller doesn't.
- What it means for an author: where the first factory matters, write the entry two or three times with different clearances, and one `shared_instance_count`.

### G38. `TeleportFabberToPlanet` takes an air fabber, which can't use a teleporter
- Docs: the task is described with "a land fabber", and nothing says what happens when the item's `builders` also fit an aircraft.
- Seen on 2026-12-24, build 124757, Harrow v Q-Uber on Basilica, Hemlock, and EVAK, with `debug` on. The item passed all its tests, an air fabber took it, and
  the log said `PlatoonTeleportFabberToPlanetTask: Un-teleportable unit found.` This happened one to three times a game, always at once after the pass. Nothing
  crossed, and the item was free again a few seconds later.
- By the unit specs, only the base bot, the base vehicle, the Commander, the Colonel, and the Kaiju set `teleportable`, so no aircraft can cross.
- What it means for an author: name builders that include `Land`.

### G39. An attack build with a small `min_count` starves the build that sends the army to another planet
- Docs: `UnitPoolCount` counts the units that no platoon has. Nothing warns that a low-priority attack build and a crossing build compete through it.
- Seen on 2026-12-24, build 124757, Harrow v Q-Uber on Basilica, with `debug` on. From 400 to 900 s `OtherPlanetCanReceiveLandUnitAssistance` was true on every
  check, and a teleporter stood on both planets. The crossing build also asked for eight units in the pool, and that was true on none of 4,600 checks, though the
  army on the planet grew past 40, then 100. An attack build with a minimum of three took the units as they came. Nothing crossed in the whole game.
- What it means for an author: a build that should win units from another needs a higher priority and a minimum that is no larger. A count of units on the planet,
  not in the pool, can say whether there is an army to spare.

### G40. How to ask which planet the enemy Commander is on
- Docs: the influence type `Commander` is a fixed 100,000 for each Commander, and `PlanetThreat` and `SystemThreat` take an influence type. Nothing puts the two
  together, and no other test answers the question.
- Seen on 2026-12-24, build 124757, Harrow v Q-Uber on Basilica, with `debug` on. `PlanetThreat` with `Commander` above 0 was true on the home planet and false on the
  other two while the enemy Commander was known to be at home, and `SystemThreat` was above 0 on all three. `OtherPlanetNeedsOrbitalUnitAssistance` was true on the
  other two on every one of about 1,200 checks a minute in that time. From about 1,200 s both threats were at times 0 on every planet: nobody had seen where it went.
- What it means for an author: a strike group can go to the enemy Commander's planet and attack only there. It needs another rule for when the Commander isn't known.

### G41. One scout satellite can spend a whole game between planets
- Docs: a planet asks for scouts until it has an orbital factory, or scouts at a density of one for each 350 of its radius. A request counts as fulfilled as soon as
  another planet sends help, and a new one is raised if the need remains. Nothing says what that means for `TransferReconToPlanet`.
- Seen on 2026-12-24, build 124757, in six of eight recorded games, Harrow v Q-Uber. Harrow had one Arkyd and a build that sends one whenever another planet asks. One
  satellite is too few for a planet of radius 350 or more, so there was always a planet that asked. The satellite was in space in most samples from
  about 440 s to 1,300 s. In the same games no request for land units was open on the planet with the enemy Commander. Whether the first causes the second isn't shown.
- Not a recommendation yet. Series orb4 sent three satellites only from the planet with Harrow's Commander, and won 13% ±8 fewer games with that than without. With
  a planet asking all the time, the army left home in small groups.

### G42. `HaveSeenEnemyUnits` stays false for an enemy that arrives from space
- Docs: the note on the test says that it misses a unit first spotted in space on its way to the planet. It doesn't say what that costs an AI: where the enemy lives on another
  planet, that is every orbital unit.
- Seen on 2026-12-25, build 124757, Harrow v Q-Uber. All of Harrow's Umbrella entries asked for `HaveSeenEnemyUnits` of `Orbital & Mobile & Offense`. On seven maps where
  each army starts on its own planet, Harrow built no Umbrella in any of 14 games, with up to 185 Avengers and 46 orbital lasers on the enemy's side at the end. On maps where both
  start on one planet it built them in all 47 games, because it sees the enemy's units leave. With `EnemyOrbitalPresenceOnPlanet` as a second condition group, it built them
  on the seven maps too, from about 300 s.
- What it means for an author: use the permanent test only for what is built on the same planet. For an answer to an enemy from orbit, add `EnemyOrbitalPresenceOnPlanet`.

### G43. Orbital units reach the enemy's planet by request, and a trip of an orbital fabber opens it
- Docs: the request for orbital units is described, and so is the base that an orbital fabber's trip founds. Nothing puts the two together.
- Seen on 2026-12-25, build 124757, Harrow v Idle on Zaphod System, with `debug` on, where each army has its own planet. `OtherPlanetNeedsOrbitalUnitAssistance` was false at
  home until Harrow had a unit on its way to another planet. Two orbital lasers then left by `TransferOrbitalToPlanet`, attacked by `OrbitalLaserAttack` 30 seconds later, and the
  enemy Commander was dead at 643 s.
- What it means for an author: an orbital fabber sent ahead with `OrbitalFabberMoveToPlanet` is enough to get a strike group there. Against an enemy that shoots, it isn't enough to
  make the group attack: see G44.

### G44. Orbital groups on the enemy's planet don't attack without a live base there
- Docs: `OrbitalLaserAttack` and `OrbitalFighterAttack` are described by what they do, not by what they need. The note on `PlanetWithoutPresence` lists when the AI
  switches off its bases on a planet. Nothing connects the two.
- Seen on 2026-12-25, build 124757, Harrow v Q-Uber on six systems where each army has its own planet. A script put 12 orbital lasers and 40 Avengers over the enemy's
  planet at 200 s:
  - with nothing else there, the lasers killed the enemy Commander in none of about 24 games. The group formed and disbanded again and again, `CanAttackWithPoolUnits`
    stayed false, and the units drifted. The enemy Commander, its surface units, and its orbital units were all known.
  - with two land fabbers of Harrow's on the ground near the lasers, the Commander died within 40 to 150 s in 10 of 12 games, also with three Umbrellas beside it.
  - with one orbital factory, an anchor, or an orbital fabber: 0 to 3 of 6 each. With the tasks `BomberAttack`, `LandAttack`, `NavalAttack`, `Artillery`, or `ThreatResponse` in place of
    `OrbitalLaserAttack`: 0 or 1 of 6.
- In whole games the same shows as 20 to 40 lasers that hover for 5 to 10 minutes, 200 to 1,300 from the enemy Commander, while enemy fighters shoot them.
- Open question for the developers: what an orbital attack task needs before it picks a target, and why its group disbands.

- Corrected by G49 later the same day: in these games the base there is Active, and the fabbers help less than the first runs showed.
- **Answered by the developers on 2026-12-25:** see G49.

### G45. No test sees a finished missile
- Docs: with enough missiles ready the AI fires them all at once, and with fewer it can fire one at a base. So an author wants the group to form when two are ready. The
  two slot tests are for factory builds, and nothing says whether a unit count sees a missile.
- Seen on 2026-12-25, build 124757. A finished missile in its launcher isn't counted: `UnitCountOnPlanet` with `Mobile & Orbital & Interplanetary - Custom58`, the missile's own types,
  stayed below 1 in 12 games with two full launchers. The server's list of the army's units doesn't have it either.
- What worked: the missile build also asks for two finished launchers (`UnitCountOnPlanet`, `Structure & Nuke`, `>=` 2). Both missiles then start and finish together, and the group
  fires both. Two launchers put at Harrow's home at 290 s killed Q-Uber's Commander by 900 s in 6 of 12 games. In 10 of the 12 the first strike took 31 to 45 of its structures.
- **Answered by the developers on 2026-12-25:** no platoon condition tells a loaded launcher from an empty one, and two nuke groups on one planet merge. They also named what a launcher needs to get help with its missile:
  `max_num_assisters` in the factory build, and a `BuilderAssist` item that passes. In the docs with [Queller-AI PR 459](https://github.com/Quitch/Queller-AI/pull/459).

### G46. Teleporters link one to one, so one planet's army can wait behind another's
- Docs: "The AI links to the teleporter closest to the main base on the target planet", and a platoon at a teleporter waits for the link with no time limit. Nothing says that a
  teleporter holds one link at a time, or what that does with three planets.
- Seen on 2026-12-24 and 2026-12-25, build 124757, in recorded games of Harrow v Q-Uber on Basilica and EVAK. In one of them 866 land units stood on a third planet for minutes, because the
  teleporter at home stayed linked to another planet. A second teleporter at home didn't help: both armies still went for the one nearest the main base.
- What it means for an author: on a system of three or more planets, don't let two planets send an army to the same place at the same time.

### G47. Unit cannons in whole games
- Docs: the `UnitCannon` task is described from the code: it fires only when full, and where no known Umbrella or Stingray is near. "Not run" is the marker.
- Tested on 2026-12-25, build 124757, Harrow v Q-Uber on six systems where each army has its own planet. A script put three cannons and 20 Jigs at Harrow's home at 290 s, and Harrow's
  entry put one cannon in each platoon. All three loads fired and landed: loads of 16 Sparks killed the enemy Commander by 900 s in 3 of 6 games, and Slammers or Dox in none of 6 each. With no
  cannon it died in one of 6.
- In 21 whole games with three or six such cannons Harrow won 6: the raids don't replace an army.
- What it means for an author: one cannon in a platoon never waits for another. `FactorySlotsEmpty` passes for the first unit of each load only.

### G48. An army takes two minutes to cross a planet
- Docs: the base threat response and the attack tasks say when an army goes, not how long it takes.
- Measured on 2026-12-25, build 124757, in seven recorded games of Harrow v Q-Uber on planets of radius 400 to 520, with a reading every 10 to 27 s. Land units that moved
  covered 6.5 to 8 a second at the median, on both sides, though their specs say 10 for tanks and 14 to 20 for bots: a platoon travels as one group, and the way is longer than the straight line.
- What it means for an author: an enemy teleporter on the far side of the home planet, 700 to 950 away, has two minutes before the army is there. Of 32 enemy teleporters on the planet of
  Harrow's Commander, one was reached by eight of its land units within a minute. It stood 275 from the Commander.

### G49. What keeps an orbital group from attacking: the base is Active and on the ground
- Docs, from G44: "The group needs an active base of the AI's on that planet" is marked as inferred, with low confidence.
- Seen on 2026-12-25, build 124757, Harrow v Q-Uber on six systems where each army has its own planet, with `debug` on and tests that only log. A script put 12 orbital lasers and 30 Avengers over the enemy's planet at 200 s:
  - in the 28 logs of games where they hover, `BaseThreatened`, which is true for every status but Active, was true in 268 of 50,476 checks. So the main base there is Active, and the inferred reason is wrong.
  - `CanAttackWithPoolUnits` with `WL_AnySurface` hardly ever passes there. The count of units in the pool jumps up and down by half, because the group forms and disbands at every check. The test passed for a
    moment in all eight logged games with a kill, and in eight of the other 28.
  - the base isn't at the planet's centre, where the AI puts one by mistake when every spot is under threat. `UnitCountAroundBase` at ten ranges found enemy structures from 200 to 550 away, in steps, on planets
    with a radius of 250 to 510. From the centre they would all be one radius away.
  - two land fabbers put there 13 to 15 s earlier help, but less than G44 says: the Commander died in 9 of 24 games, against 3 of 30 without. In the first runs, with 40 Avengers, it was 10 of 12 against none of about 24.
- Open question for the developers: as in G44, what the search for a target needs.
- **Answered by the developers on 2026-12-25:** on a planet with ground, the search starts from the base's land rally point, for orbital units too. That point needs something of the AI's own with economic value
  near it: fabbers, factories, extractors, power plants, scouts, or radar, not lasers, Avengers, or Anchors. Without it the search finds nothing and the group disbands (PA bug 1623).
- Tested the same night, with a test AI v Absurd that had one group, `OrbitalLaserAttack`, and nothing else on other planets, six systems each: six Omegas killed the Commander in 1 of 6 games with nothing on the ground and in 5 of 6
  with three fabbers and three power plants there, and 12 orbital lasers in 0 of 6 and 5 of 6. In the docs with [Queller-AI PR 459](https://github.com/Quitch/Queller-AI/pull/459).

### G50. The planet that asks for orbital units first keeps them
- Docs: the order of the planets in `TransferOrbitalToPlanet` is described (the enemy Commander's planet comes second). Nothing says what happens to the group after the trip.
- Seen on 2026-12-25, build 124757, in six whole games to 1,700 s. Lasers left for a third planet as soon as it asked, before the enemy Commander's planet did, and stayed there for the rest of the game: the
  build that sends them asked for ten in the pool, and the attack build took them one by one.
- What works: a second `TransferOrbitalToPlanet` build for planets with neither Commander on them, for a single laser and above the attack build. Nearly all lasers then came to the enemy Commander's planet, which asked in 95 to 100% of the checks.

### G51. One metal spot that nobody takes stops all new bases
- Docs: the note on `UnableToExpand` says when the AI wants a new base for metal: when no usable base has half of its metal spots free. Nothing says what this means for the order of a fabber list.
- Seen on 2026-12-25, build 124757, Harrow v Q-Uber, four games on Gaf and Zaphod with `debug` on and tests that only log. For one to three minutes between 200 and 450 s one base of 15 to 19 (in one game two to five of 16) had an open spot, `CanFindMetalSpotToBuildBasic`
  passed for it at every check, no fabber built there, and the AI founded no base. The builds for factories, power, and Umbrellas stood above the extractors in the list and had all the fabbers.
- What works: the extractor build above everything but power emergencies. Few fabbers are drawn away, because only one or two spots are open at any time. Harrow then had 38.7 extractors at 510 s instead of 28.0 (14 games each),
  and the longest pause between new bases fell from 142 to 72 s.
- What it means for an author: the AI opens metal one small base at a time, so extractor builds belong near the top of the list.

### G52. The planet launch, seen in two games
- Docs: `ai-engine.md`, "Planet engines and the planet weapon", reports from the engine's source that the AI launches a planet by itself, skips a planet with its own Commander on it, and picks the target with the most enemy value. Nothing there was tested.
- Tested on 2026-12-26, build 124758, with the base game's Absurd on both sides and no mod. A script put the finished engines down at 300 or 400 s. With engines on a third planet, and two scouts beside the enemy Commander, that Commander died in 17 of 20 games on
  five systems, up to 394 s later. Without the scouts it was 1 of 5: the AI has to know the target. With the engines on the AI's own home planet it won 3 of 3, after its own Commander had left.
- Seen before that, on 2026-12-25, build 124757, Harrow v Q-Uber, one game each. Two finished Halleys on Zaphod's moon (required thrust 2) at 302 s: the enemy's Commander was dead at 318 to 328 s. Two on Harrow's own home planet on Pax at 700 s: with a build
  for the Commander that asks `HaveThrustToMovePlanet` and `WantCommanderOffPlanetByTeleporter` and has the task `TeleportFabberToPlanet`, the enemy's Commander was dead at 730 s and Harrow's lived. So its Commander left before the launch, by a way that wasn't read.
- What it means for an author: where the enemy lives on another planet this can win at once, for 40,000 metal a Halley. The AI's own home planet can be the one that flies.
- Also useful: no test on one planet says what stands on another, except counts over all planets. A cheap building that only one kind of planet gets, such as a wall, can carry such a message.
- Seen on 2026-12-31, build 124761, in series fe33 (Harrow v Q-Uber as Legion, 112 whole games on seven systems): **a launched planet can hit the AI's own home.** In 3 of 19 launches Harrow lost its Commander, 82 to 90 extractors, and 7 to 25 Umbrellas between the last sample and the end of the game, at most 18 s, and Q-Uber, which had no engines, lost next to nothing.
  Two of the three were on Pax, from both seats, at 1,579 and 1,567 s, and one on Monday Night at 1,544 s. On Pax the moon that flew and both homes circle the same gas giant, and on Monday Night the enemy's home circles Harrow's. That fits a collision on the way to the target.
  In the first of the Pax games the log has the end of the moon and of Harrow's home in the same millisecond, with Q-Uber on another planet. In the other two games the log ends before the second planet.
  The docs say that the AI waits while its own Commander is on the planet that flies or on the target. Nothing was seen that looks at the planets in between. Whether the base game's AI does the same to itself wasn't tried.
  Confirmed by the maintainer the same day: a planet in flight collides with any other planet or moon that overlaps its course, and the AI doesn't check for this. A player can cancel the move to prevent it, and the AI never does. That would explain these three losses, though the logs of headless games don't show the course, so it wasn't seen in them.
- What it means for an author: the AI launches by itself, and no build test looks at the course. Where the AI's own home can lie between the planet with the engines and the enemy, the only way to rule this out is not to build the engines there.
- Two games had all the engines of a planet finished and no launch: on Zaphod for 1,500 s, to the end, and on Monday Night for 180 s, until the engines were lost. In the first Harrow had bases of its own on Q-Uber's home. The docs name such a rule (a planet is no target where the AI's own economy and Commander are worth at least the enemy's), but its figures weren't logged.

### G53. An army that never grows on Piratical System
- Docs: `ai-engine.md` describes how the AI picks its main base and founds new ones. Nothing describes an army that stops founding bases while its home planet is free and nobody attacks it.
- Seen on 2026-12-26, builds 124757 and 124758, in 3 of 574 headless games on separate starts. All three were on Piratical System, two with Harrow's files and one with Q-Uber's, so Harrow's files alone aren't the cause. The army had 3 to 5 extractors, two factories, and five fabbers from 120 s to the end of the game at 960 s.
- The log of one of them has many bases founded on the home planet in the first two minutes, and then bases on other planets that each become the main base. The line "Reactivating main base. Nowhere else to run" isn't a sign of it: every game has it, up to 39 times.
- Not known: which rule stops it, and whether other maps can have it.

### G54. Transports that hover loaded for the rest of the game
- Docs: `TransportToPlanet` and `TransportToSafePlanet` are listed. Nothing says where the transport goes down, which planet it picks, or that it can fail to unload.
- Seen on 2026-12-26 in 132 recorded games, Harrow and other AIs v Queller AI or the base game's Absurd, builds 124757 and 124758. Some transports reach another planet, stop about 25 to 35 above the ground, and stay there with the fabber aboard until the game ends or they are shot: 9 of 9 on the
  moon of Demon's Den System (waterline 60, lava), 8 of 14 on the second planet of Experiencia (34), 4 of 13 on that of EVAK-TWO (31), and 5 of 5 on Piratical System (58 to 60, one game). On planets without water nearly all unload within 30 s.
- Both sides' transports go to the same few places, in different games, and a place that fails once fails every time. The places repeat between maps too, as directions from the planet's centre. So the engine probably picks from a fixed set of points and doesn't ask whether a land unit can stand there.
- What it costs: a loaded transport counts as presence, so `PlanetWithoutPresence` and `SafePlanetWithoutPresence` stop passing for that planet, and no task that looks for a planet without presence picks it again. The planet stays empty. It also holds its instance of the build entry.
- The planet that is picked first is the same in nearly every game on a map, but it is neither the nearest nor always the first in the list.
- Tested on 2026-12-26, build 124758, with the base game's Absurd on both sides and no server mod, in eight recorded games to 1,500 s. Six of 31 loaded transports never unloaded, in 3 of the 8 games. The six places are 19 to 29 above the height at which ships
  float on that planet, or on a planet with lava. A screenshot wasn't possible. The report went to the developers the same day.
- What it means for an author: an orbital fabber counts as no presence, so one that leaves before the first transport reaches the planet all the same, and raises a teleporter on ground that the placement test has accepted. `orb_lead` does that.
- **Orbital fabbers are too slow for it** (2026-12-29, one recorded game on EVAK-TWO): one lands on each of the two other planets at 400 and 615 s, for 1,300 metal each and 1,500 energy a second, and Harrow has 8 extractors at 314 s instead of 13. A series had -18% ±9 for it.
- **A transport unloads an air fabber anywhere** (2026-12-29, build 124761, four recorded games of Harrow's Legion with `ferry_air=1`, on Experiencia and EVAK-TWO). By its unit spec it carries `(Mobile & Land) | (Fabber & (Air | Naval))`. In 17 trips no air fabber stayed aboard for more than about 20 s, also on the planets where land
  fabbers do, and the first ones built a factory and a teleporter there. In the same games two of Q-Uber's transports, with land fabbers, stood loaded over the second planet for 400 and 660 s and more.
- **The pickup can fail.** In one of the four games the first four pairs of transport and air fabber never met. In one pair both stood still, 5 apart, for 240 s. In the others the fabber flew round the planet at its full speed with the transport straight above it, for two to eight minutes. Pairs that formed later in the same game
  took 20 to 40 s, as in the other three games. Why is not known; a fabber that is on the move when it's chosen may start it.

### G55. A tank that only mine vision sees
- Docs: `factions.md`, "What the minesweepers look for", says that an army that has seen the Exiles suspects mines, and gives the dead Tin as the reason. Nothing says that the Exiles' Stalker, an advanced tank for 1,000 metal, is hidden the same way: its spec puts it on the mine layer.
  The mines that the Hail lays (300 damage each) are too.
- Tested on 2026-12-26, build 124758, on a bench where Harrow leads both groups: Stalkers beat Bolts worth four times their metal, and lose to them completely when 5% of the Bolts' metal is in Meerkats. The numbers are in [testing.md](testing.md).
- Which units see it, from the unit specs: the Meerkat (150), the Hyena (80), and the Seizmic (150) for the Exiles, the Skitter (200), the Stitch (100), and the Mender (100) for the base game, the Investigator (150) and the Skitter's Legion twin for Legion, and the Runner (160) for the Bugs.
- What it means for an author: against the Exiles, scouts belong in the army for the whole game, and not only while mines are suspected. For the Exiles themselves, the Stalker is worth its metal only against an army without them.

### G56. An army without scouts never attacks
- Docs: the note on `CanAttackWithPoolUnitsLand` says that only places with enemies on the layer are considered. It doesn't say that they must be known, or what an army looks like that knows of none.
- Seen on 2026-12-26, build 124758, on Castle, with Harrow's Bugs against Q-Uber's: without scouts the test passed in about 3% of the checks, `EnemySurfacePresenceOnPlanet` in nearly all, and up to 419 units stood at home while the army lost its extractors. With two Runners, and nothing else
  changed, the test passed in nearly all. `neural_data_mod` at 1.5, 2, and 3 made no difference.
- What it means for an author: a faction that has no air scout needs a land scout. When an army stays at home, look at its scouts first.

### G57. One hovering ship keeps a whole fleet at home
- Docs: the notes on `CanAttackWithPoolUnits` and `NavalAttack` say how a place is chosen. Nothing says that a unit in the group can make the test fail everywhere.
- Tested on 2026-12-26, build 124758, on Skaro and Bayrange, with Harrow's Exiles against Q-Uber's. The naval template takes `Naval & Offense & Mobile`. With Skiffs (`t_hover_skiff`, types `Naval` and `Hover`) in the pool the test failed at every check in six
  games of 700 s. Without them, and with Crocs and Mortars only, it passed at nearly every check in four. With Hardtacks (`WaterHover`) it failed for up to 48 s at a time. The numbers are in [testing.md](testing.md).
- Not known: why. The Skiff's way over land and the ships' way over water may have no common start.
- What it means for an author: leave `Hover` out of a naval template (`Naval & Offense - Hover`), and give hovering ships a group of their own.

### G58. Power that is enough for one faction isn't for another
- Docs: `factions.md` says which entries a faction needs for its own units. Nothing says that the same army costs more energy in one faction than in another, or which units use energy while they stand.
- From the unit specs, build 124758: a basic land factory uses 25 energy for each metal it spends in the base game, 25 and 37 for the Bugs, and 45 for Legion and the Exiles. A power plant costs 400 metal and gives 600 energy in all four. A basic radar uses 150 energy a second, 300 for Legion and the
  Bugs, and a Meerkat uses 150.
- Seen on 2026-12-27 in 249 games of the Exiles against Q-Uber's: Harrow left 8 to 11% of its metal income unspent from 540 s on, with its energy store empty in half of the checks from 780 s on. The numbers are in [testing.md](testing.md).
- What it means for an author: count power against what the faction's own factories use, and count what radars and detectors use all the time.

### G59. What the unit cap counts, and what stops at it

`ai-engine.md` says that `unit_cap` caps how many units the army keeps alive, and no more. In Harrow's games the number of **mobile** units stops at the cap (4,000, 4,001, and 4,001 with a cap of 4,000, for 1,000 seconds and more), and structures don't count (134 to 453 on top).
A direct test with a cap of 300 (Bugs against themselves, one side at the cap from 720 to 2,400 s) shows the same for mobile units and structures, and that the cap isn't sharp: 290 to 404 mobile units with up to 173 factories, and land and air fabbers together still rose from 20 to 58. Why it goes over isn't known; units that are still being built may not count.
At the cap the factories make little more than what replaces the losses, and that goes for fabbers and transports too. **Answered by the developers on 2026-12-28**, from the code: only factories that build units stop, the Orbital Launcher and the Unit Cannon among them. Nuclear launchers go on, and each stored missile counts as a unit.
Scouts and orbital fabbers are among what stops, so AIs on separate planets may never find each other.
This entry first said that missiles stop too. That was inferred from hit rates and is wrong: in a test with a cap of 150, launchers were loaded at the cap, about as fast as without it, and the hit rates come from the enemy's size ([testing.md](testing.md)).
Q-Uber, with a cap of 3,000 by `tier-inventory.md`, stops the same way: 25 of its games of 20 minutes and more got there, and it won 10 and left 15 undecided ([Queller-AI #468](https://github.com/Quitch/Queller-AI/issues/468)). How much of that the cap causes isn't known. For the docs: what counts, what stops, and the advice to give every entry that builds army units without end a limit below the cap.

### G60. Ships near a base hold the whole land army at home

- Docs: the base threat response in `ai-engine.md` takes the whole pool when the enemy at a base has land **or naval** threat, and lets go when no known enemy's reach overlaps the base's outer radius. Nothing says what that means when the enemy is a fleet that land units can't reach, or that such a fleet also makes the base not Active, so that its fabbers get no build.
- Seen on 2026-12-28, build 124758, Harrow's Exiles against Q-Uber's. In a recorded loss on Moment, 9.8 thousand metal of land army stands at home against 1.6 thousand from 505 s until the game is lost, with ships in reach of a base in 90% of the readings. In a debug game there the attack entries fail on `UnitPoolCount` at nearly every check.
- In 863 games, a side with 1.25 times the enemy's land army at 600 s scores 74 to 78% when the enemy has fewer ships or hardly any, 39% when it has up to twice as many, and 16% beyond that. The table is in [testing.md](testing.md). That is a link, and other causes can be behind both.
- Not known: whether units that can't reach a ship are kept for good, or only until the threat memory fades.
- What it means for an author: on a map with water, ships that keep the enemy's fleet away from the bases also free the land army. Count them against the enemy's (`PlanetHighestEnemyArmyThreatRatio` with `Naval` on both sides), and remember that it gives 2 to a side without ships.

### G61. A flying teleporter never gets into the unit pool

- Docs: `ai-engine.md` says that teleporters are kept out of the pool that platoons draw from, and transports aren't. Legion's Comet (`l_flying_teleporter`: `Transport`, `Teleporter`, `Air`, `Mobile`, `Interplanetary`) is both.
- Tested on 2026-12-29, build 124761: a script put two Comets and an orbital transport beside Harrow's Commander at 30 s. `UnitPoolCount` never counted a Comet in 170 to 470 s of checks, neither on the planet nor in all, and an entry that asks for a transport in the pool passed. So no platoon can take a Comet anywhere.
- What it means for an author: leave it out of the build lists. An AI can only build it and let it stand.

### G62. A second orbital fabber on its way to another planet never leaves

- Docs: `ai-engine.md` says that `OrbitalFabberMoveToPlanet` sent two orbital fabbers to other planets, "one at a time". Nothing says what happens to one that takes the task while another is under way or already there.
- Tested on 2026-12-30, build 124761, on Annihilator System (two planets) against an Idle AI and Q-Uber. A script put three orbital fabbers over Harrow's Commander, and probe entries logged where they were.

  | The three are made | Games | What left |
  |---|---|---|
  | in the same tick, so that all three take the task in it | 5 | all three |
  | 20 to 30 s apart, each takes the task at once (`instance_count` 3 or 1, `OrbitalFabberMoveToPlanet` or `…ToSafePlanet`) | 3 | the first |
  | 20 to 30 s apart, and none may go before all three stand | 1 | one. The three took the task in three ticks, 4 to 33 ms of the log apart |
  | as one item with two helpers (`min_num_assisters` 2) | 1 | the builder, not its helpers |
  | after they built an Anchor together | 4 | one. The other two came free in later ticks |

- The others kept the task and stood in orbit at home to the end of the game, up to 200 s in the tests and 1,300 s in a recorded game. An entry with this task counts them as busy, so its instances run out.
- The same day in whole games as Legion against Q-Uber: of six orbital fabbers that took the task within 2.4 s, none left. A second fabber also hangs when the first one goes to a third planet.
- `PlanetWithoutPresence` stays true the whole time, as an orbital fabber never counts for it. So the test that the entries use doesn't prevent it. `PlanetOrGasGiantWithoutPresence` does, because an orbital fabber holds a planet for that one: the trip of Legion's titan asks for it (`v/lb16f` and later).
- `PlanetWithoutPresence` turns false when one of our **transports with a land fabber** is on its way to the planet or hangs over it (G54). In whole games that shut the enemy's planet for the orbital fabber in 99% of the checks, up to 1.93 million times in one game, and it never left.
- **Answered since** (Queller AI's `ai-engine.md`, "Which planet, and which test fits which task", read 2027-01-01): the task leaves out a planet that an orbital fabber holds or flies to, and `PlanetWithoutPresence` doesn't. So the entry passes, the task finds no planet, and a fabber whose move finds none isn't given anything else to do.
- What it means for an author: send one orbital fabber at a time, and test `SafePlanetOrGasGiantWithoutPresence` or `UnitCountInCelestialTransit` for it.

### G63. Extractors from an orbital fabber give orbital attacks their land rally point

- Docs: an orbital attack needs a land rally point on the target planet, which needs something of the AI's with economic value there, and the advice is to send land fabbers with the group. Whether an orbital fabber counts is open.
- Tested on 2026-12-30, build 124761, with one orbital fabber sent to an Idle AI's planet and the game paused four or five times, so that the log showed the rally points:

  | What the orbital fabber builds there | Games | Land rally point |
  |---|---|---|
  | nothing yet | 7 | none |
  | extractors only | 3 | at the first pause (130 to 140 s, 70 to 80 s after the fabber was made) in two games, from the second one (180 s) on in all three |
  | a teleporter only, or before the extractors | 6 | in the four games in which it got finished, from the next pause on. Never before |

- So the fabber itself doesn't count, and an extractor and a teleporter do. An extractor stands within seconds, and a teleporter takes 22 s of the fabber's build arm.
- With Q-Uber as Legion on that planet, two orbital fabbers beside 12 of Legion's lasers and 20 fighters gave a land rally point there in five of six games, at 12 of 30 pauses. Without them there was none at 26 pauses of six games.
- What we have in orbit doesn't give the point: radar satellites in none of six bench games, orbital probes in one of six.
- The point alone wasn't enough for Legion's lasers: the Commander lived to 520 s in all 12 games. In one they shot power plants and extractors, and in the others next to nothing. Why isn't known yet. The base game's lasers killed it in 5 of 6 games with fabbers and power plants on the ground.

### G64. How an entry can tell that the enemy lives on another planet

- Docs: `AloneOnPlanet` and the tests for a remembered Commander are listed. Nothing says which of them tells a shared starting planet from separate ones.
- Tested on 2026-12-30, build 124761, in 14 games to 900 s against Q-Uber as Legion, with probe entries that were checked once a tick on the home planet:

  | Test | Both start on one planet (9 maps) | Separate starts (5 maps) |
  |---|---|---|
  | no enemy Commander remembered here | true most of the time from 360 to 660 s on, on 6 maps, and for two minutes on EVAK-TWO | always true |
  | `AloneOnPlanet` | never on 7 maps, in 1% of the checks of one minute on Basilica, and from 633 s on EVAK, when the enemy had nothing left there | first true at 247 to 426 s on all 5, and then on and off |

- `AloneOnPlanet` can also be true before anything has been scouted (the developers, 2026-12-27). In these games it wasn't before 247 s.
- What it means for an author: a missing Commander proves nothing after some minutes. `AloneOnPlanet` tells the two apart, but it goes off with every visitor. Harrow builds a wall when it's true, and its other entries count walls.

### G65. An enemy transport that hangs over a small planet keeps the base there on alert

- Docs: a transport can stop above water or lava with its fabber aboard, and shuts the planet to its own side. What it does to the other side isn't there.
- Seen on 2026-12-30, build 124761, in a recorded game on Demon's Den (Harrow against Q-Uber as Legion): one of Q-Uber's hung over Hell Raiser at a radius of about 279, near the ground, from before 457 s to the end at 1,297 s. The AI's `AntiSurface` threat for it is 1, and 5 with a second unit there.
- Any `AntiSurface` above zero inside a base's outer radius puts the base on alert, and a base on alert gives ordinary fabbers no builds. On that moon nine of Harrow's fabbers had no work from 760 s on, once the base had grown to about 343 from the transport.
- Corrected on 2026-12-31: the alert isn't the whole reason, and perhaps not the main one. In a logged game on the same map the base there was `Active` all the time, and the fabbers stood idle for want of room (gap G67). In the other seat it was threatened from about 700 s on.
- Orbital fighters fly at a radius of about 650 there and reach 200, so they pass above it. Umbrellas (range 350) at 345 and more from it didn't shoot it down in 300 s and more.
- What brings such a transport down, counted on 2026-12-31 in 330 recordings of client games, without an orbital fighter over the planet: one goes in about 1,300 s of hanging where nothing is near it, one in 90 s with an Umbrella within 150, one in 128 s within 230, and one in 198 s within 350 (15 cases together). A mobile anti-air unit within 150 needs about 25 s (35 cases) and an air fighter within 200 about 40 s (44 cases). So units with a weapon against aircraft can hit it, and an Umbrella does so far less often than its range suggests.
  On Hell Raiser none of 18 ever went down. Harrow never had anti-air near them, and its nearest building stood 299 to 345 away.
- That planet's rally points stay (0,0,0) while it's on alert, so an orbital attack task doesn't start there.
- What it means for an author: a base on a small moon that is needed late needs its defences before that, or an entry that a base on alert still builds. Which entries those are isn't known.

### G66. How many missiles an anti-nuke stops

- Docs: ai-engine.md says that the AI wants more ready missiles than the anti-nukes that it counts, and that this count is nearly always zero. What the anti-nukes then do to the missiles isn't there.
- Found on a bench on 2026-12-30, build 124761, Legion's launchers and anti-nukes, one or two games for each case, everything of the defender's inside the range of 300: one anti-nuke with its four interceptors stopped waves of two and four and let the Commander die to eight. Two stopped eight and sixteen, and so did four.
- The AI fired all the same: in the games that were logged, every launcher loaded again after the first wave. So launchers against a covered base cost 30,000 metal a missile for nothing, and the AI doesn't choose another target for that reason.
- For a bench of this kind: a script has to give each unit an orientation that is upright at its place (the docs say so for structures), and Legion's advanced radar satellite shoots at the ground, so it can't be used just to see.

### G67. Room for a planet engine on a small moon, and negative clearances

- Docs: the candidate sites of `CanFindPlaceToBuild` are a square grid of one base radius around the base, tested once for the ground. Nothing says how often that leaves no site at all, or what a negative `buffer` does.
- Tested on 2026-12-31, build 124761, with Legion's engine (65 by 61) and 18 advanced fabbers put down on the moon, against an idle enemy:
  - Hell Raiser (Demon's Den, radius 250, lava): of twelve places five have room at the usual clearances and one more at some of them. The place where the AI's own transports land has none, or next to none. Clew (Piratical) and Zaphod Beta, of the same size, have room at every clearance from 0 to 8.
  - With `buffer` at -25, -30, and -35 the test passes at places that fail otherwise. No engine was built there in 240 s. None was built at places with room either, so an entry with such a clearance never builds.
  - At a place with room one engine stood after 260 s, and a second one never followed, whichever clearance was asked for.
- In whole games this looked like idle fabbers: the base was `Active`, and the test failed in thousands of checks.
- What it means for an author: an entry for a large building on a small moon should be tested on that moon. Where it has no room, everything built there on the way to it is lost.

### G68. On a new base a teleporter waits behind the basic factories

- Docs: the basic factories come first when a base looks for room, and every other pair of footprint and clearance joins the queue when an item first asks for it. What this does to a base that a transport has just founded isn't there.
- Seen on 2026-12-31 in 28 recorded client games with shared starts (Legion, build 124761). Harrow's entry for a teleporter on another planet stands above its basic factories, and both had their room test. After 41 of 52 landings the fabber began a factory all the same, and the teleporter came 86 s (ground fabbers) or 108 s (air fabbers) after the landing.
- With a test on the factory that asks for a Commander or a teleporter on its planet one of 24 landings in nine recorded games began with a factory, and 17 with a teleporter, 11 s (ground) and 16 s (air) after the landing.
- What it means for an author: a priority alone doesn't put a teleporter, or anything else, before the first factory of a new base. The factory's entry needs a condition.

### G69. An orbital fabber lands on the near side and flies to its site

- Docs: a trip ends at a place without a known enemy weapon against orbit within a base radius. How far the fabber's first building is from there isn't.
- Seen on 2026-12-31 in recorded games and in logged ones on Zaphod: the item for the teleporter passed as soon as the fabber was there, in 9 of 10 trips. The fabber then flew for up to 100 s at its speed of 20 to the site it was given, across the enemy's planet. Six of eight in two games began nothing, and enemy fighters in orbit about 210 away shot them.

### G70. Rules against neighbours don't see what is ordered at the same moment

- Docs: a `unit_count_rules` rule counts units whose body touches the range. An ordered building that isn't begun has no body, and the docs don't say what follows for an item with an `instance_count` above one.
- Seen on 2026-12-31 in recorded games: an item for Umbrellas with `instance_count` 3 and a rule for none within 200 had three begun at once side by side. With an `instance_count` of 1 and helpers they stood apart.

### G72. The first trip goes to the enemy's home

- Docs: the planet with the highest score wins, and the score falls with the enemies known there. What that means for the first trip of a game isn't said.
- Seen on 2026-12-31 in 37 recorded games on seven maps with separate starts, build 124761: on Zaphod, Gaf, Annihilator, and Piratical 26 of Harrow's 27 first trips went to the enemy's home, and 21 of 27 of Q-Uber's. The next one followed to a free planet, usually within 30 s.

### G71. Where no teleporter is ever begun

- Docs: neither a transport nor an orbital fabber lands within a base radius of a known weapon against orbit. What that does on a whole planet isn't there.
- Counted on 2026-12-31 in 14 recorded games: of 266 teleporters that a side began on the other's home, 248 were more than 350 from the nearest Umbrella, 7 were nearer, and 11 came before there was one. 350 is the reach of Legion's Umbrella.
- 12 Umbrellas that stand 200 apart would reach over about 80% of a home planet with a radius of 500, and 16 over 85 to 89%. In four recorded games with 35 to 49 of them, 41 to 71% was the most, because other items build theirs side by side.

### G73. An energy spot that only an orbital fabber can use stops new bases

- Docs: the AI founds a new base only when no usable base has at least half of its kept spots free, metal and energy spots counted together, and an army that can't build the geothermal plant doesn't count energy spots. What makes an army one that can isn't said.
- Seen on 2027-01-01 in three games with probe entries, build 124763, the Exiles on Zaphod: from the moment their first orbital launcher was finished, at 145, 205, and 402 s, `BaseHasEmptyEnergySpot` was true at one base, and no base was founded on that planet any more. The launcher makes the base game's orbital fabber, which can build the plant. None of the Exiles' own fabbers can.
- Counted on 2027-01-01 in 32 openings of 400 s on Monday Night, the Exiles against an enemy that does nothing, with the same probes. While a base on the home planet had an empty metal spot, 488 bases were founded in 442 s of the log's time. While the only empty spot was an energy spot, 1 was founded in 213 s. `UnableToExpand` stays false in that state, so no entry can test for it that way.
- **Correction** (2027-01-02): the launcher isn't what turns it on. In four logged openings of the Exiles on Zaphod the energy spot counted within half a second of the founding of the base that has it, at 40, 148, 180, and 306 s, and in three of them no launcher stood yet. That fits `ai-engine.md`: an army can build what it can reach through its factories and fabbers. In the three games above, a launcher and such a base came at the same moment.
- **It can stop an AI for the whole game** (2027-01-02). In the first of those openings the base with the energy spot was the fourth and last, and 300 s later there were still four bases and three extractors. Every item that could have filled the spot asked for more extractors: Harrow's launcher for 9. Such an item needs a way in for an AI that has stopped growing (testing.md, "Openings that stand still").
- So entries for a faction like that need one that builds the plant with an orbital fabber, and one that makes the fabber. With both, the pause between new bases was over 200 s in 1 of 14 whole games, from 2 to 4 of 7 in four versions without (testing.md, "The Exiles on Orbital maps").

### G74. Who asked first about a free metal spot

- Docs: a shared answer to `CanFindMetalSpotToBuildBasic` is reported, and not tested.
- Still not tested on its own. `spot_ways` writes an entry for each way of moving, each with its own `value0` in the test, so that no answer can be shared. In eight games to 1,000 s it changed nothing that stands out from chance (2027-01-01). A probe with a walking and a flying fabber at one base with a spot under water would settle it.

### G75. A minimum of helpers stops the Exiles' basic fabbers too (confirmed 2027-01-01)

- Docs: while a build has fewer helpers than its `min_num_assisters`, the other fabbers on the planet that could help skip every item of its priority or below, and one that has no way to the build is held back as well. They name combat fabbers as the ones whose build arm sets `can_only_assist_with_buildable_items`.
- The basic fabbers of the Exiles have that build arm too (`t_build_arm`, version in use on 2027-01-01). Nothing says whether a fabber that can't help because of it is held back.
- Seen on 2027-01-01 in two recorded games on Annihilator, build 124763: with a Catalyst under construction, whose entry has a minimum of 12, the jobs that basic fabbers on that planet began fell from 24 and 20 a minute to 1 and 4, for five to seven minutes, and 7 to 9% of them had a job, from 35 to 37%.
- The counter-test: in two recorded games of a version without the minimum 37% and 21% of them had a job while the Catalyst was under construction, from 37% and 32% before. So a fabber that can't help because of its build arm is held back.
- Ordered by hand in a sandbox (124763): an advanced bot fabber of the Exiles began an anti-nuke, which their basic fabbers can't build. One of those stood as near to it as a basic bot fabber of the base game, which can't build it either. The base game's helped at once. The Exiles' one took the `assist` order, on the building and on the builder, and never had a `build_target`; `repair` did nothing either. It then helped with a pylon, which it can build, at once. So it is the build arm of this mod, not a rule of the game.
- It costs less than it looks: over 11 and 10 games to 1,200 s the version without these minimums had no lead in income (testing.md, "The Exiles on Orbital maps").

### G76. An entry that passes its tests for ever and is never built

- Docs: without `CanFindPlaceToBuild` an item whose task finds no site passes again and again, and the fabber gets to nothing below it. With the test that lasts up to 30 seconds. The AI takes the first site that the builder can get within build range of. Whether the test asks for that too isn't said.
- Seen on 2027-01-01 in one recorded game with every test logged, build 124763, the Exiles on Hell Raiser (Demon's Den, radius 250, lava): from 254 s on a single hovering fabber stood on that moon. An entry for an air factory, with `CanFindPlaceToBuild`, passed 1,863 times in 400 s. Nothing was begun, and no entry below it was asked.
- In a bench on the same moon it happened at 8 of 12 places with a hovering fabber, and at none with a flying one (testing.md, "Hell Raiser takes no teleporter at the usual clearance").
- **Correction** (2027-01-01): this said that the likely reason is a site that the fabber can't reach, and that the test doesn't ask. By the engine's source the test does ask whether the builder can get within build range of a site. So the reason is open.
- **Answered** (2027-01-01, tested in another bench on build 124763, and now in `ai-engine.md`, "`AreaBuild` and the advanced extractor"): a ground fabber stalls, hovering or not, when every site that it can use is more than 1.5 base radii away and it can't stand on the exact middle of any. The task asks for a route to the middle and gives up. Aircraft don't need the ground. It fits all eight places here. The logs of that bench have 4.9 to 5.1 passes in each second of game time at every one of them, so the task outlived its first tick, and that rules out that it found no site (about ten passes a second). The missing route is inferred, because the log doesn't show the site. Why Harrow stalls at so many places there is known since 2027-01-02 as well: it had 3 to 19 bases on the moon, because its personality has `per_expansion_delay` at 0. Where one base has no site, the AI tries the next one, and that can be far from the fabber. In the other bench a hovering fabber stalled at 23 of 36 places with the delay at 0, and at 1 of 36 while there was one base. Most of those places then had no site at all, so a delay saves the fabber's time and builds no more ([#500](https://github.com/Quitch/Queller-AI/pull/500)).
