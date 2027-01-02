"""Makes a release. See docs/releasing.md.
python release.py prep                  writes the version, build, and date from CHANGELOG.md into modinfo.json
python release.py main [trailer ...]    makes the commit for players on the local branch main, and its zip. Pushes nothing"""
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile

import package
from paths import PA, REPO, WORK

HEADING = re.compile(r"## v(\d+\.\d+\.\d+-(\w+)) - (\d{4}-\d{2}-\d{2})")
MODINFO = "modinfo.json"
ICON_HERE, ICON_THERE = "/develop/images/", "/main/images/"
FOR_PLAYERS = {"LICENSE", "README.md", "CHANGELOG.md", MODINFO, "pa", "ui"}


def git(*args, repo=REPO, **env):
    done = subprocess.run(["git", *args], cwd=repo, env={**os.environ, **env}, capture_output=True, encoding="utf8")
    if done.returncode:
        sys.exit("git %s: %s" % (" ".join(args), done.stderr.strip()))
    return done.stdout.strip()


def newest(changelog):
    """Version, the name of the generated version that it holds, date, and notes of the first entry"""
    parts = re.split(r"^(?=## )", changelog.replace("\r\n", "\n"), flags=re.M)
    entry = parts[1] if len(parts) > 1 else ""
    heading, _, notes = entry.partition("\n")
    found = HEADING.fullmatch(heading.strip())
    if not found:
        sys.exit("CHANGELOG.md must start with an entry like ## v1.0.0-m2d - 2026-12-26, and has %r" % heading)
    return found[1], found[2], found[3], notes.strip() + "\n"


def refuse_a_used_tag(version, repo):
    git("fetch", "--quiet", "--tags", "origin", repo=repo)
    if git("tag", "--list", "v" + version, repo=repo):
        sys.exit("v%s is tagged already" % version)


def contents(folder):
    """What every file under a folder says, without a difference in line ends, or in the white space of JSON"""
    out = {}
    for place, _, names in os.walk(folder):
        for name in names:
            with open(os.path.join(place, name), encoding="utf8") as f:
                out[os.path.relpath(os.path.join(place, name), folder)] = json.load(f) if name.endswith(".json") else f.read()
    return out


def refuse_another_version(name, mod, work):
    """A folder with the mod must hold the generated version that the changelog names"""
    tree = os.path.join(work, "v", name)
    if not os.path.exists(os.path.join(tree, "personality.json")):
        sys.exit("no generated version in " + tree)
    with tempfile.TemporaryDirectory() as folder:
        package.main(tree, folder)
        for part in ("pa", "ui"):
            if contents(os.path.join(folder, part)) != contents(os.path.join(mod, part)):
                sys.exit("%s/ isn't what package.py makes of %s" % (part, name))


def prep(repo=REPO, install=PA, work=WORK):
    with open(os.path.join(repo, "CHANGELOG.md"), encoding="utf8") as f:
        version, name, date, _ = newest(f.read())
    with open(os.path.join(install, "build.txt"), encoding="utf8") as f:
        build = f.read().strip()
    refuse_another_version(name, repo, work)
    refuse_a_used_tag(version, repo)
    path = os.path.join(repo, MODINFO)
    with open(path, encoding="utf8") as f:
        info = json.load(f)
    info.update(version=version, build=build, date=date)
    with open(path, "w", newline="\n", encoding="utf8") as f:
        f.write(as_text(info))
    print("modinfo.json: version %s, build %s, date %s" % (version, build, date))


def as_text(info):
    return json.dumps(info, indent=2, ensure_ascii=False) + "\n"


def for_players(info):
    """modinfo.json without the marks of a working copy"""
    if not (info["identifier"].endswith("-dev") and info["display_name"].endswith(" DEV")):
        sys.exit("develop's modinfo.json should have an identifier that ends in -dev, and a name that ends in DEV")
    if ICON_HERE not in info["icon"]:
        sys.exit("develop's modinfo.json should have an icon in %s" % ICON_HERE)
    return {**info, "identifier": info["identifier"][:-len("-dev")], "display_name": info["display_name"][:-len(" DEV")], "icon": info["icon"].replace(ICON_HERE, ICON_THERE)}


def player_tree(info, repo):
    """develop's tree with another modinfo.json and the mod's data minified. It has an index of its own, so that the working copy stays as it is"""
    data = [name for name in git("ls-tree", "-r", "--name-only", "develop", "pa", repo=repo).splitlines() if name.endswith(".json")]
    texts = {name: json.dumps(json.loads(git("show", "develop:" + name, repo=repo)), separators=(",", ":"), ensure_ascii=False) for name in data}
    texts[MODINFO] = as_text(info)
    with tempfile.TemporaryDirectory() as folder:
        path, index = os.path.join(folder, "text"), os.path.join(folder, "index")
        git("read-tree", "develop", repo=repo, GIT_INDEX_FILE=index)
        for name, text in texts.items():
            with open(path, "w", newline="\n", encoding="utf8") as f:
                f.write(text)
            blob = git("hash-object", "-w", "--no-filters", path, repo=repo)
            git("update-index", "--cacheinfo", "100644,%s,%s" % (blob, name), repo=repo, GIT_INDEX_FILE=index)
        return git("write-tree", repo=repo, GIT_INDEX_FILE=index)


def archive(commit, path, name, repo, work):
    """The zip, checked: the same rules of .gitattributes apply to the one that Community Mods makes, and it has Linux line ends"""
    git("-c", "core.autocrlf=false", "-c", "core.eol=lf", "archive", "--format=zip", "--output", path, commit, repo=repo)
    with tempfile.TemporaryDirectory() as folder:
        with zipfile.ZipFile(path) as z:
            z.extractall(folder)
        found = set(os.listdir(folder))
        if found != FOR_PLAYERS:
            sys.exit("the zip should hold %s, and the difference is %s" % (sorted(FOR_PLAYERS), sorted(found ^ FOR_PLAYERS)))
        refuse_another_version(name, folder, work)


def main(trailers=(), repo=REPO, work=WORK):
    git("fetch", "--quiet", "origin", repo=repo)
    if git("rev-parse", "develop", repo=repo) != git("rev-parse", "origin/develop", repo=repo):
        sys.exit("develop and origin/develop differ")
    version, name, date, notes = newest(git("show", "develop:CHANGELOG.md", repo=repo))
    info = json.loads(git("show", "develop:modinfo.json", repo=repo))
    if (info["version"], info["date"]) != (version, date):
        sys.exit("develop's modinfo.json and CHANGELOG.md differ: run prep first")
    refuse_a_used_tag(version, repo)
    released = git("branch", "--remotes", "--list", "origin/main", repo=repo)
    parents = (["origin/main"] if released else []) + ["develop"]
    tree = player_tree(for_players(info), repo)
    commit = git("commit-tree", tree, *(part for p in parents for part in ("-p", p)), "-m", "Release v" + version, *(part for t in trailers for part in ("-m", t)), repo=repo)
    out = os.path.join(work, "release")
    os.makedirs(out, exist_ok=True)
    zipped, notes_file = os.path.join(out, "com.pa.quitch.harrow-v%s.zip" % version), os.path.join(out, "notes-v%s.md" % version)
    archive(commit, zipped, name, repo, work)
    with open(notes_file, "w", newline="\n", encoding="utf8") as f:
        f.write(notes)
    git("update-ref", "refs/heads/main", commit, repo=repo)
    print("main is now %s. When the zip works in the game:\n  git push origin main" % commit[:7])
    print('  gh release create v%s "%s" -R Quitch/Harrow-AI --target %s --title v%s --notes-file "%s" --discussion-category Announcements' % (version, zipped, commit, version, notes_file))
    return commit, zipped


if __name__ == "__main__":
    if sys.argv[1:] == ["prep"]:
        prep()
    elif sys.argv[1:2] == ["main"]:
        main(sys.argv[2:])
    else:
        sys.exit(__doc__)
