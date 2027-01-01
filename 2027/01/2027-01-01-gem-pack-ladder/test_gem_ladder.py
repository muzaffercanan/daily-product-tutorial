import unittest

from gem_ladder import (Pack, blended_price_per_gem, bonus_vs_base,
                        dominated_packs, item_cost_by_tier, max_gems_within,
                        monotonic_violations)

LADDER = [Pack("a", 99, 100), Pack("b", 499, 550), Pack("c", 999, 1200)]


class GemLadderTests(unittest.TestCase):
    def test_bonus_base_is_zero(self):
        b = bonus_vs_base(LADDER)
        self.assertEqual(b["a"], 0.0)
        self.assertGreater(b["c"], b["b"])

    def test_monotonic_ok(self):
        self.assertEqual(monotonic_violations(LADDER), [])

    def test_monotonic_violation_detected(self):
        bad = [Pack("a", 99, 100), Pack("b", 499, 480)]
        self.assertEqual(monotonic_violations(bad), [("a", "b")])

    def test_knapsack(self):
        # $9.98 budget: two "b" packs = 1100 gems beats ten "a" packs (1000).
        self.assertEqual(max_gems_within(998, LADDER[:2]), 1100)
        self.assertEqual(max_gems_within(50, LADDER), 0)

    def test_dominated_pack(self):
        self.assertEqual(dominated_packs(LADDER), [])
        broken = [Pack("a", 99, 100), Pack("b", 499, 550), Pack("c", 999, 1050)]
        # Two "b" packs cost $9.98 and give 1100 >= 1050.
        self.assertEqual(dominated_packs(broken), [("c", 1100)])

    def test_item_cost_falls_with_tier(self):
        cost = item_cost_by_tier(1200, LADDER)
        self.assertAlmostEqual(cost["c"], 9.99)
        self.assertGreater(cost["a"], cost["c"])

    def test_blended_price(self):
        p = blended_price_per_gem(LADDER, {"a": 0.5, "b": 0.5, "c": 0.0})
        self.assertAlmostEqual(p, (0.99 + 4.99) / (100 + 550))
        with self.assertRaises(ValueError):
            blended_price_per_gem(LADDER, {"a": 0.5})


if __name__ == "__main__":
    unittest.main()
