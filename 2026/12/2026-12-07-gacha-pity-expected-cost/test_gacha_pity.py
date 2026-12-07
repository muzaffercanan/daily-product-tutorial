import unittest

from gacha_pity import PityConfig, first_drop_pmf, rate_at, simulate, summarize


class GachaPityTest(unittest.TestCase):
    def setUp(self):
        self.cfg = PityConfig(0.01, 60, 0.05, 80)

    def test_rate_schedule(self):
        self.assertEqual(rate_at(self.cfg, 1), 0.01)
        self.assertEqual(rate_at(self.cfg, 59), 0.01)
        self.assertAlmostEqual(rate_at(self.cfg, 60), 0.06)
        self.assertEqual(rate_at(self.cfg, 80), 1.0)

    def test_pmf_sums_to_one(self):
        self.assertAlmostEqual(sum(first_drop_pmf(self.cfg)), 1.0, places=12)

    def test_hard_pity_only_closed_form(self):
        # Without soft pity, P(reach hard pity) = (1-p)^(H-1).
        cfg = PityConfig(0.01, 80, 0.0, 80)
        s = summarize(cfg)
        self.assertAlmostEqual(s["hit_hard_pity"], 0.99 ** 79, places=12)
        # E[pulls] = (1 - (1-p)^H) / p for a geometric capped at H.
        self.assertAlmostEqual(s["expected_pulls"], (1 - 0.99 ** 80) / 0.01, places=9)

    def test_soft_pity_lowers_cost(self):
        hard_only = summarize(PityConfig(0.01, 80, 0.0, 80))
        soft = summarize(self.cfg)
        self.assertLess(soft["expected_pulls"], hard_only["expected_pulls"])
        self.assertGreater(soft["effective_rate"], 0.01)

    def test_percentiles_ordered(self):
        s = summarize(self.cfg)
        self.assertLessEqual(s["p50"], s["p90"])
        self.assertLessEqual(s["p90"], s["p99"])
        self.assertLessEqual(s["p99"], 80)

    def test_monte_carlo_matches_exact(self):
        exact = summarize(self.cfg)["expected_pulls"]
        self.assertAlmostEqual(simulate(self.cfg), exact, delta=0.6)

    def test_invalid_config(self):
        with self.assertRaises(ValueError):
            PityConfig(0.0, 60, 0.05, 80)
        with self.assertRaises(ValueError):
            PityConfig(0.01, 90, 0.05, 80)


if __name__ == "__main__":
    unittest.main()
