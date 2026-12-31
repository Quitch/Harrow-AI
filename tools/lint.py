"""python lint.py <folder> ...: refuses a tree that the Queller AI documentation says would misbehave or could crash the server."""
import json
import os
import re
import sys

from nets import HIDDEN, INPUTS
from paths import LOCAL
from races import RACES
from stats import FACTIONS, res, unit_list

ENGINE_KEYS = ("BasicMetalExtractor", "AdvancedMetalExtractor", "GeothermalPlant", "ControlModule", "BasicVehicleFactory", "BasicBotFactory",
               "BasicAirFactory", "BasicNavalFactory", "OrbitalLauncher")
COMMANDER_TASKS = ("Build", "BuilderAssist", "TransportToPlanet", "TeleportFabberToPlanet")
ATTACK_WORDS = ("fighter_attack", "land_attack", "bomber_attack")
OUTPUTS = dict(zip(ATTACK_WORDS, (9, 46, 14)))   # the engine takes no other counts
NOT_INFLUENCE = ("BaseThreatened", "DistFromNearestEnemyThreat")
WORD = re.compile(r"\w+")


class Vocabulary:
    """The names that the engine accepts, from Queller AI's engine-vocabulary.md"""

    def __init__(self, text):
        self.sections = {part.split("\n", 1)[0].strip(): part for part in ("\n" + text).split("\n## ")}
        self.tests = self.names("Build condition types")
        self.test_keys = self.names("Build condition keys") | {"debug"}
        self.item_keys = self.names("Build spec keys")
        self.tasks = self.names("Task types")
        self.sorts = self.names("Base sort modes")
        self.placements = self.names("Placement types")
        self.placement_keys = self.names("Placement rule keys")
        self.influences = self.names("Influence types")
        self.layers = self.names("World layers")
        self.squads = self.names("Squad types")
        self.squad_keys = self.names("Platoon template squad keys")
        self.reads = {}   # a test: the keys it reads, and how often it is worked out
        for line in self.sections["Build condition types"].split("\n"):
            cells = line.split("|")
            if len(cells) > 5 and cells[1].strip().startswith("`"):
                self.reads[cells[1].strip(" `")] = cells[4] + cells[5]

    def names(self, heading):
        return set(re.findall(r"^\| `([^`]+)`", self.sections[heading], re.M))


def malformed(expression):
    """Whether a type expression has a stray character, a missing or doubled term, or an open bracket. Since build 124761 the game's server stops at such a mistake."""
    text = "".join(re.sub(r"\w+", "x", expression).split())
    while text != "x":
        shorter = re.sub(r"\(x\)|x[&|-]x", "x", text)
        if shorter == text:
            return True
        text = shorter
    return False


def matches(expression, types):
    """Whether a unit with these types fits a type expression. & and - bind closer than |. Nothing fits a malformed one."""
    if malformed(expression):
        return False
    tokens = re.findall(r"\w+|[&|()-]", expression)

    def atom():
        token = tokens.pop(0)
        if token != "(":
            return token in types
        inside = either()
        tokens.pop(0)
        return inside

    def both():
        fits = atom()
        while tokens and tokens[0] in "&-":
            wanted = tokens.pop(0) == "&"
            fits = (atom() == wanted) and fits
        return fits

    def either():
        fits = both()
        while tokens and tokens[0] == "|":
            tokens.pop(0)
            fits = both() or fits
        return fits
    return either()


class Tree:
    """A generated tree, and the units that it can name"""

    def __init__(self, folder):
        with open(os.path.join(folder, "personality.json"), encoding="utf8") as f:
            self.root = os.path.join(folder, *json.load(f)["ai_path"].strip("/").split("/"))
        self.units = self.merged("unit_maps", "unit_map")
        self.templates = self.merged("platoon_templates", "platoon_templates")
        self.specs = {}
        self.know(unit_list())
        named = {unit.get("spec_id") for unit in self.units.values()}
        for faction in FACTIONS:   # a faction's units, when the tree has a map key for one of them
            own = unit_list(faction)
            if named & set(own):
                self.know(own)
        self.types = set().union(*self.specs.values())

    def know(self, paths):
        for path in paths:
            self.specs[path] = {t.replace("UNITTYPE_", "") for t in res(path).get("unit_types", [])}

    def files(self, folder):
        for place, _, names in os.walk(os.path.join(self.root, folder)):
            for name in names:
                with open(os.path.join(place, name), encoding="utf8") as f:
                    yield json.load(f)

    def merged(self, folder, key):
        return {name: content for data in self.files(folder) for name, content in data[key].items()}

    def entries(self, folder):
        return [item for data in self.files(folder) for item in data["build_list"]]

    def members(self, key):
        """The units behind a key of the unit map"""
        unit = self.units.get(key, {})
        if "spec_id" in unit:
            return [unit["spec_id"]]
        return [path for path, types in self.specs.items() if matches(unit["unit_types"], types)] if unit else []


class Lint:
    def __init__(self, tree, words):
        self.tree, self.words = tree, words
        self.problems = []
        self.used = set()   # the tests that the tree uses

    def report(self, *text):
        self.problems.append(" ".join(map(str, text)))

    def need(self, fine, *text):
        if not fine:
            self.report(*text)

    def expression(self, text, where):
        unknown = [word for word in WORD.findall(text) if word not in self.tree.types]
        if malformed(text):
            self.report(where, "malformed expression:", text)
        elif unknown:
            self.report(where, "unknown types", unknown)
        elif not any(matches(text, types) for types in self.tree.specs.values()):
            self.report(where, "matches no unit:", text)

    def run(self):
        for race, table in RACES.items():   # with one of its two names missing, an army builds no extractors at all
            names = table["extractors"].values()
            self.need(len({name in self.tree.units for name in names}) == 1 and len(names) == 2, "unit map", race, "needs both extractors")
        for key in ENGINE_KEYS:
            self.need(key in self.tree.units, "engine key missing", key)
        for key, unit in self.tree.units.items():
            if "spec_id" in unit:
                self.need(unit["spec_id"] in self.tree.specs or unit["spec_id"].endswith("_ammo.json"), "no such unit", unit["spec_id"])
            else:
                self.expression(unit["unit_types"], "map " + key)
        for folder in ("fabber_builds", "factory_builds", "platoon_builds"):
            for item in self.tree.entries(folder):
                self.entry(folder, item)
        self.idle_factories()
        for name, template in self.tree.templates.items():
            for squad in template["units"]:
                self.squad(name, squad)
        self.networks()
        return self.problems

    def networks(self):
        """The engine never takes one network from its own folder when a tree has another, and one that it can't read becomes a random one"""
        folder = os.path.join(self.tree.root, "neural_networks")
        if not os.path.isdir(folder):
            return
        self.need(sorted(os.listdir(folder)) == sorted(name + ".json" for name in OUTPUTS), "neural_networks must hold", *OUTPUTS)
        for net in self.tree.files("neural_networks"):
            count, last = net["outputNodes"], net["hiddenLayers"][-1]
            sizes = [len(net[key]) for key in ("inputWeights", "inputBiasWeights", "outputNames", "outputToTypes")] + [len(last["weights"]), len(last["biasWeights"])]
            self.need(count in OUTPUTS.values() and sizes == [INPUTS * HIDDEN, HIDDEN, count, count, HIDDEN * count, count], "network sizes", count, sizes)
            for types in set(net["outputToTypes"]) - {""}:
                self.expression(types, "network")

    def squad(self, name, squad):
        types = squad["unit_types"]
        self.need(set(squad) <= self.words.squad_keys, name, "squad keys")
        self.need(squad.get("squad") in self.words.squads, name, "squad", squad.get("squad"))
        self.need("Mobile" in types or types.startswith("Structure &"), name, "no Mobile")
        self.expression(types, name)

    # --- an entry

    def entry(self, folder, item):
        where = "%s: %s:" % (folder, item["name"])
        task = item.get("task_type", "Build")
        self.need(set(item) <= self.words.item_keys, where, "keys", set(item) - self.words.item_keys)
        self.need(item["priority"] > 0, where, "priority 0")
        self.need("instance_count" in item, where, "no instance_count")
        self.need(task in self.words.tasks, where, "task", task)
        self.need(item.get("base_sort", "FromMainBase") in self.words.sorts, where, "base_sort")
        if folder == "platoon_builds":
            self.need(item.get("to_build") in self.tree.templates, where, "template", item.get("to_build"))
            self.need("builders" not in item, where, "platoon with builders")
        else:
            self.builders(where, item, task)
        self.need(folder != "factory_builds" or "placement_rules" not in item, where, "factory placement")
        self.placement(where, item.get("placement_rules", {}))
        for test in (test for group in item["build_conditions"] for test in group):
            self.test(where, folder, item, test)

    def builders(self, where, item, task):
        specs = self.tree.specs
        for key in item["builders"]:
            self.need(key in self.tree.units, where, "builder", key)
        able = [unit for key in item["builders"] for unit in self.tree.members(key) if unit in specs]
        if task not in COMMANDER_TASKS:
            self.need(not any("Commander" in specs[unit] for unit in able), where, "a Commander cannot carry out", task)
        key = item.get("to_build")
        if not key:
            return
        self.need(key in self.tree.units, where, "to_build", key)
        target = self.tree.members(key)
        if target and target[0] in specs:   # most missiles are in no unit list
            if not any(target[0] in res(unit).get("buildable_projectiles", []) for unit in able):   # the Bugs' missile is in the unit list too
                self.can_build(where, able, key, specs[target[0]])

    def can_build(self, where, able, key, types):
        buildable = {unit: res(unit).get("buildable_types", "") for unit in able}
        refused = [unit for unit, text in buildable.items() if text and not matches(text, types)]
        for unit in refused:   # one Commander stands for all
            if "Commander" not in self.tree.specs[unit] or "imperial_delta" in unit:
                self.report(where, unit.split("/")[-1], "cannot build", key)
        self.need(any(text and unit not in refused for unit, text in buildable.items()), where, "no builder can build", key)

    def idle_factories(self):
        """An entry of a factory that no fabber entry builds never runs"""
        built = {unit for item in self.tree.entries("fabber_builds") for unit in self.tree.members(item.get("to_build"))}
        for item in self.tree.entries("factory_builds"):
            self.need(any(unit in built for key in item["builders"] for unit in self.tree.members(key)), "factory_builds: %s:" % item["name"], "nothing builds its factory")

    def placement(self, where, placed):
        self.need(placed.get("placement_type", "FromBaseCenter") in self.words.placements, where, "placement_type")
        self.need(set(placed) <= self.words.placement_keys, where, "placement keys")
        for rule in placed.get("unit_count_rules", []):
            self.expression(rule["unit_type_string"], where)
            self.need(rule["range"] <= 200, where, "range over 200")
        self.need("threat" not in placed or placed["threat"]["influence_type"] in self.words.influences, where, "influence")

    # --- a condition

    def test(self, where, folder, item, test):
        name = test["test_type"]
        if name not in self.words.tests:
            self.report(where, "test", name)
            return
        self.used.add(name)
        reads = self.words.reads.get(name, "")
        self.need(set(test) <= self.words.test_keys, where, "condition keys", set(test) - self.words.test_keys)
        self.need("`compare0`" not in reads or {"compare0", "value0"} <= set(test), where, name, "without compare0")
        self.need("`boolean`" not in reads or "boolean" in test or "own meaning" in reads, where, name, "without boolean")
        self.need("uses the builder" not in reads or folder != "platoon_builds", where, name, "uses the builder, and a platoon has none")
        if name == "CanFindPlaceToBuild":
            own = dict(test_type=name, string0=item.get("to_build"))   # a second one may ask for another building's room, beside the test for the item's own
            beside = any(test in tests and any(own.items() <= t.items() for t in tests) for tests in item["build_conditions"])
            self.need(folder == "fabber_builds" and beside, where, name, test["string0"])
        if name == "UnitPoolCount":
            self.need("Mobile" in test["unit_type_string0"] or "Structure &" in test["unit_type_string0"], where, "pool count without Mobile")
        for key in ("unit_type_string0", "unit_type_string1"):
            if key in test:
                self.expression(test[key], where)
        self.strings(where, name, [test[key] for key in ("string0", "string1", "string2") if key in test])

    def strings(self, where, name, given):
        if name.startswith(("CanAttack", "CanProvide")):
            accepted = self.words.layers | set(ATTACK_WORDS)
        elif "Threat" in name and name not in NOT_INFLUENCE:
            accepted = self.words.influences
        else:
            return
        for text in given:
            self.need(text in accepted, where, name, text)


def main(folder):
    with open(os.path.join(LOCAL, "engine-vocabulary.md"), encoding="utf8") as f:
        lint = Lint(Tree(folder), Vocabulary(f.read()))
    for problem in lint.run():
        print("LINT", problem)
    print("%s: %d problems, %d map keys, %d templates, tests used %d" % (
        folder, len(lint.problems), len(lint.tree.units), len(lint.tree.templates), len(lint.used)))
    return 1 if lint.problems else 0


if __name__ == "__main__":
    sys.exit(max(main(folder) for folder in sys.argv[1:]))
