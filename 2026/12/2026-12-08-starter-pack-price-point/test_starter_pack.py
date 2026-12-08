import unittest

from starter_pack import (OfferParams, best_price, conversion,
                          immediate_revenue, report, total_value)


def params(**overrides):
    base = dict(max_conversion=0.10, p50=2.0, steepness=2.0, store_fee=0.30)
    base.update(overrides)
    return OfferParams(**base)


class TestStarterPack(unittest.TestCase):
    def test_conversion_half_at_p50(self):
        self.assertAlmostEqual(conversion(2.0, params()), 0.05)

    def test_conversion_free_is_max(self):
        self.assertEqual(conversion(0, params()), 0.10)

    def test_conversion_decreases_with_price(self):
        p = params()
        rates = [conversion(x, p) for x in (0.99, 1.99, 4.99, 9.99)]
        self.assertEqual(rates, sorted(rates, reverse=True))

    def test_immediate_revenue_applies_store_fee(self):
        # 5% conversion * $2 * 70% = $0.07 per eligible player
        self.assertAlmostEqual(immediate_revenue(2.0, params()), 0.07)

    def test_total_equals_immediate_without_follow_on(self):
        p = params()
        self.assertAlmostEqual(total_value(4.99, p), immediate_revenue(4.99, p))

    def test_anyway_buyers_add_no_follow_on(self):
        p = params(follow_on_value=10.0, anyway_share=1.0)
        self.assertAlmostEqual(total_value(2.0, p), immediate_revenue(2.0, p))

    def test_follow_on_pushes_optimal_price_down(self):
        no_follow = params(p50=3.0)
        with_follow = params(p50=3.0, follow_on_value=6.0, anyway_share=0.3)
        self.assertGreater(best_price(no_follow, immediate_revenue),
                           best_price(with_follow, total_value))

    def test_ties_prefer_lower_price(self):
        flat = lambda price, p: 1.0
        self.assertEqual(best_price(params(), flat, tiers=(4.99, 0.99, 1.99)), 0.99)

    def test_report_mentions_both_optima(self):
        text = report(params(follow_on_value=5.0), 1000)
        self.assertIn("best for pack revenue", text)
        self.assertIn("best for total value", text)


if __name__ == "__main__":
    unittest.main()
