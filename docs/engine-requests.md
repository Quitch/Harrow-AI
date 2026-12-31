# Engine requests

What the AI engine, its JSON, or the server's script can't do, where that keeps Harrow from getting better or from being tested. Each entry can become a request to PA's developers. Bugs aren't listed here: they are reported on their own. What the documentation doesn't explain is in the [documentation gaps](documentation-gaps.md).

## When an entry becomes a request

An entry is written down as soon as a limit is met. It goes to the developers only when all of this is true:

1. **The cost is measured** in games, with the build number.
2. **A workaround in the JSON was tried** and isn't enough.
3. **The stock AI has the problem too**, shown in a game without mods.

What to keep in mind:

- A weakness of Harrow's isn't a limit of the engine if another AI does better on the same engine. The Exiles lose 8 to 16 fabbers in ten minutes where Q-Uber loses 2 or 3: that is Harrow's to solve.
- New behaviour should be off by default, so that no other AI changes.
- A new feature is there for every AI, so Harrow's score against another AI may not rise.
- A change to the engine can mean that results on older builds no longer hold, and that series have to be played again.
- One or two requests go out at a time, and known bugs come first.

A request also says **where it belongs among the other work** that the developers have, and why: how often the problem comes up, whether there is a way around it, and what else depends on it. That part isn't in this file, because their list isn't public.

An entry about testing alone (R2) changes no AI's play, so the first and third rule don't fit it. It says what can't be measured instead.

## Entries

| Entry | Limit | State |
|---|---|---|
| R1 | Home defence takes every free land unit | Needs a test with the stock AI |
| R2 | A match without a client can't tell where a unit stands | With the developers since 2026-12-29. |
| R3 | No test tells a loaded nuke launcher from an empty one | Recorded only: there is a workaround |
| R4 | No test for how long a game has run | Recorded only: no measured cost |

### R1. Home defence takes every free land unit

- **Limit:** once a second, a threat at any base takes all land units in the pool except scouts, however small the threat is. At the main base and near it, they go even if they're too weak to win; farther away, only if they match the threat, have a route to the base, and aren't too far off. Ships count as a threat like land units do, and nothing asks whether a land unit can reach a ship. The AI remembers a unit out of sight at full threat for four minutes. Nothing in the JSON sets how many units go, or against what. (From the developers' answer of 2026-12-24, read from the code of build 124757.)
- **Cost:** in 178 of 201 readings with 20 or more land units on the planet, the pool held none or one of them (build 124757, Harrow against Absurd, [gap G34](documentation-gaps.md)). An attack group forms from the pool, so it has to wait. In 863 games of the Exiles against Q-Uber, a side with at least 1.25 times the enemy's land army at 600 s scored 74 to 78% against fewer ships or hardly any, 39% against up to twice its own, and 16% against more ([gap G60](documentation-gaps.md)). That is a link and not a proof: a side that loses at sea may be losing elsewhere too.
- **Tried:** more ships of its own, earlier (`sea_r=0.6` with +7% and `lake=0.3` with +12%, both ±5, in series fe28). It helps, and the Exiles' next version still missed its Hybrid milestone against Q-Uber with 58%.
- **Request:** send what the threat needs and not the whole pool, and only units that can reach the enemy.
- **Would allow:** attacks that go on while a base is under a small threat, and a land army that isn't held at home by a fleet.
- **Before it's sent:** show it with the stock AI on both sides, on a map with land and sea. Not known yet: whether units that can't reach a ship are kept for good, or only until the AI forgets the ship.

### R2. A match without a client can't tell where a unit stands

- **Limit:** in the server's script a unit has `spec`, `id`, `army`, `dead`, `isCommander`, and `isUnitType()`. It has no position, planet, or health (listed from a live unit on build 124761, 2026-12-29).
- **Cost:** where an army stands, which way fabbers die, and whether a transport hangs over a planet can only be seen in recordings from the game client. Those run at five times the game's speed and need a client for each game, while headless games are set to twenty times and run side by side. So such a question gets a few games instead of a series.
- **Tried:** counts of units by type, taken every few seconds. They show what was lost, and not where.
- **Request:** the planet and the position of a unit, for reading only. Health would help too.
- **The developers' answer (2026-12-29):** it looks like a small addition, because a script's effect objects already have a `position` that can be read. It wouldn't change the game or the AI. Whether and when it gets built is open.
- **One call for all units (their question of the same day):** a single call that returns type, planet, and position of all of an army's units would suit us better than asking each unit, because all values then come from one moment. It needs the unit's `id` and full `spec` path, and a list of unit types to choose from.
- **Would allow:** questions about place in whole series of games, for Harrow and for reports to the developers.

### R3. No test tells a loaded nuke launcher from an empty one

- **Limit:** a finished missile isn't counted by any unit test, and no platoon condition sees it (the developers' answer of 2026-12-25, [gap G45](documentation-gaps.md)).
- **Cost:** an entry can't wait for a second missile, so one missile may go alone.
- **Workaround:** the missile entry asks for two finished launchers. Both missiles then start and finish together, and the group fires both. It worked on the bench. Harrow has it as the option `salvo`, which is off, because launchers that wait for each other won no more games in series fl12.
- **Request, if it's ever needed:** a test that counts loaded launchers.

### R4. No test for how long a game has run

- **Limit:** the documented build conditions have none for the game's time.
- **Cost:** not measured. Harrow's entries use counts instead (extractors, factories, the army), which stand still when a game does.
- **To find out first:** whether an entry that opens after some minutes would win games that the counts lose. An earlier advanced factory for the Exiles, for example, cost points in long games as well (series fe23 in [testing](testing.md)).

## With the developers already

- **Attack groups that meet before they attack**, with a time limit as the switch. Harrow owes the A/B games once it's in a build.
