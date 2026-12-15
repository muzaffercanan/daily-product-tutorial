import math
import unittest

from event_cadence import best_gap, fit_recovery, recovery, revenue_per_day


class TestEventCadence(unittest.TestCase):
    def test_recovery_shape(self):
        self.assertEqual(recovery(0, 0.4, 3), 0.0)
        self.assertAlmostEqual(recovery(3, 0.4, 3), 0.4 * (1 - math.exp(-1)))
        self.assertLess(recovery(50, 0.4, 3), 0.4)
        self.assertAlmostEqual(recovery(50, 0.4, 3), 0.4, places=6)

    def test_fit_recovers_true_parameters(self):
        gaps = [1, 2, 3, 5, 8, 13]
        rates = [recovery(g, 0.35, 4.0) for g in gaps]
        p_max, tau = fit_recovery(gaps, rates)
        self.assertAlmostEqual(p_max, 0.35, places=3)
        self.assertAlmostEqual(tau, 4.0, places=1)

    def test_fit_validates_input(self):
        with self.assertRaises(ValueError):
            fit_recovery([1], [0.1])
        with self.assertRaises(ValueError):
            fit_recovery([0, 2], [0.0, 0.2])

    def test_revenue_per_day_formula(self):
        value = revenue_per_day(4, 3, 0.4, 2.0, 1000, 1.0, 10)
        expected = (1000 * recovery(4, 0.4, 2.0) - 30) / 7
        self.assertAlmostEqual(value, expected)

    def test_fast_recovery_favors_short_gaps(self):
        (fast_gap, _), _ = best_gap(3, 0.4, 1.0, 100_000, 0.5)
        (slow_gap, _), _ = best_gap(3, 0.4, 8.0, 100_000, 0.5)
        self.assertLess(fast_gap, slow_gap)

    def test_cannibalization_lengthens_gap(self):
        (no_cost, _), _ = best_gap(3, 0.4, 3.0, 100_000, 0.5, 0)
        (cost, _), _ = best_gap(3, 0.4, 3.0, 100_000, 0.5, 4_000)
        self.assertGreaterEqual(cost, no_cost)

    def test_table_covers_all_gaps(self):
        _, table = best_gap(2, 0.3, 3.0, 1000, 1.0, max_gap=10)
        self.assertEqual([g for g, _ in table], list(range(1, 11)))


if __name__ == "__main__":
    unittest.main()
