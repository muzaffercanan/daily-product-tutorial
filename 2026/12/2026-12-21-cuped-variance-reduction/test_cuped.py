import statistics
import unittest

from cuped import analyze, cuped_adjust, simulate_players, theta, welch_z


class TestTheta(unittest.TestCase):
    def test_exact_linear_relation(self):
        xs = [1.0, 2.0, 3.0, 4.0, 5.0]
        ys = [2 * x + 1 for x in xs]
        self.assertAlmostEqual(theta(xs, ys), 2.0)
        # Perfectly explained metric -> adjusted values are constant.
        adj = cuped_adjust(xs, ys, 2.0, statistics.fmean(xs))
        self.assertAlmostEqual(statistics.pvariance(adj), 0.0)

    def test_adjustment_preserves_mean(self):
        xs = [3.0, 7.0, 1.0, 9.0]
        ys = [4.0, 8.0, 2.0, 7.0]
        adj = cuped_adjust(xs, ys, theta(xs, ys), statistics.fmean(xs))
        self.assertAlmostEqual(statistics.fmean(adj), statistics.fmean(ys))


class TestWelch(unittest.TestCase):
    def test_identical_groups(self):
        r = welch_z([1.0, 2.0, 3.0], [1.0, 2.0, 3.0])
        self.assertEqual(r["diff"], 0.0)
        self.assertAlmostEqual(r["p"], 1.0)


class TestCuped(unittest.TestCase):
    def test_variance_reduction_close_to_rho_squared(self):
        res = analyze(simulate_players(3000, 0.0, 11), simulate_players(3000, 0.0, 12))
        self.assertGreater(res["variance_reduction"], 0.4)
        self.assertAlmostEqual(res["variance_reduction"], res["rho"] ** 2, delta=0.05)
        self.assertLess(res["cuped"]["se"], res["raw"]["se"])

    def test_unbiased_across_replications(self):
        # True lift 5% of mean engagement (~24 levels) => ~1.2 levels.
        diffs = []
        for s in range(20):
            res = analyze(simulate_players(1500, 0.0, 100 + 2 * s),
                          simulate_players(1500, 0.05, 101 + 2 * s))
            diffs.append(res["cuped"]["diff"])
        self.assertAlmostEqual(statistics.fmean(diffs), 1.2, delta=0.25)

    def test_aa_test_usually_not_significant(self):
        false_positives = sum(
            analyze(simulate_players(1000, 0.0, 500 + 2 * s),
                    simulate_players(1000, 0.0, 501 + 2 * s))["cuped"]["p"] < 0.05
            for s in range(20)
        )
        self.assertLessEqual(false_positives, 4)


if __name__ == "__main__":
    unittest.main()
