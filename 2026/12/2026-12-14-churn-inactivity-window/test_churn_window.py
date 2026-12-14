import unittest
from churn_window import idle_gaps, return_rate_after_idle, pick_window, simulate_players

class TestChurnWindow(unittest.TestCase):
    def test_idle_gaps(self):
        completed, trailing = idle_gaps([0, 1, 4, 10], obs_end=15)
        self.assertEqual(completed, [2, 5])
        self.assertEqual(trailing, 5)

    def test_return_rate_hand_computed(self):
        # gaps: P1 completed 3 (returned), P2 completed 20 (no return in 7d),
        # P3 trailing 2 at obs_end (censored, excluded for k=3,H=7)
        players = [[0, 4, 5], [0, 21], [0, 28]]
        rate, n = return_rate_after_idle(players, obs_end=30, k=3, horizon=7)
        # P1: g=3 -> returned. P2: g=20 >= 10 -> not returned.
        # P1 trailing 25 >= 10 -> not returned. P2 trailing 9 < 10 -> excluded.
        # P3: g=27 -> not returned; trailing 2 < k -> ignored.
        self.assertEqual(n, 4)
        self.assertAlmostEqual(rate, 1 / 4)

    def test_no_episodes(self):
        rate, n = return_rate_after_idle([[0, 1, 2]], obs_end=2, k=5, horizon=7)
        self.assertIsNone(rate)
        self.assertEqual(n, 0)

    def test_rate_falls_with_longer_idle_on_simulation(self):
        players, obs_end = simulate_players(n=800, days=60, seed=1)
        r1, _ = return_rate_after_idle(players, obs_end, 1, 14)
        r10, _ = return_rate_after_idle(players, obs_end, 10, 14)
        self.assertGreater(r1, r10)

    def test_pick_window_is_smallest_meeting_target(self):
        players, obs_end = simulate_players(n=800, days=60, seed=1)
        k, table = pick_window(players, obs_end, horizon=14, max_false_churn=0.10)
        self.assertIsNotNone(k)
        for kk, rate, _ in table:
            if kk < k and rate is not None:
                self.assertGreater(rate, 0.10)
        self.assertLessEqual(dict((r[0], r[1]) for r in table)[k], 0.10)

if __name__ == "__main__":
    unittest.main()
