import unittest

from payer_concentration import (gini, segment, simulate_spend, top_share,
                                 whale_shock)


class TestPayerConcentration(unittest.TestCase):
    def test_gini_equal_is_zero(self):
        self.assertAlmostEqual(gini([5, 5, 5, 5]), 0.0)

    def test_gini_one_payer_pays_all(self):
        # n=4, one payer: G = (n-1)/n = 0.75 (max for finite n)
        self.assertAlmostEqual(gini([0, 0, 0, 100]), 0.75)

    def test_top_share(self):
        spend = [100] + [1] * 99  # one whale among 100 payers
        self.assertAlmostEqual(top_share(spend, 0.01), 100 / 199)
        self.assertAlmostEqual(top_share(spend, 1.0), 1.0)
        with self.assertRaises(ValueError):
            top_share(spend, 0)

    def test_segments_partition_revenue(self):
        spend = simulate_spend(1000, alpha=1.3)
        segs = segment(spend)
        self.assertEqual(sum(s["payers"] for s in segs.values()), 1000)
        self.assertAlmostEqual(sum(s["share"] for s in segs.values()), 1.0)
        self.assertEqual(segs["whale"]["payers"], 100)
        self.assertGreaterEqual(segs["whale"]["min_spend"],
                                segs["dolphin"]["min_spend"])

    def test_whale_shock(self):
        self.assertAlmostEqual(whale_shock([50, 30, 10, 10], 2), 0.8)
        self.assertEqual(whale_shock([], 3), 0.0)

    def test_fatter_tail_is_more_concentrated(self):
        casual = simulate_spend(5000, alpha=1.6)
        midcore = simulate_spend(5000, alpha=1.1)
        self.assertGreater(gini(midcore), gini(casual))
        self.assertGreater(top_share(midcore, 0.1), top_share(casual, 0.1))


if __name__ == "__main__":
    unittest.main()
