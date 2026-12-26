"""release.py, in a repository of its own with a bare one as its origin"""
import contextlib
import io
import json
import os
import subprocess
import tempfile
import unittest
import zipfile

import release

ENTRY = "# CHANGELOG\n\n## v1.0.0-7 - 2026-12-26\n\n- First\n\n## v0.9.0-6 - 2026-12-01\n\n- Older\n"
INFO = {"identifier": "com.pa.x-dev", "display_name": "X DEV", "version": "0.1.0", "build": "1", "date": "2026-01-01"}


def text(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf8", newline="\n") as f:
        f.write(content)


class Release(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.repo, self.install, self.work = (os.path.join(folder.name, name) for name in ("repo", "game", "work"))
        origin = os.path.join(folder.name, "origin.git")
        subprocess.run(["git", "init", "--quiet", "--bare", "-b", "develop", origin], check=True)
        subprocess.run(["git", "init", "--quiet", "-b", "develop", self.repo], check=True)
        for key, value in (("user.name", "Test"), ("user.email", "test@example.com"), ("commit.gpgsign", "false"), ("core.autocrlf", "true")):
            self.git("config", key, value)
        self.git("remote", "add", "origin", origin)
        text(os.path.join(self.install, "build.txt"), "7\n")
        self.files = {"CHANGELOG.md": ENTRY, "modinfo.json": json.dumps(INFO), "LICENSE": "MIT", "README.md": "Hello\n", "ui/new_game.js": "", "tools/x.py": "",
                      "pa/ai/x.json": '{\n  "share": 0.10,\n  "name": "é"\n}\n', ".gitattributes": "* text=auto\ntools/ export-ignore\n.gitattributes export-ignore\n"}
        self.commit()

    def git(self, *args):
        return release.git(*args, repo=self.repo)

    def commit(self, **files):
        for name, content in {**self.files, **files}.items():
            text(os.path.join(self.repo, name), content)
        self.git("add", "-A")
        self.git("commit", "--quiet", "-m", "work")
        self.git("push", "--quiet", "origin", "develop")

    def run_quiet(self, function, *args, **kwargs):
        with contextlib.redirect_stdout(io.StringIO()) as said:
            found = function(*args, repo=self.repo, **kwargs)
        return found, said.getvalue()

    def prepared(self):
        """develop as it is once the pull request with prep's changes is merged"""
        text(os.path.join(self.repo, "CHANGELOG.md"), self.files["CHANGELOG.md"])
        self.run_quiet(release.prep, install=self.install)
        with open(os.path.join(self.repo, "modinfo.json"), encoding="utf8") as f:
            self.files["modinfo.json"] = f.read()
        self.commit()

    def test_prep_writes_the_first_entry_into_modinfo(self):
        self.prepared()
        info = json.loads(self.files["modinfo.json"])
        self.assertEqual((info["version"], info["build"], info["date"], info["identifier"]), ("1.0.0-7", "7", "2026-12-26", "com.pa.x-dev"))

    def test_prep_wants_the_installed_build(self):
        text(os.path.join(self.install, "build.txt"), "8")
        with self.assertRaisesRegex(SystemExit, "installed game is build 8"):
            release.prep(self.repo, self.install)

    def test_a_heading_without_a_build_stops(self):
        for changelog in ("# CHANGELOG\n", ENTRY.replace("1.0.0-7", "1.0.0"), "## Unreleased\n\n" + ENTRY):
            with self.subTest(changelog), self.assertRaisesRegex(SystemExit, "must start with an entry"):
                release.newest(changelog)

    def test_a_tag_is_used_once(self):
        self.prepared()
        self.git("tag", "v1.0.0-7")
        for function in (lambda: release.prep(self.repo, self.install), lambda: release.main(repo=self.repo, work=self.work)):
            with self.assertRaisesRegex(SystemExit, "tagged already"):
                function()

    def test_main_holds_the_mod_for_players(self):
        self.prepared()
        (commit, zipped), said = self.run_quiet(release.main, ["Co-Authored-By: A"], work=self.work)
        with zipfile.ZipFile(zipped) as z:
            self.assertEqual({name for name in z.namelist() if not name.endswith("/")},
                             {"CHANGELOG.md", "modinfo.json", "LICENSE", "README.md", "ui/new_game.js", "pa/ai/x.json"})
            self.assertEqual(z.read("pa/ai/x.json").decode("utf8"), '{"share":0.1,"name":"é"}')
            self.assertNotIn(b"\r", z.read("README.md") + z.read("modinfo.json"))
            info = json.loads(z.read("modinfo.json"))
        self.assertEqual((info["identifier"], info["display_name"], info["version"]), ("com.pa.x", "X", "1.0.0-7"))
        self.assertEqual(self.git("diff", "--name-only", "develop", "main").split(), ["modinfo.json", "pa/ai/x.json"])
        self.assertEqual((self.git("rev-parse", "main"), self.git("status", "--short")), (commit, ""))
        self.assertIn("Co-Authored-By: A", self.git("log", "-1", "--format=%B", "main"))
        self.assertRegex(said, "gh release create v1.0.0-7 .* --target %s " % commit)   # a branch name would tag whatever is on GitHub
        with open(os.path.join(self.work, "release", "notes-v1.0.0-7.md"), encoding="utf8") as f:
            self.assertEqual(f.read(), "- First\n")

    def test_the_next_release_follows_the_last_one(self):
        self.prepared()
        first = self.run_quiet(release.main, work=self.work)[0][0]
        self.git("push", "--quiet", "origin", "main")
        self.git("tag", "v1.0.0-7", "main")
        self.files["CHANGELOG.md"] = ENTRY.replace("1.0.0-7", "1.1.0-7")
        self.prepared()
        second = self.run_quiet(release.main, work=self.work)[0][0]
        self.assertEqual(self.git("rev-parse", second + "^1", second + "^2").split(), [first, self.git("rev-parse", "develop")])

    def test_main_refuses_what_is_not_ready(self):
        with self.assertRaisesRegex(SystemExit, "run prep first"):
            release.main(repo=self.repo, work=self.work)
        self.prepared()
        self.commit(**{"notes.txt": "for me"})
        with self.assertRaisesRegex(SystemExit, "the difference is .*notes.txt"):
            release.main(repo=self.repo, work=self.work)
        self.git("commit", "--quiet", "--allow-empty", "-m", "not pushed")
        with self.assertRaisesRegex(SystemExit, "origin/develop differ"):
            release.main(repo=self.repo, work=self.work)
        with self.assertRaisesRegex(SystemExit, "ends in -dev"):
            release.for_players({**INFO, "identifier": "com.pa.x"})


if __name__ == "__main__":
    unittest.main()
