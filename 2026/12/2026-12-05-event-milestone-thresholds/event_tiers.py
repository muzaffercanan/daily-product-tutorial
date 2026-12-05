"""Set LiveOps event milestone thresholds from target completion rates.

Given the points each participant scored in a *previous* run of the event,
choose point thresholds so that roughly a target share of participants
reaches each milestone tier, round them to player-friendly numbers, and
report the realised reach rates and the expected reward payout.
"""
import math
import random
from dataclasses import dataclass


@dataclass
class Tier:
    name: str
    target_reach: float   # share of participants that should reach this tier
    reward_gems: int      # hard-currency reward granted at this tier


def quantile(sorted_vals, q):
    """Linear-interpolated quantile (same as numpy's default) on sorted data."""
    if not sorted_vals:
        raise ValueError("need at least one value")
    pos = q * (len(sorted_vals) - 1)
    lo, hi = math.floor(pos), math.ceil(pos)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (pos - lo)


def nice_round(x, sig=2):
    """Round to `sig` significant figures: 1234 -> 1200, 87 -> 87."""
    if x <= 0:
        return 0
    digits = sig - int(math.floor(math.log10(x))) - 1
    return int(round(x, digits)) if digits < 0 else int(round(x))


def set_thresholds(points, tiers, growth=1.0):
    """Return a list of dicts with threshold, realised reach and payout.

    points : per-participant scores from the last run of the event
    tiers  : Tier list ordered from easiest (highest reach) to hardest
    growth : expected multiplier on scores this run (e.g. 1.1 if a new
             booster or a longer event will make points ~10% easier to get)
    """
    reaches = [t.target_reach for t in tiers]
    if any(not 0 < r < 1 for r in reaches):
        raise ValueError("target_reach must be in (0, 1)")
    if reaches != sorted(reaches, reverse=True) or len(set(reaches)) != len(reaches):
        raise ValueError("tiers must have strictly decreasing target_reach")

    adj = sorted(p * growth for p in points)
    n = len(adj)
    rows, prev = [], 0
    for t in tiers:
        # Reaching the tier means score >= threshold, i.e. the (1 - reach) quantile.
        raw = quantile(adj, 1 - t.target_reach)
        thr = max(nice_round(raw), prev + 1)  # keep tiers strictly increasing
        reached = sum(1 for p in adj if p >= thr)
        rows.append({
            "tier": t.name,
            "threshold": thr,
            "target": t.target_reach,
            "actual": reached / n,
            "gems_per_participant": reached / n * t.reward_gems,
        })
        prev = thr
    return rows


def simulate_points(n, seed=7):
    """Event scores are heavy-tailed: most play casually, a few grind hard."""
    rng = random.Random(seed)
    return [rng.lognormvariate(math.log(800), 1.0) for _ in range(n)]


TIERS = [
    Tier("Bronze", 0.80, 10),
    Tier("Silver", 0.50, 20),
    Tier("Gold", 0.25, 40),
    Tier("Platinum", 0.10, 80),
    Tier("Legend", 0.03, 150),
]

if __name__ == "__main__":
    pts = simulate_points(20_000)
    rows = set_thresholds(pts, TIERS, growth=1.10)
    print(f"{'Tier':<9}{'Points':>8}{'Target':>8}{'Actual':>8}{'Gems/part':>11}")
    for r in rows:
        print(f"{r['tier']:<9}{r['threshold']:>8}{r['target']:>8.0%}"
              f"{r['actual']:>8.1%}{r['gems_per_participant']:>11.1f}")
    total = sum(r["gems_per_participant"] for r in rows)
    print(f"Expected payout: {total:.1f} gems per participant "
          f"({total * len(pts):,.0f} gems for {len(pts):,} participants)")
