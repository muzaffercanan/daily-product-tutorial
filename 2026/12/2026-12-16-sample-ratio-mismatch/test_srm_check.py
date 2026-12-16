import math
import unittest

from srm_check import chi2_sf, srm_test


class TestChi2(unittest.TestCase):
    def test_known_critical_values(self):
        # Textbook critical values: chi2(df=1)=3.841 -> p=0.05,
        # chi2(df=2)=5.991 -> p=0.05, chi2(df=1)=10.828 -> p=0.001.
        self.assertAlmostEqual(chi2_sf(3.841, 1), 0.05, places=3)
        self.assertAlmostEqual(chi2_sf(5.991, 2), 0.05, places=3)
        self.assertAlmostEqual(chi2_sf(10.828, 1), 0.001, places=4)

    def test_df1_matches_closed_form(self):
        # For df=1, p = erfc(sqrt(x/2)).
        for x in (0.1, 1.0, 4.0, 20.0):
            self.assertAlmostEqual(chi2_sf(x, 1), math.erfc(math.sqrt(x / 2)), places=10)

    def test_df2_matches_closed_form(self):
        # For df=2, p = exp(-x/2).
        for x in (0.5, 3.0, 15.0):
            self.assertAlmostEqual(chi2_sf(x, 2), math.exp(-x / 2), places=10)


class TestSRM(unittest.TestCase):
    def test_balanced_split_passes(self):
        res = srm_test([50_180, 49_820], [0.5, 0.5])
        self.assertFalse(res["srm"])
        self.assertAlmostEqual(res["chi2"], 1.296, places=3)

    def test_small_relative_gap_at_scale_is_flagged(self):
        res = srm_test([50_000, 48_800], [0.5, 0.5])
        self.assertTrue(res["srm"])
        self.assertLess(res["p_value"], 1e-3)

    def test_unequal_split_and_ratio_normalization(self):
        a = srm_test([80_310, 9_870, 9_820], [80, 10, 10])
        b = srm_test([80_310, 9_870, 9_820], [0.8, 0.1, 0.1])
        self.assertAlmostEqual(a["chi2"], b["chi2"], places=9)
        self.assertFalse(a["srm"])

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            srm_test([100], [1])
        with self.assertRaises(ValueError):
            srm_test([100, 100], [0.5, 0])
        with self.assertRaises(ValueError):
            srm_test([0, 0], [1, 1])


if __name__ == "__main__":
    unittest.main()
