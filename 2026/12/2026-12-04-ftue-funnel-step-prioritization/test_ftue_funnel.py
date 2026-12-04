import unittest

from ftue_funnel import Step, analyse, wilson_interval


FUNNEL = [Step("a", 1000, 0.05), Step("b", 800, 0.20), Step("c", 700, 0.30)]


class TestFtueFunnel(unittest.TestCase):
    def test_wilson_contains_point_estimate(self):
        lo, hi = wilson_interval(90, 100)
        self.assertLess(lo, 0.9)
        self.assertGreater(hi, 0.9)
        self.assertEqual(wilson_interval(0, 0), (0.0, 1.0))

    def test_wilson_narrows_with_sample_size(self):
        small = wilson_interval(9, 10)
        large = wilson_interval(900, 1000)
        self.assertLess(large[1] - large[0], small[1] - small[0])

    def test_baseline_d1_matches_direct_count(self):
        # D1 = (200*.05 + 100*.20 + 100*.30 + 600*.50) / 1000 = 0.36
        d1, _ = analyse(FUNNEL, completed=600, d1_completed=0.50)
        self.assertAlmostEqual(d1, 0.36)

    def test_lift_and_ranking(self):
        _, rows = analyse(FUNNEL, completed=600, d1_completed=0.50, recovery=1.0)
        by = {r["step"]: r for r in rows}
        # Passing c -> 0.50. Passing b -> (6/7)*0.5 + (1/7)*0.3. Passing a -> mix of b.
        v_b = 6 / 7 * 0.5 + 1 / 7 * 0.3
        self.assertAlmostEqual(by["c"]["d1_value_if_passed"], 0.50)
        self.assertAlmostEqual(by["b"]["d1_value_if_passed"], v_b)
        self.assertAlmostEqual(by["c"]["d1_lift_pp"], 100 * 100 * (0.5 - 0.3) / 1000)
        self.assertEqual(rows[0]["step"], "a")   # biggest drop * biggest gap
        lifts = [r["d1_lift_pp"] for r in rows]
        self.assertEqual(lifts, sorted(lifts, reverse=True))

    def test_full_recovery_of_everything_reaches_completer_d1(self):
        # Recovering all drop-off at every step (sum of lifts) can't exceed d1_completed.
        d1, rows = analyse(FUNNEL, completed=600, d1_completed=0.50, recovery=1.0)
        self.assertLessEqual(d1 + sum(r["d1_lift_pp"] for r in rows) / 100, 0.50 + 1e-9)

    def test_no_drop_means_no_lift(self):
        _, rows = analyse([Step("x", 500, 0.1)], completed=500, d1_completed=0.4)
        self.assertEqual(rows[0]["lost"], 0)
        self.assertEqual(rows[0]["d1_lift_pp"], 0.0)

    def test_invalid_funnel_rejected(self):
        with self.assertRaises(ValueError):
            analyse([Step("a", 100, 0.1), Step("b", 120, 0.1)], 90, 0.4)
        with self.assertRaises(ValueError):
            analyse([], 10, 0.4)


if __name__ == "__main__":
    unittest.main()
