import unittest
from collections import OrderedDict

from growth_accounting import growth_accounting, simulate


class GrowthAccountingTest(unittest.TestCase):
    def setUp(self):
        # u1 stays, u2 churns in M1 and returns in M2, u3 churns, u4/u5 are new
        self.activity = OrderedDict([
            ("M0", {"u1", "u2", "u3"}),
            ("M1", {"u1", "u4"}),
            ("M2", {"u1", "u2", "u4", "u5"}),
        ])

    def test_states(self):
        m1, m2 = growth_accounting(self.activity)
        self.assertEqual((m1["new"], m1["retained"], m1["resurrected"],
                          m1["churned"]), (1, 1, 0, 2))
        self.assertEqual((m2["new"], m2["retained"], m2["resurrected"],
                          m2["churned"]), (1, 2, 1, 0))

    def test_quick_ratio_and_retention(self):
        m1, m2 = growth_accounting(self.activity)
        self.assertEqual(m1["quick_ratio"], 0.5)      # (1+0)/2
        self.assertIsNone(m2["quick_ratio"])          # no churn
        self.assertEqual(m1["gross_retention"], round(1 / 3, 3))
        self.assertEqual(m2["resurrected_share_of_inflow"], 0.5)

    def test_net_change_matches_active_delta(self):
        rows = growth_accounting(simulate(6, 2000, 500, 0.7, 0.1))
        prev_active = 2000
        for r in rows:
            self.assertEqual(r["net_change"], r["active"] - prev_active)
            prev_active = r["active"]

    def test_quick_ratio_above_one_iff_growing(self):
        for r in growth_accounting(simulate(6, 2000, 900, 0.6, 0.05)):
            if r["quick_ratio"] is not None:
                self.assertEqual(r["quick_ratio"] > 1, r["net_change"] > 0)


if __name__ == "__main__":
    unittest.main()
