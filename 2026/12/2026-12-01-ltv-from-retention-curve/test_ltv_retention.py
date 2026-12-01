import math
import unittest

from ltv_retention import (PowerLawFit, expected_active_days, fit_power_law,
                           ltv, payback_day)


class TestLtvRetention(unittest.TestCase):
    def test_recovers_exact_power_law(self):
        true = PowerLawFit(a=0.4, b=0.5)
        observed = {d: true.retention(d) for d in (1, 3, 7, 14, 30)}
        fit = fit_power_law(observed)
        self.assertAlmostEqual(fit.a, 0.4, places=9)
        self.assertAlmostEqual(fit.b, 0.5, places=9)

    def test_day_zero_is_full_cohort(self):
        self.assertEqual(PowerLawFit(0.3, 0.6).retention(0), 1.0)

    def test_retention_is_capped_at_one(self):
        self.assertLessEqual(PowerLawFit(1.5, 0.1).retention(1), 1.0)

    def test_active_days_hand_computed(self):
        fit = PowerLawFit(a=0.5, b=1.0)  # r(1)=0.5, r(2)=0.25
        self.assertAlmostEqual(expected_active_days(fit, 2), 1.75)

    def test_ltv_scales_with_arpdau_and_grows_with_horizon(self):
        fit = PowerLawFit(0.4, 0.5)
        self.assertAlmostEqual(ltv(fit, 0.2, 30), 2 * ltv(fit, 0.1, 30))
        self.assertGreater(ltv(fit, 0.1, 180), ltv(fit, 0.1, 90))

    def test_payback_day(self):
        fit = PowerLawFit(a=0.5, b=1.0)
        # cumulative revenue at ARPDAU=1: day0=1.0, day1=1.5, day2=1.75
        self.assertEqual(payback_day(fit, 1.0, 1.6), 2)
        self.assertIsNone(payback_day(fit, 0.01, 100.0, max_day=365))

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            fit_power_law({1: 0.4})
        with self.assertRaises(ValueError):
            fit_power_law({1: 0.4, 7: 0.0})
        with self.assertRaises(ValueError):
            PowerLawFit(0.4, 0.5).retention(-1)

    def test_fit_is_reasonable_on_noisy_data(self):
        fit = fit_power_law({1: 0.42, 3: 0.28, 7: 0.19, 14: 0.135, 30: 0.09})
        self.assertTrue(0.3 < fit.b < 0.6)
        self.assertTrue(math.isclose(fit.retention(7), 0.19, rel_tol=0.1))


if __name__ == "__main__":
    unittest.main()
