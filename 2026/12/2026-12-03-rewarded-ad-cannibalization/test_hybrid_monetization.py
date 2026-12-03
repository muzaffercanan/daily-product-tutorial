import unittest

from hybrid_monetization import (HybridParams, ad_arpdau, best_cap,
                                 breakeven_cannibalization,
                                 expected_views_per_watcher, iap_arpdau,
                                 net_arpdau)


def params(**overrides):
    base = dict(iap_arpdau=0.10, watcher_share=0.5, base_ecpm=20.0, ecpm_decay=1.0,
                fill_rate=1.0, usage_decay=1.0, cannibal_per_view=0.0)
    base.update(overrides)
    return HybridParams(**base)


class TestHybridMonetization(unittest.TestCase):
    def test_views_per_watcher(self):
        self.assertEqual(expected_views_per_watcher(0, 0.5), 0)
        self.assertAlmostEqual(expected_views_per_watcher(3, 0.5), 1.75)

    def test_ad_arpdau_simple(self):
        # 50% watchers * 2 views * $20/1000 = $0.02 per DAU
        self.assertAlmostEqual(ad_arpdau(2, params()), 0.02)

    def test_no_ads_means_no_change(self):
        p = params(cannibal_per_view=0.1)
        self.assertEqual(ad_arpdau(0, p), 0)
        self.assertAlmostEqual(net_arpdau(0, p), p.iap_arpdau)

    def test_iap_floored_at_zero(self):
        self.assertEqual(iap_arpdau(50, params(cannibal_per_view=0.5)), 0.0)

    def test_without_cannibalization_more_cap_is_better(self):
        self.assertEqual(best_cap(params(), max_cap=10), 10)

    def test_heavy_cannibalization_prefers_no_ads(self):
        # each view per DAU earns $20/1000 = $0.02 but costs 30% of $0.10 = $0.03 of IAP
        self.assertEqual(best_cap(params(cannibal_per_view=0.30), max_cap=3), 0)

    def test_interior_optimum(self):
        p = params(ecpm_decay=0.8, usage_decay=0.9, cannibal_per_view=0.02)
        cap = best_cap(p)
        self.assertTrue(0 < cap < 20)
        self.assertGreaterEqual(net_arpdau(cap, p), net_arpdau(cap + 1, p))
        self.assertGreaterEqual(net_arpdau(cap, p), net_arpdau(cap - 1, p))

    def test_breakeven(self):
        self.assertAlmostEqual(breakeven_cannibalization(2, params()), 0.2)
        self.assertEqual(breakeven_cannibalization(2, params(iap_arpdau=0)), float("inf"))


if __name__ == "__main__":
    unittest.main()
