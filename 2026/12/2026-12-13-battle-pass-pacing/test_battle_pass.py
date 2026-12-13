import unittest

from battle_pass import (PassConfig, Segment, evaluate, final_tier,
                         days_to_complete, xp_per_tier_for_target, SEGMENTS)


class TestBattlePass(unittest.TestCase):
    def setUp(self):
        self.cfg = PassConfig(tiers=50, xp_per_tier=1000, season_days=42,
                              skip_price=1.0)

    def test_final_tier_capped(self):
        whale = Segment("w", 1.0, 7, 10_000)
        self.assertEqual(final_tier(whale, self.cfg), 50)

    def test_final_tier_value(self):
        # 42 days * 5/7 = 30 active days * 1100 = 33,000 XP -> tier 33
        self.assertEqual(final_tier(SEGMENTS[1], self.cfg), 33)

    def test_days_to_complete(self):
        seg = Segment("s", 1.0, 7, 1000)
        self.assertAlmostEqual(days_to_complete(seg, self.cfg), 50.0)

    def test_completion_and_skip_revenue(self):
        segs = [Segment("done", 0.5, 7, 2000),      # finishes
                Segment("near", 0.5, 7, 1100)]      # 46,200 XP -> tier 46
        res = evaluate(self.cfg, segs)
        self.assertAlmostEqual(res["completion_rate"], 0.5)
        # 0.5 share * 0.35 propensity * 4 missing tiers * $1
        self.assertAlmostEqual(res["skip_revenue_per_owner"], 0.7)

    def test_far_miss_buys_nothing(self):
        res = evaluate(self.cfg, [Segment("far", 1.0, 2, 500)])
        self.assertEqual(res["skip_revenue_per_owner"], 0.0)

    def test_shares_must_sum_to_one(self):
        with self.assertRaises(ValueError):
            evaluate(self.cfg, [Segment("x", 0.4, 5, 1000)])

    def test_target_xp_gives_buffer(self):
        core = SEGMENTS[1]
        xp = xp_per_tier_for_target(self.cfg, core, buffer_days=7)
        cfg = PassConfig(50, xp, 42, 1.0)
        self.assertLessEqual(days_to_complete(core, cfg), 35.0 + 1e-9)
        self.assertEqual(final_tier(core, cfg), 50)


if __name__ == "__main__":
    unittest.main()
