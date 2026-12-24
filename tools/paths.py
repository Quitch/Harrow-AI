"""Where things are. Override with environment variables: PA_DIR (the game install), HARROW_WORK (generated trees and game logs), HARROW_LOCAL."""
import os
TOOLS = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(TOOLS)
PA = os.environ.get("PA_DIR", r"C:\Program Files (x86)\Steam\steamapps\common\Planetary Annihilation Titans")
MEDIA = os.path.join(PA, "media")
LOCAL = os.environ.get("HARROW_LOCAL", os.path.join(TOOLS, "local"))   # made by setup.py from the install and the opponents' repos; never committed
WORK = os.environ.get("HARROW_WORK", os.path.join(REPO, "work"))       # v/ holds generated trees, games/ holds logs; never committed
