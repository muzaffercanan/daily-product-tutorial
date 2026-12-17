import unittest

from upgrade_curves import (first_level_over, geometric_cost, geometric_income,
                            linear_income, pacing_report, polynomial_cost,
                            solve_growth_for_target, wait_times)


class TestUpgradeCurves(unittest.TestCase):
    def test_cost_functions(self):
        self.assertEqual(polynomial_cost(10, 2)(3), 90)
        self.assertAlmostEqual(geometric_cost(100, 1.5)(3), 225)
        self.assertEqual(linear_income(100, 20)(1), 100)
        self.assertEqual(linear_income(100, 20)(4), 160)

    def test_wait_times_basic(self):
        waits = wait_times(polynomial_cost(10, 1), linear_income(10, 0), 4)
        self.assertEqual(waits, [2.0, 3.0, 4.0])

    def test_matched_growth_is_flat(self):
        waits = wait_times(geometric_cost(100, 1.2), geometric_income(50, 1.2),
                           30)
        for w in waits:
            self.assertAlmostEqual(w, 2.4)  # 100*1.2 / 50
        self.assertAlmostEqual(pacing_report(waits)["stretch"], 1.0)

    def test_geometric_outruns_linear_income(self):
        income = linear_income(100, 20)
        poly = pacing_report(wait_times(polynomial_cost(60, 2), income, 50))
        geo = pacing_report(wait_times(geometric_cost(100, 1.15), income, 50))
        self.assertGreater(geo["stretch"], poly["stretch"])

    def test_solver_hits_target(self):
        income = linear_income(100, 20)
        g = solve_growth_for_target(100, income, 50, target_hours=336)
        total = sum(wait_times(geometric_cost(100, g), income, 50))
        self.assertAlmostEqual(total, 336, places=4)
        self.assertGreater(g, 1.0)

    def test_solver_unreachable(self):
        with self.assertRaises(ValueError):
            solve_growth_for_target(100, linear_income(100, 20), 10,
                                    target_hours=1e12)

    def test_first_level_over(self):
        self.assertEqual(first_level_over([1, 2, 5, 9], 4), 3)
        self.assertIsNone(first_level_over([1, 2], 4))

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            wait_times(polynomial_cost(1, 1), linear_income(1, 0), 1)
        with self.assertRaises(ValueError):
            wait_times(polynomial_cost(1, 1), linear_income(0, 0), 3)


if __name__ == "__main__":
    unittest.main()
