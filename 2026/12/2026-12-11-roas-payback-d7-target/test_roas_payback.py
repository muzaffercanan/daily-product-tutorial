import unittest

from roas_payback import (HISTORICAL_CURVE, fit_power_law, grade_campaigns,
                          multiplier, payback_day, required_d7_roas, roas_at)


class TestRoasPayback(unittest.TestCase):
    def test_fit_recovers_exact_power_law(self):
        curve = {d: 0.05 * d ** 0.5 for d in (1, 7, 30, 90)}
        a, b = fit_power_law(curve)
        self.assertAlmostEqual(a, 0.05, places=6)
        self.assertAlmostEqual(b, 0.5, places=6)

    def test_multiplier_is_one_at_base_day(self):
        a, b = fit_power_law(HISTORICAL_CURVE)
        self.assertAlmostEqual(multiplier(7, a, b), 1.0)
        self.assertGreater(multiplier(180, a, b), multiplier(30, a, b))

    def test_required_d7_reaches_target(self):
        a, b = fit_power_law(HISTORICAL_CURVE)
        req = required_d7_roas(1.0, 180, a, b)
        # A cohort with that D7 and the same curve shape hits 100% at D180.
        self.assertAlmostEqual(req * multiplier(180, a, b), 1.0)
        self.assertAlmostEqual(required_d7_roas(1.0, 180, a, b, margin=0.1), req * 1.1)

    def test_payback_day(self):
        # ROAS = 0.1 * t^0.5 -> 1.0 at t = 100
        self.assertEqual(payback_day(0.1, 0.5), 100)
        self.assertIsNone(payback_day(0.01, 0.2))   # beyond cap
        self.assertIsNone(payback_day(0.5, 0.0))    # flat curve
        a, b = fit_power_law(HISTORICAL_CURVE)
        day = payback_day(a, b)
        self.assertGreaterEqual(roas_at(day, a, b), 1.0)

    def test_grade_campaigns(self):
        grades = grade_campaigns({"a": 0.30, "b": 0.26, "c": 0.10}, 0.28)
        self.assertEqual(grades, {"a": "scale", "b": "watch", "c": "cut"})

    def test_min_day_tracks_tail_better(self):
        observed_d90 = HISTORICAL_CURVE[90]
        err_all = abs(roas_at(90, *fit_power_law(HISTORICAL_CURVE)) - observed_d90)
        err_d7 = abs(roas_at(90, *fit_power_law(HISTORICAL_CURVE, min_day=7)) - observed_d90)
        self.assertLess(err_d7, err_all)

    def test_fit_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            fit_power_law({7: 0.2})
        with self.assertRaises(ValueError):
            fit_power_law({7: 0.2, 0: 0.0})


if __name__ == "__main__":
    unittest.main()
