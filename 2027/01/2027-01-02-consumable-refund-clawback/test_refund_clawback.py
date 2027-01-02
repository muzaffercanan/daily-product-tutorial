import unittest

from refund_clawback import (build_consumption_request, clawback, consumed_share,
                             refund_report, to_milliunits)


class TestRefundClawback(unittest.TestCase):
    def test_milliunits_match_apple_examples(self):
        self.assertEqual(to_milliunits(0.67932), 67932)
        self.assertEqual(to_milliunits(0.4), 40000)
        self.assertEqual(to_milliunits(1), 100000)

    def test_consumed_share(self):
        self.assertEqual(consumed_share(2000, 2000), 0.0)
        self.assertEqual(consumed_share(2000, 5000), 0.0)   # older gems cover it
        self.assertEqual(consumed_share(2000, 500), 0.75)
        self.assertEqual(consumed_share(2000, -10), 1.0)

    def test_no_consent_no_response(self):
        self.assertIsNone(build_consumption_request(2000, 0, consented=False))

    def test_undelivered_forces_zero(self):
        body = build_consumption_request(2000, 0, consented=True, delivered=False,
                                         delivery_status="NOT_DELIVERED_EXAMPLE")
        self.assertEqual(body["consumptionPercentage"], 0)
        with self.assertRaises(ValueError):
            build_consumption_request(2000, 0, consented=True, delivered=False)

    def test_prorated_dropped_when_invalid(self):
        full_spent = build_consumption_request(2000, 0, True, refund_preference="GRANT_PRORATED")
        self.assertNotIn("refundPreference", full_spent)
        half = build_consumption_request(2000, 1000, True, refund_preference="GRANT_PRORATED")
        self.assertEqual(half["refundPreference"], "GRANT_PRORATED")
        self.assertEqual(half["consumptionPercentage"], 50000)

    def test_clawback_policies(self):
        self.assertEqual(clawback(150, 2000, 100000), (0, 150, 1850))
        self.assertEqual(clawback(150, 2000, 100000, allow_negative=True), (-1850, 2000, 0))
        self.assertEqual(clawback(300, 2000, 40000), (0, 300, 500))

    def test_report(self):
        p = [{"price": 10.0, "gems": 1000, "refunded_milli": 0, "balance_at_refund": 0},
             {"price": 10.0, "gems": 1000, "refunded_milli": 100000, "balance_at_refund": 400}]
        r = refund_report(p)
        self.assertEqual((r["gross"], r["refunded"], r["net"]), (20.0, 10.0, 10.0))
        self.assertEqual(r["refund_rate_txn"], 0.5)
        self.assertEqual(r["leaked_gem_value"], 6.0)
        self.assertEqual(refund_report(p, allow_negative=True)["leaked_gem_value"], 0.0)
        self.assertEqual(refund_report([])["refund_rate_rev"], 0.0)


if __name__ == "__main__":
    unittest.main()
