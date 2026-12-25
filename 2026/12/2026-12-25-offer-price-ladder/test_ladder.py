import random
import unittest

from ladder import RUNGS, buy_probability, make_players, run_player, simulate


class LadderTests(unittest.TestCase):
    def test_buy_probability_half_at_wtp(self):
        self.assertAlmostEqual(buy_probability(4.99, 4.99), 0.5)
        self.assertGreater(buy_probability(0.99, 4.99), 0.9)
        self.assertLess(buy_probability(49.99, 4.99), 0.01)

    def test_non_payer_never_buys(self):
        rev, n = run_player(0.0, 50, random.Random(1), "ladder")
        self.assertEqual((rev, n), (0, 0))

    def test_ladder_climbs_for_whale(self):
        # Huge WTP: should buy almost every slot and climb to the top rung.
        rev, n = run_player(1e6, 10, random.Random(1), "ladder", start=0)
        self.assertEqual(n, 10)
        self.assertAlmostEqual(rev, sum(RUNGS) + 3 * RUNGS[-1], places=2)

    def test_ladder_beats_fixed_mid_price(self):
        # Same players for both policies, fixed seed -> deterministic.
        players = make_players(20000, seed=7)
        lad = simulate(players, policy="ladder", start=1, down_after=1)
        fix = simulate(players, policy="fixed", fixed=2)
        self.assertGreater(lad["rev_per_player"], fix["rev_per_player"])
        self.assertGreater(lad["payer_conversion"], fix["payer_conversion"])

    def test_kpis_consistent(self):
        r = simulate(make_players(2000, seed=5), policy="fixed", fixed=0)
        self.assertAlmostEqual(r["avg_price"], RUNGS[0])
        self.assertLessEqual(r["payer_conversion"], 1.0)


if __name__ == "__main__":
    unittest.main()
