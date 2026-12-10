import math
import unittest

from sale_incrementality import analyze_sale, expected, weekday_baseline

FLAT_WEEK = [100.0] * 7


class TestSaleIncrementality(unittest.TestCase):
    def test_baseline_respects_weekday_offset(self):
        base = weekday_baseline([1, 2, 3, 4, 5, 6, 7], pre_start_weekday=3)
        self.assertEqual(base[3], 1)  # first value lands on Thursday
        self.assertEqual(base[2], 7)
        self.assertEqual(expected(base, 6, 2), [4, 5])

    def test_requires_full_week(self):
        with self.assertRaises(ValueError):
            weekday_baseline([1, 2, 3])

    def test_fully_incremental_sale(self):
        r = analyze_sale(FLAT_WEEK, [200, 200], [100] * 5)
        self.assertEqual(r["gross_uplift"], 200)
        self.assertEqual(r["post_dip"], 0)
        self.assertEqual(r["net_incremental"], 200)
        self.assertEqual(r["pull_forward_ratio"], 0.0)

    def test_pure_pull_forward(self):
        r = analyze_sale(FLAT_WEEK, [150, 150], [50, 50, 100])
        self.assertEqual(r["gross_uplift"], 100)
        self.assertEqual(r["post_dip"], 100)
        self.assertEqual(r["net_incremental"], 0)
        self.assertEqual(r["pull_forward_ratio"], 1.0)

    def test_weekday_seasonality_not_counted_as_uplift(self):
        week = [100, 100, 100, 100, 100, 200, 200]  # weekends are 2x
        # Event lands on Sat-Sun with exactly baseline revenue -> no uplift.
        r = analyze_sale(week + week[:5], [200, 200], [100] * 5)
        self.assertEqual(r["gross_uplift"], 0)
        self.assertTrue(math.isnan(r["pull_forward_ratio"]))


if __name__ == "__main__":
    unittest.main()
