import unittest

from prompt_timing import active_share, compare, contextual, launch, soft

CURVE = {0: 1.0, 1: 0.40, 3: 0.30, 7: 0.20, 30: 0.05}


class PromptTimingTest(unittest.TestCase):
    def test_interpolation(self):
        self.assertAlmostEqual(active_share(CURVE, 2), 0.35)
        self.assertAlmostEqual(active_share(CURVE, 90), 0.05)

    def test_launch_asks_everyone(self):
        r = launch(CURVE, 0.5)
        self.assertAlmostEqual(r.asked, 1.0)
        self.assertAlmostEqual(r.granted, 0.5)
        self.assertAlmostEqual(r.lapsed_reach, 0.5 * 0.95)

    def test_contextual_only_reaches_survivors(self):
        r = contextual(CURVE, 3, 0.8)
        self.assertAlmostEqual(r.granted, 0.24)
        self.assertAlmostEqual(r.lapsed_reach, 0.24 * (1 - 0.05 / 0.30))

    def test_higher_grant_rate_can_lose_to_launch(self):
        # 80% of 30% survivors < 50% of everyone: timing beats grant rate.
        self.assertGreater(launch(CURVE, 0.5).granted,
                           contextual(CURVE, 3, 0.8).granted)

    def test_soft_reask(self):
        r = soft(CURVE, 1, 3, soft_yes=0.5, grant_after_yes=1.0)
        # day1: 0.4*0.5=0.2 ; re-ask: 0.2 * (0.3/0.4) * 0.5 = 0.075
        self.assertAlmostEqual(r.granted, 0.275)
        with self.assertRaises(ValueError):
            soft(CURVE, 3, 3, 0.5, 0.9)

    def test_compare_orders_by_granted(self):
        rows = compare([contextual(CURVE, 3, 0.8), launch(CURVE, 0.5)])
        self.assertEqual(rows[0].name, "launch")


if __name__ == "__main__":
    unittest.main()
