import math
import random
import unittest

from peeking import msprt_lambda, run_test, simulate, z_test_p


class TestPeeking(unittest.TestCase):
    def test_z_test_identical_arms(self):
        self.assertAlmostEqual(z_test_p(40, 1000, 40, 1000), 1.0)

    def test_z_test_known_value(self):
        # 10% vs 15% with 1000 per arm -> z ~ 3.38, p ~ 0.0007
        p = z_test_p(100, 1000, 150, 1000)
        self.assertTrue(0.0005 < p < 0.001)

    def test_lambda_shrinks_with_no_difference(self):
        # With zero observed difference, Lambda = sqrt(V/(V+n tau^2)) < 1
        lam = msprt_lambda(40, 40, 1000, 0.02)
        self.assertLess(lam, 1.0)
        v = 2 * 0.04 * 0.96
        self.assertAlmostEqual(lam, math.sqrt(v / (v + 1000 * 0.02 ** 2)))

    def test_lambda_grows_with_big_difference(self):
        self.assertGreater(msprt_lambda(400, 600, 5000, 0.02), 1e6)

    def test_run_test_keys(self):
        out = run_test(0.04, 0.04, 50, 3, 0.05, 0.02, random.Random(1))
        self.assertEqual(set(out), {"fixed", "peek", "msprt"})

    def test_peeking_inflates_false_positives(self):
        res = simulate(0.04, 0.04, runs=600, seed=3)
        self.assertLess(res["fixed"], 0.09)        # near nominal 5%
        self.assertGreater(res["peek"], res["fixed"] * 1.8)
        self.assertLessEqual(res["msprt"], 0.06)   # stays under alpha

    def test_power_order_with_real_lift(self):
        res = simulate(0.04, 0.05, runs=300, seed=5)
        self.assertGreater(res["fixed"], 0.5)
        self.assertGreater(res["msprt"], 0.3)


if __name__ == "__main__":
    unittest.main()
