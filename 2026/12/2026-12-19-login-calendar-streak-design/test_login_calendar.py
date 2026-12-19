import unittest
from login_calendar import simulate, compare, CALENDAR, POLICIES


class TestLoginCalendar(unittest.TestCase):
    def test_perfect_player_identical_across_policies(self):
        # p=1 never misses: 14 days = two full cycles for every policy.
        for policy in POLICIES:
            r = simulate(1.0, policy, days=14)
            self.assertAlmostEqual(r["logins"], 14)
            self.assertAlmostEqual(r["currency"], 2 * sum(CALENDAR))
            self.assertAlmostEqual(r["jackpots"], 2)
            self.assertAlmostEqual(r["p_reach_jackpot"], 1.0)

    def test_logins_equal_p_times_days_without_bonus(self):
        for policy in POLICIES:
            self.assertAlmostEqual(simulate(0.6, policy, days=30)["logins"], 18.0)

    def test_strict_jackpot_needs_seven_in_a_row(self):
        # Within 7 days, strict jackpot requires all 7 logins: p^7.
        r = simulate(0.8, "strict", days=7)
        self.assertAlmostEqual(r["p_reach_jackpot"], 0.8 ** 7)

    def test_policy_ordering_on_generosity(self):
        s, g, c = (simulate(0.5, pol) for pol in POLICIES)
        self.assertLess(s["currency"], g["currency"])
        self.assertLess(g["currency"], c["currency"])
        self.assertLess(s["p_reach_jackpot"], g["p_reach_jackpot"])
        self.assertLess(g["p_reach_jackpot"], c["p_reach_jackpot"])

    def test_streak_bonus_raises_logins_only_for_streak_policies(self):
        base = simulate(0.5, "strict")["logins"]
        self.assertGreater(simulate(0.5, "strict", streak_bonus=0.1)["logins"], base)
        self.assertAlmostEqual(simulate(0.5, "cumulative", streak_bonus=0.1)["logins"],
                               simulate(0.5, "cumulative")["logins"])

    def test_compare_blends_by_share(self):
        rows = compare({"a": (1.0, 0.7)}, days=10)
        single = simulate(0.7, "grace", days=10)
        grace = next(r for r in rows if r["policy"] == "grace")
        self.assertAlmostEqual(grace["currency"], single["currency"])

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            simulate(0.5, "weekly")
        with self.assertRaises(ValueError):
            simulate(1.5, "strict")


if __name__ == "__main__":
    unittest.main()
