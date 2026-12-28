import unittest
from subscription_ltv import (Plan, YEAR_DAYS, store_share, renewal_survival,
                              expected_ltv, breakeven_later_renewal)


class TestSubscriptionLTV(unittest.TestCase):
    def test_store_share_steps_after_one_paid_year(self):
        self.assertEqual(store_share(364), 0.70)
        self.assertEqual(store_share(365), 0.85)
        self.assertEqual(store_share(0, small_business=True), 0.85)

    def test_survival_includes_involuntary_churn(self):
        p = Plan("x", 1, 7, 0.5, 0.8, payment_fail=0.1, recovery=0.0)
        self.assertAlmostEqual(renewal_survival(p, 1), 0.45)
        self.assertAlmostEqual(renewal_survival(p, 2), 0.72)

    def test_perfect_retention_counts_every_cycle(self):
        p = Plan("m", 10, YEAR_DAYS / 12, 1.0, 1.0, payment_fail=0.0)
        r = expected_ltv(p, horizon_days=2 * YEAR_DAYS)
        self.assertAlmostEqual(r["expected_paid_cycles"], 24, places=6)
        # 12 cycles at 70% + 12 cycles at 85%
        self.assertAlmostEqual(r["net"], 12 * 7 + 12 * 8.5, places=2)

    def test_weekly_85_split_starts_at_week_54(self):
        p = Plan("w", 1, 7, 1.0, 1.0, payment_fail=0.0)
        r = expected_ltv(p, horizon_days=54 * 7)  # cycles 0..53
        self.assertAlmostEqual(r["net"], 53 * 0.70 + 1 * 0.85, places=2)

    def test_better_recovery_raises_ltv(self):
        base = Plan("m", 10, 30, 0.6, 0.8, payment_fail=0.1, recovery=0.3)
        better = Plan("m", 10, 30, 0.6, 0.8, payment_fail=0.1, recovery=0.8)
        self.assertGreater(expected_ltv(better)["net"], expected_ltv(base)["net"])

    def test_breakeven_reaches_target(self):
        p = Plan("w", 4.99, 7, 0.7, 0.9)
        target = 40.0
        r = breakeven_later_renewal(p, target)
        tuned = Plan(**{**p.__dict__, "later_renewal": r})
        self.assertGreaterEqual(expected_ltv(tuned)["net"], target - 0.01)
        self.assertEqual(breakeven_later_renewal(p, 1e9), 1.0)


if __name__ == "__main__":
    unittest.main()
