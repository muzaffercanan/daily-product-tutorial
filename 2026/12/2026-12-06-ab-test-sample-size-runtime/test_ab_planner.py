import unittest

from ab_planner import mde_for_n, power_at_n, runtime_days, sample_size_per_arm


class TestABPlanner(unittest.TestCase):
    def test_known_sample_size(self):
        # Textbook case: 10% -> 12%, alpha .05, power .8 needs ~3,841 per arm.
        self.assertAlmostEqual(sample_size_per_arm(0.10, 0.02), 3841, delta=5)

    def test_halving_mde_roughly_quadruples_n(self):
        n1 = sample_size_per_arm(0.18, 0.02)
        n2 = sample_size_per_arm(0.18, 0.01)
        self.assertAlmostEqual(n2 / n1, 4, delta=0.15)

    def test_power_round_trip(self):
        n = sample_size_per_arm(0.18, 0.01)
        self.assertAlmostEqual(power_at_n(0.18, 0.01, n), 0.80, delta=0.005)

    def test_mde_round_trip(self):
        n = sample_size_per_arm(0.30, 0.015)
        self.assertAlmostEqual(mde_for_n(0.30, n), 0.015, delta=0.0005)

    def test_runtime_rounds_to_weeks_and_adds_window(self):
        rt = runtime_days(10_000, daily_installs=2_000, traffic_share=1.0)
        self.assertEqual(rt["enroll_days"], 14)  # 10 days -> 2 full weeks
        self.assertEqual(rt["total_days"], 21)
        rt = runtime_days(10_000, 2_000, round_to_weeks=False, metric_window=1)
        self.assertEqual(rt, {"enroll_days": 10, "total_days": 11})

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            sample_size_per_arm(0.5, 0)
        with self.assertRaises(ValueError):
            sample_size_per_arm(0.95, 0.10)


if __name__ == "__main__":
    unittest.main()
