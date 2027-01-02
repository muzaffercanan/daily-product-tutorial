"""Consumable IAP refunds: consumption reporting, currency clawback and net revenue.

Models what a game server does around an App Store refund of a gem pack:
  1. CONSUMPTION_REQUEST arrives -> build a ConsumptionRequest body (only with consent).
  2. REFUND arrives with revocationPercentage -> claw back that share of the gems.
  3. Roll up gross vs. net revenue and the value of gems players kept after a refund.

Percentages use Apple's "milliunits" format: 100% == 100000.
All prices, balances and refund cases in the demo are illustrative.
"""

MILLI_FULL = 100_000  # 100% in milliunits


def to_milliunits(share):
    """Convert a 0..1 share to an integer milliunit percentage (3 decimals of %)."""
    if not 0 <= share <= 1:
        raise ValueError("share must be between 0 and 1")
    return round(share * MILLI_FULL)


def consumed_share(granted, balance):
    """Share of a purchase already spent.

    Design choice (not a platform rule): assume the player's current balance comes
    from this purchase first, so consumed = granted - min(granted, balance).
    This is the most player-friendly reading, which keeps reports defensible.
    """
    if granted <= 0:
        raise ValueError("granted must be positive")
    unspent = min(granted, max(0, balance))
    return (granted - unspent) / granted


def build_consumption_request(granted, balance, consented, delivered=True,
                              delivery_status="DELIVERED", refund_preference=None,
                              sample_content_provided=False):
    """Return a ConsumptionRequest-like dict, or None when we must not respond.

    Apple: without customer consent, don't respond; if not delivered, the
    consumption percentage must be 0; GRANT_PRORATED needs 0 < pct < 100000.
    """
    if not consented:
        return None
    pct = to_milliunits(consumed_share(granted, balance)) if delivered else 0
    if not delivered and delivery_status == "DELIVERED":
        raise ValueError("pass the real non-delivered status when delivered=False")
    body = {
        "customerConsented": True,
        "deliveryStatus": delivery_status,
        "consumptionPercentage": pct,
        "sampleContentProvided": sample_content_provided,
    }
    if refund_preference == "GRANT_PRORATED" and not 0 < pct < MILLI_FULL:
        refund_preference = None  # invalid combination: let Apple decide instead
    if refund_preference:
        body["refundPreference"] = refund_preference
    return body


def clawback(balance, granted, revocation_milli, allow_negative=False):
    """Remove refunded gems from a wallet.

    Returns (new_balance, recovered_gems, unrecovered_gems).
    With allow_negative the wallet goes into debt that future income repays;
    otherwise we stop at zero and the rest is lost value.
    """
    owed = round(granted * revocation_milli / MILLI_FULL)
    if allow_negative:
        return balance - owed, owed, 0
    recovered = min(owed, max(0, balance))
    return balance - recovered, recovered, owed - recovered


def refund_report(purchases, allow_negative=False):
    """Summarise a list of purchases.

    Each purchase: dict(price, gems, refunded_milli, balance_at_refund).
    refunded_milli is 0 for purchases that were not refunded.
    """
    gross = refunded = leaked_value = 0.0
    refunds = 0
    for p in purchases:
        gross += p["price"]
        if p["refunded_milli"] == 0:
            continue
        refunds += 1
        refunded += p["price"] * p["refunded_milli"] / MILLI_FULL
        _, _, lost = clawback(p["balance_at_refund"], p["gems"],
                              p["refunded_milli"], allow_negative)
        leaked_value += lost * p["price"] / p["gems"]  # gems kept for free, in $
    return {
        "gross": round(gross, 2),
        "refunded": round(refunded, 2),
        "net": round(gross - refunded, 2),
        "refund_rate_txn": refunds / len(purchases) if purchases else 0.0,
        "refund_rate_rev": refunded / gross if gross else 0.0,
        "leaked_gem_value": round(leaked_value, 2),
    }


def demo():
    # Illustrative month: 20 sales of a $19.99 / 2,000-gem pack, 3 refunded.
    base = [{"price": 19.99, "gems": 2000, "refunded_milli": 0,
             "balance_at_refund": 0} for _ in range(17)]
    refunds = [
        {"price": 19.99, "gems": 2000, "refunded_milli": 100_000, "balance_at_refund": 2000},  # unspent
        {"price": 19.99, "gems": 2000, "refunded_milli": 100_000, "balance_at_refund": 150},   # spent, then refunded
        {"price": 19.99, "gems": 2000, "refunded_milli": 40_000, "balance_at_refund": 300},    # prorated 40%
    ]
    month = base + refunds
    print("ConsumptionRequest for a player holding 150 of 2,000 gems:")
    print(" ", build_consumption_request(2000, 150, consented=True))
    for neg in (False, True):
        r = refund_report(month, allow_negative=neg)
        label = "negative balance allowed" if neg else "floor at zero"
        print(f"\nPolicy: {label}")
        for k, v in r.items():
            print(f"  {k:18s} {v:.3f}" if isinstance(v, float) else f"  {k:18s} {v}")


if __name__ == "__main__":
    demo()
