"""python lint.py <folder>: refuses a tree the docs say would misbehave or could crash the server."""
import json, os, re, sys
from stats import res, load, unit_list, FACTIONS
from paths import LOCAL
V = open(os.path.join(LOCAL, "engine-vocabulary.md"), encoding="utf8").read()
def section(h):
    s = V[V.index("\n## " + h) + 1:]; s = s[:s.index("\n## ", 5)] if "\n## " in s[5:] else s
    return s
def names(h): return set(re.findall(r"^\| `([^`]+)`", section(h), re.M))
TEST = names("Build condition types"); CK = names("Build condition keys") | {"debug"}; IK = names("Build spec keys"); TT = names("Task types"); BS = names("Base sort modes"); PT = names("Placement types")
INF = names("Influence types"); WL = names("World layers"); SQ = names("Squad types"); SK = names("Platoon template squad keys"); PK = names("Placement rule keys")
READS = {m[0]: m[1] + m[2] for m in re.findall(r"^\| `(\w+)` \| [^|]*\| [^|]*\| ([^|]*)\| ([^|]*)\|", section("Build condition types"), re.M)}
UT = set(); SPEC = {}
def know(units):
    global UT
    for p in units: SPEC[p] = {x.replace("UNITTYPE_", "") for x in res(p).get("unit_types", [])}; UT |= SPEC[p]
know(unit_list())
def ev(e, types):
    tok = re.findall(r"\w+|[&|()-]", e); i = [0]
    def atom():
        x = tok[i[0]]; i[0] += 1
        if x == "(": v = orr(); i[0] += 1; return v
        return x in types
    def an():
        v = atom()
        while i[0] < len(tok) and tok[i[0]] in "&-":
            o = tok[i[0]]; i[0] += 1; w = atom(); v = (v and w) if o == "&" else (v and not w)
        return v
    def orr():
        v = an()
        while i[0] < len(tok) and tok[i[0]] == "|": i[0] += 1; w = an(); v = v or w
        return v
    return orr()
def main(d):
    E = []; pers = json.load(open(os.path.join(d, "personality.json"))); root = os.path.join(d, pers["ai_path"].strip("/").replace("/", os.sep))
    def tree(sub, key):
        o = []
        for a, _, fs in os.walk(os.path.join(root, sub)):
            for f in fs: j = json.load(open(os.path.join(a, f))); o += j[key] if isinstance(j[key], list) else list(j[key].items())
        return o
    for f in FACTIONS:   # a faction's units, when the tree has a map key for one of them
        u = unit_list(f)
        if any(v.get("spec_id") in u for _, v in tree("unit_maps", "unit_map")): know(u)
    um = dict(tree("unit_maps", "unit_map")); tp = tree("platoon_templates", "platoon_templates"); T = dict(tp)
    if len(T) != len(tp): E.append("duplicate template")
    if "unit_cap" not in json.load(open(os.path.join(root, "ai_config.json"))): E.append("no unit_cap")
    for k in "BasicMetalExtractor AdvancedMetalExtractor GeothermalPlant ControlModule BasicVehicleFactory BasicBotFactory BasicAirFactory BasicNavalFactory OrbitalLauncher".split():
        if k not in um: E.append("engine key missing " + k)
    def expr(e, w):
        bad = [x for x in re.findall(r"\w+", e) if x not in UT]
        if bad: E.append("%s: unknown types %s" % (w, bad))
        elif not any(ev(e, s) for s in SPEC.values()): E.append("%s: matches no unit: %s" % (w, e))
    members = {}
    for k, v in um.items():
        if "spec_id" in v:
            if v["spec_id"] not in SPEC and not v["spec_id"].endswith("_ammo.json"): E.append("no such unit " + v["spec_id"])
            members[k] = [v["spec_id"]]
        else: expr(v["unit_types"], "map " + k); members[k] = [p for p, s in SPEC.items() if ev(v["unit_types"], s)]
    used = set()
    for sub in ("fabber_builds", "factory_builds", "platoon_builds"):
        for it in tree(sub, "build_list"):
            w = sub[:3] + ":" + it["name"]; ks = set(it) - IK
            if ks: E.append("%s: keys %s" % (w, ks))
            if not it["priority"] > 0: E.append(w + ": priority 0")
            if "instance_count" not in it: E.append(w + ": no instance_count")
            if it.get("task_type", "Build") not in TT: E.append(w + ": task")
            if it.get("task_type", "Build") not in ("Build", "BuilderAssist", "TransportToPlanet", "TeleportFabberToPlanet") and any("Commander" in SPEC[m] for b in it.get("builders", []) for m in members.get(b, []) if m in SPEC): E.append("%s: a Commander cannot carry out %s" % (w, it["task_type"]))
            if it.get("base_sort", "FromMainBase") not in BS: E.append(w + ": base_sort")
            for b in it.get("builders", []):
                if b not in um: E.append("%s: builder %s" % (w, b))
            tb = it.get("to_build")
            if sub == "platoon_builds":
                if tb not in T: E.append(w + ": template " + str(tb))
                if "builders" in it: E.append(w + ": platoon with builders")
            elif tb:
                if tb not in um: E.append("%s: to_build %s" % (w, tb))
                else:
                    if members[tb][0].endswith("_ammo.json"): continue   # a missile is a projectile, not a unit
                    tt = SPEC[members[tb][0]]; ok = False
                    for b in it["builders"]:
                        for m in members.get(b, []):
                            bt = res(m).get("buildable_types", "")
                            if bt and ev(bt, tt): ok = True
                            elif bt and not ev(bt, tt) and "Commander" not in SPEC[m] | {x for x in ()}: E.append("%s: %s cannot build %s" % (w, m.split("/")[-1], tb))
                            elif bt and not ev(bt, tt) and "imperial_delta" in m: E.append("%s: the Commander cannot build %s" % (w, tb))
                    if not ok: E.append("%s: no builder can build %s" % (w, tb))
            if sub == "factory_builds" and "placement_rules" in it: E.append(w + ": factory placement")
            pr = it.get("placement_rules")
            if pr:
                if pr.get("placement_type", "FromBaseCenter") not in PT: E.append(w + ": placement_type")
                if set(pr) - PK: E.append(w + ": placement keys")
                for r in pr.get("unit_count_rules", []): expr(r["unit_type_string"], w); (r["range"] > 200) and E.append(w + ": range")
                if "threat" in pr and pr["threat"]["influence_type"] not in INF: E.append(w + ": influence")
            for g in it["build_conditions"]:
                for c in g:
                    n = c["test_type"]; rd = READS.get(n, "")
                    if n not in TEST: E.append("%s: test %s" % (w, n)); continue
                    used.add(n)
                    if set(c) - CK: E.append("%s: cond keys %s" % (w, set(c) - CK))
                    if "`compare0`" in rd and ("compare0" not in c or "value0" not in c): E.append("%s: %s no compare0" % (w, n))
                    if "`boolean`" in rd and "boolean" not in c and "own meaning" not in rd: E.append("%s: %s no boolean" % (w, n))
                    if "uses the builder" in rd and sub == "platoon_builds": E.append("%s: %s USES BUILDER in platoon build" % (w, n))
                    if n == "CanFindPlaceToBuild" and (sub != "fabber_builds" or c["string0"] != tb): E.append("%s: CanFindPlaceToBuild %s" % (w, c["string0"]))
                    if n == "UnitPoolCount" and "Mobile" not in c["unit_type_string0"] and "Structure &" not in c["unit_type_string0"]: E.append(w + ": pool count without Mobile")
                    for s in ("unit_type_string0", "unit_type_string1"):
                        if s in c: expr(c[s], w)
                    if n.startswith(("CanAttack", "CanProvide")):
                        for s in ("string0", "string1", "string2"):
                            if s in c and c[s] not in WL and c[s] not in ("fighter_attack", "land_attack", "bomber_attack"): E.append("%s: layer %s" % (w, c[s]))
                    elif "Threat" in n and n != "BaseThreatened" and n != "DistFromNearestEnemyThreat":
                        for s in ("string0", "string1"):
                            if s in c and c[s] not in INF: E.append("%s: influence %s" % (w, c[s]))
    for n, tv in T.items():
        for r in tv["units"]:
            if set(r) - SK: E.append(n + ": squad keys")
            if r.get("squad") not in SQ: E.append(n + ": squad")
            if "Mobile" not in r["unit_types"] and not r["unit_types"].startswith("Structure &"): E.append(n + ": no Mobile")
            expr(r["unit_types"], n)
    for e in E: print("LINT", e)
    print("%s: %d problems, %d map keys, %d templates, tests used %d" % (d, len(E), len(um), len(T), len(used)))
    return 1 if E else 0
if __name__ == "__main__": sys.exit(max(main(a) for a in sys.argv[1:]))
