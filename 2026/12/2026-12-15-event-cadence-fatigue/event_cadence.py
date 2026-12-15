"""Event cadence: fit event-fatigue recovery and pick the gap between events.

Model: participation in an event depends on how many rest days preceded it.
    p(gap) = p_max * (1 - exp(-gap / tau))
p_max = participation after a long rest; tau = recovery time constant (days).

Over a planning horizon, back-to-back events run more often but each one
draws fewer participants. We pick the gap that maximizes incremental
event revenue per day, after subtracting the cost of event days that
cannibalize regular (non-event) spend.
"""
import math


def recovery(gap, p_max, tau):
    """Expected participation rate after `gap` rest days."""
    return p_max * (1.0 - math.exp(-gap / tau))


def fit_recovery(gaps, rates, taus=None):
    """Least-squares fit of (p_max, tau) to observed (gap, participation).

    For a fixed tau the model is linear in p_max, so p_max has a closed form:
        p_max = sum(x*y) / sum(x*x),  with x = 1 - exp(-gap/tau)
    We grid-search tau and keep the lowest squared error.
    """
    if len(gaps) != len(rates) or len(gaps) < 2:
        raise ValueError("need at least two (gap, rate) observations")
    if any(g <= 0 for g in gaps):
        raise ValueError("gaps must be positive")
    taus = taus or [t / 10 for t in range(5, 301)]  # 0.5 .. 30.0 days
    best = None
    for tau in taus:
        xs = [1.0 - math.exp(-g / tau) for g in gaps]
        p_max = sum(x * y for x, y in zip(xs, rates)) / sum(x * x for x in xs)
        sse = sum((p_max * x - y) ** 2 for x, y in zip(xs, rates))
        if best is None or sse < best[2]:
            best = (p_max, tau, sse)
    return best[0], best[1]


def revenue_per_day(gap, event_len, p_max, tau, dau, arppu_event,
                    cannibal_per_event_day=0.0):
    """Incremental event revenue per calendar day for a repeating cycle.

    cycle = event_len + gap days. Each event earns
        dau * p(gap) * arppu_event
    minus cannibalized baseline revenue on each event day.
    """
    cycle = event_len + gap
    per_event = dau * recovery(gap, p_max, tau) * arppu_event
    per_event -= cannibal_per_event_day * event_len
    return per_event / cycle


def best_gap(event_len, p_max, tau, dau, arppu_event,
             cannibal_per_event_day=0.0, max_gap=21):
    """Return (gap, revenue_per_day) for every gap and the optimum."""
    table = [(g, revenue_per_day(g, event_len, p_max, tau, dau, arppu_event,
                                 cannibal_per_event_day))
             for g in range(1, max_gap + 1)]
    return max(table, key=lambda row: row[1]), table


if __name__ == "__main__":
    # Historical events of a mid-core game: rest days before event -> share
    # of DAU that reached the first milestone.
    gaps = [1, 2, 3, 4, 5, 7, 10, 14]
    rates = [0.12, 0.20, 0.26, 0.30, 0.33, 0.36, 0.38, 0.39]
    p_max, tau = fit_recovery(gaps, rates)
    print(f"fitted p_max={p_max:.3f}  tau={tau:.1f} days")

    (g, rpd), table = best_gap(event_len=3, p_max=p_max, tau=tau, dau=200_000,
                               arppu_event=0.45, cannibal_per_event_day=2_500)
    print(f"{'gap':>4} {'particip.':>10} {'cycle':>6} {'$/day':>9}")
    for gap, value in table[:14]:
        mark = "  <- best" if gap == g else ""
        print(f"{gap:>4} {recovery(gap, p_max, tau):>10.1%} "
              f"{3 + gap:>6} {value:>9,.0f}{mark}")
    print(f"\nBest gap: {g} rest days ({3 + g}-day cycle), ${rpd:,.0f}/day")
