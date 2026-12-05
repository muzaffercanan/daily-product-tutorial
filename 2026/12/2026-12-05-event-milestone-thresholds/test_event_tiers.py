import unittest

from event_tiers import Tier, nice_round, quantile, set_thresholds, simulate_points, TIERS


class TestEventTiers(unittest.TestCase):
    def test_quantile(self):
        self.assertEqual(quantile([1, 2, 3, 4, 5], 0.5), 3)
        self.assertEqual(quantile([0, 10], 0.25), 2.5)

    def test_nice_round(self):
        self.assertEqual(nice_round(1234), 1200)
        self.assertEqual(nice_round(87.4), 87)
        self.assertEqual(nice_round(5678), 5700)

    def test_thresholds_increase_and_hit_targets(self):
        rows = set_thresholds(simulate_points(20_000), TIERS)
        thresholds = [r["threshold"] for r in rows]
        self.assertEqual(thresholds, sorted(set(thresholds)))
        for r in rows:  # 2-sig-fig rounding keeps us within a few points
            self.assertAlmostEqual(r["actual"], r["target"], delta=0.03)

    def test_growth_raises_thresholds(self):
        pts = simulate_points(5_000)
        base = set_thresholds(pts, TIERS)
        grown = set_thresholds(pts, TIERS, growth=1.5)
        for b, g in zip(base, grown):
            self.assertGreater(g["threshold"], b["threshold"])

    def test_rejects_bad_tier_order(self):
        bad = [Tier("A", 0.2, 1), Tier("B", 0.5, 1)]
        with self.assertRaises(ValueError):
            set_thresholds([1, 2, 3], bad)

    def test_ties_keep_tiers_distinct(self):
        rows = set_thresholds([100] * 50, [Tier("A", 0.8, 1), Tier("B", 0.5, 1)])
        self.assertLess(rows[0]["threshold"], rows[1]["threshold"])


if __name__ == "__main__":
    unittest.main()
