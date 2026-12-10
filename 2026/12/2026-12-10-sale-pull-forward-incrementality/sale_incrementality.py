"""Limited-time sale incrementality: uplift during the event vs. pull-forward after it.

Builds a day-of-week baseline from pre-event revenue, then compares the event
window and the post-event window against that baseline.  Standard library only.
"""
from statistics import mean


def weekday_baseline(pre_revenue, pre_start_weekday=0):
    """Average revenue per weekday (0=Mon..6=Sun) from the pre-event period.

    pre_revenue: list of daily revenue values, oldest first.
    pre_start_weekday: weekday of pre_revenue[0].
    """
    if len(pre_revenue) < 7:
        raise ValueError("need at least 7 pre-event days to cover every weekday")
    buckets = {d: [] for d in range(7)}
    for i, rev in enumerate(pre_revenue):
        buckets[(pre_start_weekday + i) % 7].append(rev)
    return {d: mean(vals) for d, vals in buckets.items()}


def expected(baseline, start_weekday, days):
    """Counterfactual revenue for `days` consecutive days starting on start_weekday."""
    return [baseline[(start_weekday + i) % 7] for i in range(days)]


def analyze_sale(pre, event, post, pre_start_weekday=0):
    """Return uplift, post-event dip, net incremental revenue and pull-forward ratio.

    The three windows must be contiguous: pre -> event -> post.
    pull_forward_ratio = post-event dip / gross event uplift
      0.0  -> fully incremental, 1.0 -> the sale only shifted spend in time.
    """
    base = weekday_baseline(pre, pre_start_weekday)
    event_start = (pre_start_weekday + len(pre)) % 7
    post_start = (event_start + len(event)) % 7

    event_exp = sum(expected(base, event_start, len(event)))
    post_exp = sum(expected(base, post_start, len(post)))

    gross_uplift = sum(event) - event_exp
    post_dip = post_exp - sum(post)  # positive = spend was missing after the sale
    net = gross_uplift - post_dip
    ratio = post_dip / gross_uplift if gross_uplift > 0 else float("nan")
    return {
        "event_expected": round(event_exp, 2),
        "gross_uplift": round(gross_uplift, 2),
        "post_dip": round(post_dip, 2),
        "net_incremental": round(net, 2),
        "pull_forward_ratio": round(ratio, 3),
        "net_lift_pct": round(100 * net / (event_exp + post_exp), 1),
    }


if __name__ == "__main__":
    # Match-3 game, Mon-start. 14 pre days, 3-day gem sale (Mon-Wed), 7 post days.
    pre = [10_000, 9_500, 9_600, 9_800, 11_000, 13_500, 13_000] * 2
    event = [21_000, 19_000, 18_500]  # Mon-Wed with 50% bonus gems
    post = [8_200, 9_300, 12_500, 12_800, 10_000, 9_500, 9_600]  # Thu-Wed: dip, then recovery
    result = analyze_sale(pre, event, post, pre_start_weekday=0)
    for k, v in result.items():
        print(f"{k:>20}: {v:,}")
    verdict = "mostly incremental" if result["pull_forward_ratio"] < 0.3 else "heavy pull-forward"
    print(f"{'verdict':>20}: {verdict}")
