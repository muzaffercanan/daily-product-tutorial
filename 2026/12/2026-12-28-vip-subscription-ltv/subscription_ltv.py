"""VIP subscription LTV: weekly vs monthly plans.

Expected net revenue per new subscriber over a horizon, modelling:
  * a renewal curve: the first renewal is weaker than later ones,
  * involuntary churn (failed payments) and how much a grace period recovers,
  * the store split: 70% of price until the subscriber has one year of paid
    service, 85% afterwards (Apple's standard rule; see README).
All plan inputs in __main__ are illustrative, not benchmarks.
"""
from dataclasses import dataclass

YEAR_DAYS = 365


@dataclass
class Plan:
    name: str
    price: float            # gross price per billing cycle (USD)
    period_days: float      # 7 for weekly, 365/12 for monthly
    first_renewal: float    # P(user chooses to renew at the 1st renewal)
    later_renewal: float    # P(user chooses to renew at every later renewal)
    payment_fail: float = 0.05   # P(a renewal charge fails) (assumption)
    recovery: float = 0.5        # share of failed charges recovered (grace/retry)


def store_share(paid_days_before: float, small_business: bool = False) -> float:
    """Developer share for a cycle, given paid days already accumulated."""
    if small_business or paid_days_before >= YEAR_DAYS:
        return 0.85
    return 0.70


def renewal_survival(plan: Plan, renewal_index: int) -> float:
    """P(subscriber pays renewal #renewal_index, given they paid the previous cycle)."""
    voluntary = plan.first_renewal if renewal_index == 1 else plan.later_renewal
    involuntary_loss = plan.payment_fail * (1 - plan.recovery)
    return voluntary * (1 - involuntary_loss)


def expected_ltv(plan: Plan, horizon_days: float = 2 * YEAR_DAYS,
                 small_business: bool = False) -> dict:
    """Walk billing cycles inside the horizon and sum expected net revenue."""
    alive = 1.0            # P(still paying at this cycle)
    net = gross = paid_cycles = 0.0
    k = 0
    while k * plan.period_days < horizon_days:
        if k > 0:
            alive *= renewal_survival(plan, k)
        paid_before = k * plan.period_days
        share = store_share(paid_before, small_business)
        gross += alive * plan.price
        net += alive * plan.price * share
        paid_cycles += alive
        k += 1
    return {
        "plan": plan.name,
        "gross": round(gross, 2),
        "net": round(net, 2),
        "expected_paid_cycles": round(paid_cycles, 2),
        "alive_at_horizon": round(alive, 4),
        "effective_share": round(net / gross, 4) if gross else 0.0,
    }


def breakeven_later_renewal(plan: Plan, target_net: float,
                            horizon_days: float = 2 * YEAR_DAYS) -> float:
    """Bisection: later-renewal rate the plan needs to reach target_net.
    Returns 1.0 if unreachable even at perfect retention."""
    lo, hi = 0.0, 1.0
    probe = lambda r: expected_ltv(Plan(**{**plan.__dict__, "later_renewal": r}),
                                   horizon_days)["net"]
    if probe(hi) < target_net:
        return 1.0
    for _ in range(50):
        mid = (lo + hi) / 2
        if probe(mid) < target_net:
            lo = mid
        else:
            hi = mid
    return round(hi, 4)


if __name__ == "__main__":
    # Illustrative VIP pass for a mid-core game (not benchmarks).
    weekly = Plan("Weekly VIP $4.99", 4.99, 7, first_renewal=0.70, later_renewal=0.90)
    monthly = Plan("Monthly VIP $14.99", 14.99, YEAR_DAYS / 12,
                   first_renewal=0.55, later_renewal=0.80)
    for p in (weekly, monthly):
        print(expected_ltv(p))
    m_net = expected_ltv(monthly)["net"]
    print(f"Weekly later-renewal needed to match monthly net {m_net}:",
          breakeven_later_renewal(weekly, m_net))
    # Effect of a longer grace period (recovery 50% -> 75%) on the monthly plan.
    better = Plan(**{**monthly.__dict__, "recovery": 0.75})
    print("Monthly with better payment recovery:", expected_ltv(better)["net"])
