"""Tests for tools/. They need no game install: fake_game.py writes a small made-up one, and the tools are pointed at it before they are imported."""
import atexit
import os
import shutil
import sys
import tempfile

from . import fake_game

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = tempfile.mkdtemp(prefix="harrow-tests-")
atexit.register(shutil.rmtree, ROOT, True)
os.environ.update({"PA_DIR": os.path.join(ROOT, "game"), "HARROW_LOCAL": os.path.join(ROOT, "local"), "HARROW_WORK": os.path.join(ROOT, "work")})
os.environ.pop("HARROW_CLAIM", None)
os.environ.pop("HARROW_FREE", None)   # or every game of a test waits for its turn
fake_game.write(ROOT)
sys.path.insert(0, os.path.join(REPO, "tools"))
