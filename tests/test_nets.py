"""What Harrow's own networks answer, worked out as the engine does: hidden nodes that are never below 0, and a bias that is taken away."""
import math
import os
import tempfile
import unittest

import build
from nets import HIDDEN, networks

HEALTH, DAMAGE, UNITS = 25, 35, 42   # places of the engine's figures


def answer(net, figures):
    """The value of each output for {input: figure}"""
    count, last = net["outputNodes"], net["hiddenLayers"][0]
    nodes = [max(0, sum(value * net["inputWeights"][i * HIDDEN + node] for i, value in figures.items()) - net["inputBiasWeights"][node]) for node in range(HIDDEN)]
    used = [(node, value) for node, value in enumerate(nodes) if value]
    sums = [sum(value * last["weights"][node * count + out] for node, value in used) - last["biasWeights"][out] for out in range(count)]
    return dict(zip(net["outputNames"], (1 / (1 + math.exp(-x)) for x in sums)))


class Networks(unittest.TestCase):

    def setUp(self):
        self.p = {**build.PARAMS, "net_go": 0.6, "net_run": 0.3, "net_few": 0.3, "rain_go": 0.5, "rain_run": 0.25, "rain_few": 0.25}
        self.nets = networks(self.p)

    def land(self, health, damage, units=1.0):
        out = answer(self.nets["land_attack"], {HEALTH: health, DAMAGE: damage, UNITS: units})
        away = out.pop("RunAway")
        best = max(out, key=out.get)
        return best, out[best] >= 0.5, out[best] < min(away, 0.5)

    def test_group_goes_when_strong_enough_and_turns_back_only_when_far_weaker(self):
        self.assertEqual(("Attack Closest", True, False), self.land(0.8, 0.8))
        self.assertEqual((False, False), self.land(0.4, 0.5)[1:])
        self.assertEqual((False, True), self.land(0.2, 0.2)[1:])

    def test_small_group_stays_away_from_a_built_up_place(self):
        self.assertTrue(self.land(1, 1, 0.3)[1])
        self.assertFalse(self.land(1, 1, 0.05)[1])

    def test_first_target_follows_the_order_that_was_asked_for(self):
        self.nets = networks({**self.p, "net_aim": "works"})
        self.assertEqual("Attack Factory", self.land(1, 1)[0])

    def test_kind_of_attack_comes_before_the_plain_one(self):
        out = answer(networks({**self.p, "net_mode": "Range"})["land_attack"], {HEALTH: 1, DAMAGE: 1, UNITS: 1})
        self.assertEqual(["Attack Closest Range", "Attack Closest"], sorted(out, key=out.get, reverse=True)[:2])

    def test_commander_can_ask_for_a_stronger_group(self):
        for com, goes in ((0, True), (0.6, False)):
            out = answer(networks({**self.p, "net_com": com})["land_attack"], {HEALTH: 0.5, DAMAGE: 0.5, UNITS: 1})
            self.assertEqual(goes, out["Attack Commander"] >= min(out["RunAway"], 0.5))

    def test_health_of_the_enemies_below_does_not_count_for_aircraft(self):
        for name, away in (("bomber_attack", "RunAway"), ("fighter_attack", "Run Away")):
            out = answer(self.nets[name], {HEALTH: 0.01, DAMAGE: 1, UNITS: 1})
            self.assertGreater(max(value for key, value in out.items() if key != away), 0.9)

    def test_tree_has_all_three_or_none(self):
        for net, names in (("0", None), ("1", ["bomber_attack.json", "fighter_attack.json", "land_attack.json"])):
            with tempfile.TemporaryDirectory() as out:
                build.main(out, {"net": net})
                folder = os.path.join(out, "pa", "ai_harrow", "neural_networks")
                self.assertEqual(names, sorted(os.listdir(folder)) if os.path.isdir(folder) else None)


if __name__ == "__main__":
    unittest.main()
