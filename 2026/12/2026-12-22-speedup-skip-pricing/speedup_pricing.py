"""Speed-up (timer skip) pricing: gems-for-time curve and sanity checks.

The curve is defined by a few anchor points (duration -> gem cost) and
interpolated in log-log space, which gives a smooth, concave price curve:
long skips cost more gems in total but fewer gems per minute.

All numbers in __main__ are illustrative, not taken from any real game.
"""
import math

MINUTE, HOUR, DAY = 60, 3600, 86400


def skip_cost(seconds, anchors):
    """Gem cost to skip `seconds` of remaining timer.

    anchors: list of (seconds, gems), sorted by seconds, gems > 0.
    Below the first anchor the floor price applies (0 for a zero timer);
    above the last anchor the last segment's slope is extrapolated.
    Result is rounded up so a skip is never free.
    """
    if seconds <= 0:
        return 0
    if seconds <= anchors[0][0]:
        return anchors[0][1]
    # Pick the segment that contains `seconds` (or the last one).
    for (t0, g0), (t1, g1) in zip(anchors, anchors[1:]):
        if seconds <= t1:
            break
    slope = (math.log(g1) - math.log(g0)) / (math.log(t1) - math.log(t0))
    gems = g0 * (seconds / t0) ** slope
    return math.ceil(gems - 1e-9)


def check_curve(anchors, probes):
    """Return a list of human-readable problems with the curve.

    1. Total cost must never fall as time rises (monotonic).
    2. Gems per minute must not rise with duration (bulk discount):
       otherwise players get a better deal splitting a long skip
       into several short ones.
    """
    problems = []
    prev_cost, prev_rate = 0, float("inf")
    for s in probes:
        cost = skip_cost(s, anchors)
        rate = cost / (s / MINUTE)
        if cost < prev_cost:
            problems.append(f"cost drops at {s}s ({prev_cost} -> {cost})")
        if rate > prev_rate * 1.001:
            problems.append(f"gems/min rises at {s}s ({prev_rate:.3f} -> {rate:.3f})")
        prev_cost, prev_rate = cost, rate
    return problems


def gem_price_usd(bundle_usd, bundle_gems):
    """Real-money value of one gem, based on the bundle a player buys."""
    return bundle_usd / bundle_gems


def skip_report(anchors, durations, usd_per_gem, free_gems_per_day):
    """Rows of (label, gems, usd, days_of_free_income) for each duration."""
    rows = []
    for label, s in durations:
        gems = skip_cost(s, anchors)
        rows.append((label, gems, gems * usd_per_gem, gems / free_gems_per_day))
    return rows


if __name__ == "__main__":
    # Illustrative anchor table for a mid-core base builder.
    anchors = [(1 * MINUTE, 1), (1 * HOUR, 20), (1 * DAY, 260), (7 * DAY, 1000)]
    probes = [m * MINUTE for m in (1, 5, 15, 30, 60, 180, 480, 1440, 4320, 10080)]
    issues = check_curve(anchors, probes)
    print("Curve check:", "OK" if not issues else issues)

    # Illustrative store: $4.99 buys 500 gems; F2P players earn 30 gems/day.
    usd_per_gem = gem_price_usd(4.99, 500)
    durations = [("5 min", 5 * MINUTE), ("1 hour", HOUR), ("8 hours", 8 * HOUR),
                 ("1 day", DAY), ("3 days", 3 * DAY), ("7 days", 7 * DAY)]
    print(f"{'skip':>8} {'gems':>6} {'USD':>7} {'gems/min':>9} {'F2P days':>9}")
    for (label, gems, usd, days), (_, s) in zip(
            skip_report(anchors, durations, usd_per_gem, 30), durations):
        print(f"{label:>8} {gems:>6} {usd:>7.2f} {gems / (s / 60):>9.3f} {days:>9.1f}")

    # A badly tuned table: the 1-day anchor is too cheap relative to 3 days.
    bad = [(MINUTE, 1), (HOUR, 20), (DAY, 120), (3 * DAY, 900)]
    print("Bad curve check:", check_curve(bad, probes[:-1]))
