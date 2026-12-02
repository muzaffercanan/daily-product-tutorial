import unittest

from economy_flow import (Flow, inflation_day, project_wallet, report,
                          sink_needed, sink_source_ratio)

SRC = [Flow("quests", 1000)]
SNK = [Flow("upgrades", 800)]


class TestEconomyFlow(unittest.TestCase):
    def test_ratio(self):
        self.assertAlmostEqual(sink_source_ratio(SRC, SNK), 0.8)

    def test_ratio_rejects_zero_sources(self):
        with self.assertRaises(ValueError):
            sink_source_ratio([], SNK)

    def test_wallet_grows_by_net_flow(self):
        self.assertEqual(project_wallet(SRC, SNK, 3), [200, 400, 600])

    def test_wallet_never_negative(self):
        hist = project_wallet(SRC, [Flow("big", 1500)], 5)
        self.assertTrue(all(b == 0 for b in hist))

    def test_price_growth_slows_inflation(self):
        flat = project_wallet(SRC, SNK, 30)
        rising = project_wallet(SRC, SNK, 30, price_growth=0.01)
        self.assertLess(rising[-1], flat[-1])

    def test_inflation_day(self):
        self.assertEqual(inflation_day([100, 300, 600], 250), 2)
        self.assertIsNone(inflation_day([100, 200], 250))

    def test_sink_needed(self):
        self.assertAlmostEqual(sink_needed(SRC, SNK, 0.95), 150)
        self.assertEqual(sink_needed(SRC, SNK, 0.5), 0.0)

    def test_report_with_extra_sink_never_inflates(self):
        r = report(SRC, SNK, 60, 5000, sink_scale=1.25)  # spend == earn
        self.assertEqual(r["final_balance"], 0)
        self.assertIsNone(r["inflation_day"])
        self.assertAlmostEqual(r["ratio"], 1.0)

    def test_report_realized_ratio(self):
        r = report(SRC, SNK, 10, 5000)
        self.assertAlmostEqual(r["ratio"], 0.8)


if __name__ == "__main__":
    unittest.main()
