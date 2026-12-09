import unittest

from push_frequency import PushModel, best_frequency, holdout_lift, simulate


class HoldoutLiftTest(unittest.TestCase):
    def test_lift_and_interval(self):
        lift, lo, hi = holdout_lift(4_620, 60_000, 3_540, 60_000)
        self.assertAlmostEqual(lift, 0.018, places=6)
        self.assertLess(lo, lift)
        self.assertGreater(hi, lift)
        self.assertGreater(lo, 0)  # clearly significant at this sample size

    def test_no_effect_interval_spans_zero(self):
        _, lo, hi = holdout_lift(500, 10_000, 500, 10_000)
        self.assertLess(lo, 0)
        self.assertGreater(hi, 0)

    def test_rejects_empty_group(self):
        with self.assertRaises(ValueError):
            holdout_lift(0, 0, 10, 100)


class PushModelTest(unittest.TestCase):
    def setUp(self):
        self.m = PushModel(first_push_lift=0.02, decay=0.5, base_optout=0.004, fatigue=0.6)

    def test_daily_lift_geometric_series(self):
        self.assertEqual(self.m.daily_lift(0), 0.0)
        self.assertAlmostEqual(self.m.daily_lift(1), 0.02)
        self.assertAlmostEqual(self.m.daily_lift(3), 0.02 * (1 + 0.5 + 0.25))

    def test_no_decay_is_linear(self):
        m = PushModel(0.01, 1.0, 0.0, 0.0)
        self.assertAlmostEqual(m.daily_lift(4), 0.04)

    def test_zero_pushes_keeps_audience(self):
        sessions, reach = simulate(self.m, 1_000, 0, 30)
        self.assertEqual(sessions, 0.0)
        self.assertEqual(reach, 1_000)

    def test_single_day_matches_hand_calc(self):
        sessions, reach = simulate(self.m, 10_000, 2, 1)
        self.assertAlmostEqual(sessions, 10_000 * 0.02 * 1.5)
        self.assertAlmostEqual(reach, 10_000 * (1 - 0.004 * 1.6) ** 2)

    def test_longer_horizon_never_favours_more_pushes(self):
        best_short, _ = best_frequency(self.m, 100_000, days=7)
        best_long, _ = best_frequency(self.m, 100_000, days=180)
        self.assertGreaterEqual(best_short, best_long)
        self.assertGreaterEqual(best_long, 1)


if __name__ == "__main__":
    unittest.main()
