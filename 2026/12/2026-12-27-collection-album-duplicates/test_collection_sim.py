import random
import unittest

from collection_sim import (draws_for_quantile_uniform, expected_draws_uniform,
                            prob_complete_uniform, simulate_one, summarize)


class TestCollectionSim(unittest.TestCase):
    def test_expected_small_cases(self):
        self.assertAlmostEqual(expected_draws_uniform(1), 1.0)
        self.assertAlmostEqual(expected_draws_uniform(2), 3.0)  # 2 * (1 + 1/2)

    def test_prob_complete_edges(self):
        self.assertAlmostEqual(prob_complete_uniform(5, 4), 0.0)  # fewer drops than cards
        self.assertAlmostEqual(prob_complete_uniform(2, 2), 0.5)
        self.assertGreater(prob_complete_uniform(10, 100), 0.99)

    def test_quantile_monotone(self):
        self.assertLess(draws_for_quantile_uniform(20, 0.5), draws_for_quantile_uniform(20, 0.9))

    def test_simulation_matches_formula(self):
        s = summarize([1] * 10, runs=6000, seed=1)
        self.assertAlmostEqual(s["mean"], expected_draws_uniform(10), delta=1.0)

    def test_exchange_never_slower(self):
        w = [10] * 6 + [4] * 2 + [1]
        base = summarize(w, None, runs=2000)["mean"]
        cheap = summarize(w, 3, runs=2000)["mean"]
        self.assertLess(cheap, base)

    def test_single_run_at_least_set_size_without_exchange(self):
        self.assertGreaterEqual(simulate_one([1] * 8, random.Random(3)), 8)


if __name__ == "__main__":
    unittest.main()
