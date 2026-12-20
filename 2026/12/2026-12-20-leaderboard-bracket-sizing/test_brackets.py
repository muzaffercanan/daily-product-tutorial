import unittest

from brackets import form_brackets, make_players, simulate, summarize
import random


class TestBrackets(unittest.TestCase):
    def setUp(self):
        self.s = make_players(400, seed=3)

    def test_brackets_cover_everyone_once(self):
        for mode in ("random", "matched"):
            groups = form_brackets(self.s, 30, mode, random.Random(0))
            flat = [i for g in groups for i in g]
            self.assertEqual(sorted(flat), list(range(400)))
            self.assertTrue(all(len(g) <= 30 for g in groups))

    def test_matched_brackets_are_sorted_by_strength(self):
        groups = form_brackets(self.s, 50, "matched", random.Random(0))
        self.assertLessEqual(max(self.s[i] for i in groups[0]),
                             min(self.s[i] for i in groups[1]))

    def test_cost_is_k_over_size(self):
        p = simulate(self.s, 50, 5, "random", weeks=20)
        self.assertAlmostEqual(sum(p) / len(p), 5 / 50, places=6)  # 400 = 8 full brackets

    def test_matched_spreads_wins(self):
        rnd = summarize(simulate(self.s, 50, 3, "random", weeks=60), self.s)
        mat = summarize(simulate(self.s, 50, 3, "matched", weeks=60), self.s)
        self.assertGreater(mat["real_shot_share"], rnd["real_shot_share"])
        self.assertLess(mat["top10_reward_share"], rnd["top10_reward_share"])
        self.assertLess(rnd["win_by_quartile"][0], 0.01)   # weakest almost never win
        self.assertGreater(mat["win_by_quartile"][0], 0.02)  # matched: weak players get a shot

    def test_perfect_matching_equalizes_odds(self):
        p = simulate(self.s, 50, 5, "matched", weeks=60, est_noise=0.0)
        q = summarize(p, self.s)["win_by_quartile"]
        for x in q:
            self.assertAlmostEqual(x, 0.10, delta=0.01)

    def test_invalid_args(self):
        with self.assertRaises(ValueError):
            simulate(self.s, 10, 11, "random", weeks=1)
        with self.assertRaises(ValueError):
            form_brackets(self.s, 10, "elo", random.Random(0))


if __name__ == "__main__":
    unittest.main()
