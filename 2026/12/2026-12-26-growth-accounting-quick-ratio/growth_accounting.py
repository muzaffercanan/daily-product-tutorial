"""Growth accounting for a mobile game's active users.

Splits each period's actives into new / retained / resurrected and
counts churned users, then derives the quick ratio and the share of
growth that comes from each source. Standard library only.
"""
from collections import OrderedDict


def growth_accounting(activity):
    """activity: OrderedDict period -> set(user_ids active in that period).

    Periods must be in chronological order. The first period is used only
    as the baseline (everyone in it is 'new'). Returns a list of dicts,
    one per period after the first.
    """
    periods = list(activity.keys())
    seen = set()          # everyone active in any earlier period
    rows = []
    prev = set()
    for i, p in enumerate(periods):
        cur = activity[p]
        new = cur - seen                 # first-ever active period
        retained = cur & prev            # active now and last period
        resurrected = (cur - prev) & seen  # back after a gap, not new
        churned = prev - cur             # active last period, gone now
        if i > 0:
            # Identities from the Social Capital / Hsu SQL:
            #   active(t)   = retained + new + resurrected
            #   active(t-1) = retained + churned
            assert len(cur) == len(retained) + len(new) + len(resurrected)
            assert len(prev) == len(retained) + len(churned)
            rows.append(_row(p, cur, prev, new, retained, resurrected, churned))
        seen |= cur
        prev = cur
    return rows


def _row(period, cur, prev, new, retained, resurrected, churned):
    n, r, s, c = len(new), len(retained), len(resurrected), len(churned)
    gained = n + s
    return {
        "period": period,
        "active": len(cur),
        "new": n,
        "retained": r,
        "resurrected": s,
        "churned": c,
        "net_change": gained - c,
        # (new + resurrected) / churned; None when nobody churned
        "quick_ratio": round(gained / c, 2) if c else None,
        # share of last period's actives still here
        "gross_retention": round(r / len(prev), 3) if prev else None,
        # how much of the inflow is reactivation rather than new installs
        "resurrected_share_of_inflow": round(s / gained, 3) if gained else None,
    }


def simulate(months, start_users, new_per_month, keep_rate, return_rate, seed=7):
    """Toy model (illustrative): each month a fixed number of installs
    arrive, active users stay with prob keep_rate, and lapsed users come
    back with prob return_rate. Deterministic for a given seed."""
    import random
    rng = random.Random(seed)
    next_id = 0
    active = set()
    for _ in range(start_users):
        active.add(next_id)
        next_id += 1
    lapsed = set()
    activity = OrderedDict([("M0", set(active))])
    for m in range(1, months + 1):
        stay = {u for u in active if rng.random() < keep_rate}
        back = {u for u in lapsed if rng.random() < return_rate}
        fresh = set(range(next_id, next_id + new_per_month))
        next_id += new_per_month
        lapsed = (lapsed - back) | (active - stay)
        active = stay | back | fresh
        activity["M%d" % m] = set(active)
    return activity


def print_table(title, rows):
    print("\n" + title)
    hdr = "%-4s %7s %6s %8s %6s %7s %6s %5s %6s"
    print(hdr % ("per", "active", "new", "retained", "resur", "churned",
                 "net", "QR", "GRR"))
    for x in rows:
        print(hdr % (x["period"], x["active"], x["new"], x["retained"],
                     x["resurrected"], x["churned"], x["net_change"],
                     x["quick_ratio"], x["gross_retention"]))


if __name__ == "__main__":
    # Two illustrative games with similar MAU today but different health.
    ua_heavy = simulate(6, 10000, new_per_month=4500, keep_rate=0.55,
                        return_rate=0.05)
    sticky = simulate(6, 10000, new_per_month=1500, keep_rate=0.85,
                      return_rate=0.08)
    print_table("Game A: UA-fuelled (illustrative)", growth_accounting(ua_heavy))
    print_table("Game B: sticky core (illustrative)", growth_accounting(sticky))
