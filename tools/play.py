"""Headless match runner. python play.py --a harrow --b Absurd --maps all --jobs 4 --out dev1 [--draw 3600]
A name can end in @legion, @bugs or @exiles, for example qUber@legion: that side then plays the faction. setup.py --factions gets the mods.
Sides are swapped: every map is played with A in army 0 and again in army 1 (unless --half)."""
import argparse, ctypes, json, os, re, shutil, subprocess, sys, time, zipfile, threading, queue, hashlib
from paths import LOCAL, PA, TOOLS, WORK
SERVER = os.path.join(PA, "bin_x64", "server.exe")
CMD = {"": "/pa/units/commanders/imperial_delta/imperial_delta.json", "legion": "/pa/units/commanders/l_overwatch/l_overwatch.json",
    "bugs": "/pa/units/commanders/bug_commander/bug_commander.json", "exiles": "/pa/units/commanders/exiles_maxim/exiles_maxim.json"}
faction = lambda name: name.partition("@")[2]
POOL = ["Dire Strait","Basilica","Friction","Scavenger's Recluse","Skaro","Faren","Molten Fortress","Lugaan","Outreach","Twin Peaks","Alloy","Superbowl","Plenty","Bayrange","Aquilaris","Phang Shores LE","TheClassyBarren"]
SYSTEMS = {s["name"]: s for s in json.load(open(os.path.join(PA, r"media\ui\main\shared\default_systems.json"), encoding="utf8"))}
OPP = json.load(open(os.path.join(LOCAL, "opponents.json"), encoding="utf8"))
OPTS = dict(dynamic_alliances=False, dynamic_alliance_victory=False, eradication_mode=False, eradication_mode_sub_commanders=False, eradication_mode_factories=False, eradication_mode_fabricators=False, bounty_mode=False, bounty_value=0.2, sandbox=False, listen_to_spectators=False, game_type="FreeForAll", land_anywhere=False, sudden_death_mode=False, shuffle_landing_zones=False)

COSTS = {r[1]: r[2] for r in json.load(open(os.path.join(LOCAL, "units.json"))) if 'Commander' not in r[13]}

def zip_tree(src, dst):
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        for d, _, fs in os.walk(src):
            for f in fs:
                p = os.path.join(d, f); z.write(p, os.path.relpath(p, src).replace("\\", "/"))

def entrant(name):
    """-> (personality dict, [zip source dirs])"""
    name, _, f = name.partition("@")
    if f: p, srcs = entrant(name); return p, srcs + [os.path.join(LOCAL, "src", f)]
    if name in OPP:
        return OPP[name], ([os.path.join(LOCAL, "src", "queller"), os.path.join(LOCAL, "src", "aibf")] if name.startswith("qU") or name[0] == "q" else [])
    d = os.path.join(WORK, name)          # a folder with personality.json and pa/
    p = json.load(open(os.path.join(d, "personality.json"), encoding="utf8"))
    return p, [d]

def play(gid, a, b, mapname, out, args, port):
    gdir = os.path.join(out, gid); dl = os.path.join(gdir, "dl")
    if os.path.exists(gdir): shutil.rmtree(gdir)
    os.makedirs(dl)
    pers, zips, mounts = [], [], []
    for n in (a, b):
        p, srcs = entrant(n); pers.append(p)
        for s in srcs:
            if s not in zips: zips.append(s)
    zips.sort(key=lambda s: os.path.basename(s) not in CMD)  # the last mount wins, and AI Bugfixes must win over the faction mods
    played = sorted({faction(n) for n in (a, b)} - {""})
    if played:                                               # each mod ships the whole unit list, so two of them need a merged one
        from stats import unit_list
        with zipfile.ZipFile(os.path.join(dl, "units.zip"), "w") as z: z.writestr("pa/units/unit_list.json", json.dumps(dict(units=unit_list() + [u for f in played for u in unit_list(f)])))
    for i, s in enumerate(zips):
        z = "m%d.zip" % i
        shutil.copyfile(args.zipcache[s], os.path.join(dl, z)); mounts.append(["/download/" + z, "/"])
    if played: mounts.append(["/download/units.zip", "/"])
    sysm = json.loads(json.dumps(SYSTEMS[mapname]))
    armies = []
    for i, n in enumerate((a, b)):
        armies.append(dict(slots=[dict(name="%s_%d" % (re.sub(r"[/@]", "-", n), i), commander=CMD[faction(n)], client=None, army=i, slot=0, ai=True, personality=pers[i], landing_policy="no_restriction", creator=False)],
            alliance_group=0, spec_tag="", color=[[210, 50, 44], [51, 151, 197]] if i == 0 else [[182, 54, 182], [219, 217, 37]], color_index=i, econ_rate=args.econ, personality=pers[i], landing_policy="no_restriction"))
    cfg = dict(game=dict(armies=[dict(slots=["player"], alliance_group=0, spec_tag="")] * 2, system=sysm, enable_lan=False, spectators=0, password="", friends=[], blocked=[], public=False, players=2, vs_ai=False, game_options=OPTS),
        armies=armies, players={}, ranked=False, match=dict(adj=args.adj, costs=COSTS, speed=args.speed, sample=args.sample, draw=args.draw, describe=args.describe))
    json.dump(cfg, open(os.path.join(dl, "match.json"), "w"))
    cmd = [SERVER, "--headless", "--state", "ai_match"] + (["--no-waiting"] if not args.speed else []) + [ "--disable-replays", "--disable-upnp", "--port", str(port), "--output-dir", gdir, "--download-dir", dl + "\\",
        "--userdatadir", gdir, "--scripturl", os.path.join(LOCAL, "server-script").replace("\\", "/") + "/", "--mount-zips", json.dumps(mounts), "--max-threads", str(args.threads), "--mt-enabled", "--ai-log", "--squelch-messages"]
    if args.debug: cmd.append("--ai-debug")
    t0 = time.time(); logf = open(os.path.join(gdir, "stdout.txt"), "w", encoding="utf8", errors="replace")
    pr = subprocess.Popen(cmd, stdout=logf, stderr=subprocess.STDOUT, cwd=os.path.dirname(SERVER), creationflags=subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    try: ctypes.windll.kernel32.SetProcessAffinityMask(int(pr._handle), int(os.environ.get("HARROW_CORES", "0xFFFF"), 0))
    except Exception as e: print('affinity', e)
    try: pr.wait(args.wall)
    except subprocess.TimeoutExpired: pr.kill(); pr.wait()
    logf.close(); shutil.rmtree(dl, ignore_errors=True)
    res = dict(gid=gid, a=a, b=b, map=mapname, wall=round(time.time() - t0), rc=pr.returncode, result="void", t=None)
    samples = []
    for line in open(os.path.join(gdir, "stdout.txt"), encoding="utf8", errors="replace"):
        m = re.search(r"AIM (\w+) (.*)$", line)
        if not m: continue
        try: o = json.loads(m.group(2))
        except ValueError: continue
        if m.group(1) == "sample": samples.append(o)
        if m.group(1) in ("unit", "army", "sim", "stats", "fatal"): res[m.group(1)] = o
        if m.group(1) == "result":
            d = o["defeated"]; res["t"] = o["t"]
            res["result"] = "draw" if d[0] == d[1] else ("B" if d[0] else "A")
    json.dump(samples, open(os.path.join(gdir, "samples.json"), "w"))
    return res

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", default="mod"); ap.add_argument("--b", default="Absurd"); ap.add_argument("--maps", default="all"); ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--out", required=True); ap.add_argument("--draw", type=int, default=3600); ap.add_argument("--half", action="store_true"); ap.add_argument("--sample", type=int, default=30)
    ap.add_argument("--econ", type=float, default=1.0); ap.add_argument("--debug", action="store_true"); ap.add_argument("--describe", action="store_true"); ap.add_argument("--wall", type=int, default=1500)
    ap.add_argument("--threads", type=int, default=4); ap.add_argument("--speed", type=float, default=20); ap.add_argument("--adj", type=float, default=0, help="end a game when one side is worth this many times the other for 4 checks 30 s apart, after 600 s"); ap.add_argument("--port", type=int, default=21000)
    args = ap.parse_args()
    POOLS = json.load(open(os.path.join(TOOLS, "pools.json")))
    maps = POOL if args.maps == "all" else POOLS[args.maps] if args.maps in POOLS else [m.strip() for m in args.maps.split("|")]
    placed = [m for m in maps if any(p.get("units") for p in SYSTEMS[m]["planets"])]
    if placed: sys.exit("maps with neutral or hostile units already on them: " + ", ".join(placed))
    out = os.path.join(WORK, "games", args.out); os.makedirs(out, exist_ok=True)
    args.zipcache = {}
    for n in (args.a, args.b):
        for s in entrant(n)[1]:
            if s not in args.zipcache:
                z = os.path.join(out, "_z%d.zip" % len(args.zipcache)); zip_tree(s, z); args.zipcache[s] = z
    jobs = queue.Queue(); k = 0
    for i, m in enumerate(maps):
        for swap in ([0] if args.half else [0, 1]):
            x, y = (args.b, args.a) if swap else (args.a, args.b); k += 1
            jobs.put((k, "%02d-%s-%d" % (k, re.sub(r"\W+", "", m), swap), x, y, m, swap))
    lock = threading.Lock(); results = []
    def lane(n):
        while True:
            try: k, gid, x, y, m, swap = jobs.get_nowait()
            except queue.Empty: return
            r = play(gid, x, y, m, out, args, args.port + k)
            r["winner"] = r["result"] if r["result"] in ("draw", "void") else (args.a if (r["result"] == "A") != bool(swap) else args.b)
            with lock:
                results.append(r); json.dump(results, open(os.path.join(out, "results.json"), "w"), indent=1)
                print("%-28s winner=%-10s t=%s wall=%ss rc=%s" % (gid, r["winner"], r["t"], r["wall"], r["rc"]), flush=True)
    ts = [threading.Thread(target=lane, args=(n,)) for n in range(args.jobs)]
    [t.start() for t in ts]; [t.join() for t in ts]
    w = sum(r["winner"] == args.a for r in results); l = sum(r["winner"] == args.b for r in results); d = sum(r["winner"] == "draw" for r in results); v = sum(r["winner"] == "void" for r in results)
    print("%s v %s: W%d L%d D%d void%d score %.1f%%" % (args.a, args.b, w, l, d, v, 100 * (w + d / 2) / max(1, w + l + d)))
