# Releasing

There can be a release each time one faction passes a step against one opponent, by the rules in [testing](testing.md). It needs a re-check of every other target that the new version could have changed.

## Versions

`<major>.<minor>.<patch>-<name>`, for example `1.0.0-m2d`. The last part is the name that the version has in [testing](testing.md), so its results can be found there. The build of Planetary Annihilation that it was tested
on is in `modinfo.json`.
A faction that Harrow learns to play raises the minor version.

## The two branches

Work happens on `develop`. `main` is what players get: Community Mods reads `modinfo.json` on it, and makes the zip from it. `main` has `develop`'s files with these differences, and no others:

| On `main` | Why |
|---|---|
| `modinfo.json` has the identifier `com.pa.quitch.harrow` and the name `Harrow AI` | `develop` has `-dev` and `DEV`, so that a working copy can stand beside the released mod |
| The `icon` in `modinfo.json` is the copy on `main` | A change to the icon on `develop` reaches players with the next release, and not before |
| Every JSON file in `pa/` is minified | Smaller files for players. On `develop` a change to the data can be read |

`tools/release.py` makes every commit on `main`. Don't merge or commit there by hand, because the next release would drop it.

A zip made from `main` holds the mod, `README.md`, `CHANGELOG.md`, and `LICENSE`. `.gitattributes` leaves out everything else, and the tool refuses a zip that holds anything more. A new file at the top
level needs a line there.

## Making a release

1. In `CHANGELOG.md`, put a heading `## v<version> - <date>` over what changed for players.
   Bring the results in `README.md` and the `description` in `modinfo.json` up to date. The description is what players read in Community Mods, so it names each faction with the opponents that it has beaten, and says so when a faction hasn't beaten one of them yet.
2. In `tools/`, run `python release.py prep`. It stops if the mod in the repository isn't the generated version with that name in `work/v/`, or if the
   version is tagged already. It writes the version, the date, and the installed game's build into `modinfo.json`, so run it on the build that the version was tested on.
3. Get that into `develop` with a pull request.
4. Run `python release.py main`. It makes the commit on the local `main`, checks that the zip holds the named version, and puts the zip and the release notes in `work/release/`. It pushes nothing.
5. Try the zip in the game: unpack it into `server_mods/harrow-test/`, put `-dev` back at the end of the identifier in its `modinfo.json`, and play one game for each faction. Don't use the released identifier: Harrow is listed in
   Community Mods, which replaces a zip under that name with the published one at every start, and turns a folder off. On 2026-12-27 the old version played the first test game of `v1.1.0-l5` in this way.
6. Run the first command that the tool printed. It pushes `main`, and that's the step that ships.
7. Look at `main` on GitHub, because it's the last chance: `modinfo.json`, the changelog, and what a downloaded zip of the branch holds.
8. Run the second command. It makes the GitHub release, with the zip in it, on the commit that the tool made. It fails if that commit isn't on GitHub.

The repository has immutable releases: the name of a released tag can't be used again, not even after the release is deleted. Fix a bad release with a new version.
