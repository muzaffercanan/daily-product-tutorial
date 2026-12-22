import unittest
from speedup_pricing import skip_cost, check_curve, gem_price_usd, skip_report, MINUTE, HOUR, DAY

ANCHORS = [(MINUTE, 1), (HOUR, 20), (DAY, 260), (7 * DAY, 1000)]
PROBES = [m * MINUTE for m in (1, 5, 15, 30, 60, 180, 480, 1440, 4320, 10080)]


class TestSkipCost(unittest.TestCase):
    def test_anchor_points_hit_exactly(self):
        for s, g in ANCHORS:
            self.assertEqual(skip_cost(s, ANCHORS), g)

    def test_zero_and_floor(self):
        self.assertEqual(skip_cost(0, ANCHORS), 0)
        self.assertEqual(skip_cost(5, ANCHORS), 1)  # 5 s still costs the floor

    def test_interpolation_between_anchors(self):
        c = skip_cost(8 * HOUR, ANCHORS)
        self.assertTrue(20 < c < 260)

    def test_extrapolates_past_last_anchor(self):
        self.assertGreater(skip_cost(14 * DAY, ANCHORS), 1000)


class TestCurveChecks(unittest.TestCase):
    def test_good_curve_passes(self):
        self.assertEqual(check_curve(ANCHORS, PROBES), [])

    def test_convex_segment_is_flagged(self):
        bad = [(MINUTE, 1), (HOUR, 20), (DAY, 120), (3 * DAY, 900)]
        problems = check_curve(bad, PROBES[:-1])
        self.assertTrue(any("gems/min rises" in p for p in problems))

    def test_splitting_never_cheaper(self):
        # Concave curve: one 24h skip <= two 12h skips.
        self.assertLessEqual(skip_cost(DAY, ANCHORS), 2 * skip_cost(12 * HOUR, ANCHORS))


class TestReport(unittest.TestCase):
    def test_usd_and_days(self):
        usd = gem_price_usd(5.0, 500)
        self.assertAlmostEqual(usd, 0.01)
        (label, gems, cost, days), = skip_report(ANCHORS, [("1 day", DAY)], usd, 26)
        self.assertEqual(gems, 260)
        self.assertAlmostEqual(cost, 2.60)
        self.assertAlmostEqual(days, 10.0)


if __name__ == "__main__":
    unittest.main()
