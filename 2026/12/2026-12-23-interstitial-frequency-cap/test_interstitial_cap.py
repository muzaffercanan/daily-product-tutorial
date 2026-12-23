import unittest

from interstitial_cap import (ecpm_at_load, evaluate_caps,
                              impressions_per_session, simulate_cap,
                              unconstrained_peak)


class TestImpressions(unittest.TestCase):
    def test_cooldown_blocks_close_breaks(self):
        # breaks every 40 s, cooldown 60 s -> every other break shows an ad
        breaks = [40, 80, 120, 160, 200, 240]
        self.assertEqual(impressions_per_session(breaks, 60), 3)

    def test_first_ad_delay_and_session_cap(self):
        breaks = [100, 200, 300, 400, 500]
        self.assertEqual(impressions_per_session(breaks, 0, first_ad_break=3), 3)
        self.assertEqual(impressions_per_session(breaks, 0, max_per_session=2), 2)

    def test_no_breaks(self):
        self.assertEqual(impressions_per_session([], 30), 0)


class TestModel(unittest.TestCase):
    def test_ecpm_decays_with_load(self):
        self.assertEqual(ecpm_at_load(0), 0.0)
        self.assertAlmostEqual(ecpm_at_load(1), 12.0)
        self.assertLess(ecpm_at_load(10), ecpm_at_load(2))

    def test_more_ads_lower_retention(self):
        c0, r0 = simulate_cap(0)
        c8, r8 = simulate_cap(8)
        self.assertEqual(r0, 0.0)
        self.assertAlmostEqual(c0[0], 1.0)
        self.assertLess(c8[30], c0[30])
        self.assertGreater(r8, 0.0)

    def test_guardrail_picks_highest_allowed(self):
        caps = list(range(0, 31, 2))
        rows, best = evaluate_caps(caps, max_d7_drop=0.05)
        allowed = [r for r in rows if r["ok"]]
        self.assertEqual(best, max(allowed, key=lambda r: r["ad_ltv"])["cap"])
        self.assertTrue(all(r["d7_drop"] <= 0.05 for r in allowed))
        # the guardrail binds before the revenue peak in this setup
        self.assertLess(best, unconstrained_peak(caps))

    def test_revenue_has_interior_peak(self):
        peak = unconstrained_peak(list(range(0, 41, 2)))
        self.assertTrue(0 < peak < 40)

    def test_impossible_guardrail_returns_zero_cap(self):
        _, best = evaluate_caps([0, 4, 8], max_d7_drop=0.0)
        self.assertEqual(best, 0)


if __name__ == "__main__":
    unittest.main()
