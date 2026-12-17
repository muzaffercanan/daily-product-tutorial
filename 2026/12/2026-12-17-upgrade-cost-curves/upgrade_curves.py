"""Upgrade cost curves: does a cost curve keep pace with player income?

Idle / builder games price upgrade N with a cost curve and pay the player an
income that also grows with N. What the player *feels* is neither number but
their ratio: the wait (or grind) time to afford the next upgrade.

    wait(L) = cost(L) / income(L)

This module compares curve shapes and solves for the geometric growth rate
that hits a target total time-to-max. Standard library only.
"""
import math


def polynomial_cost(base, power):
    """cost(L) = base * L**power  (L starts at 1)."""
    return lambda level: base * level ** power


def geometric_cost(base, growth):
    """cost(L) = base * growth**(L-1)  -- the classic idle-game curve."""
    return lambda level: base * growth ** (level - 1)


def linear_income(base, per_level):
    """Income per hour after reaching level L (e.g. a generator's output)."""
    return lambda level: base + per_level * (level - 1)


def geometric_income(base, growth):
    """Income that compounds per level (multiplicative upgrades)."""
    return lambda level: base * growth ** (level - 1)


def wait_times(cost_fn, income_fn, max_level):
    """Hours to afford each upgrade L -> L+1 for L in 1..max_level-1.

    Assumes the player saves all income at their current level.
    """
    if max_level < 2:
        raise ValueError("max_level must be >= 2")
    waits = []
    for level in range(1, max_level):
        income = income_fn(level)
        if income <= 0:
            raise ValueError("income must be positive")
        waits.append(cost_fn(level + 1) / income)
    return waits


def pacing_report(waits):
    """Summarise a wait curve: total, first/last wait and growth per level.

    `stretch` = last wait / first wait. ~1 means flat pacing; >>1 means the
    curve outruns income and the late game becomes a wall.
    """
    total = sum(waits)
    stretch = waits[-1] / waits[0]
    per_level = stretch ** (1 / (len(waits) - 1)) if len(waits) > 1 else 1.0
    return {
        "total_hours": total,
        "first_wait_h": waits[0],
        "last_wait_h": waits[-1],
        "stretch": stretch,
        "wait_growth_per_level": per_level,
    }


def solve_growth_for_target(base_cost, income_fn, max_level, target_hours,
                            lo=1.0001, hi=3.0, tol=1e-9):
    """Bisection: geometric growth rate g so total time-to-max == target."""
    def total(g):
        return sum(wait_times(geometric_cost(base_cost, g), income_fn,
                              max_level))

    if not total(lo) <= target_hours <= total(hi):
        raise ValueError("target not reachable within [lo, hi]")
    for _ in range(200):
        mid = (lo + hi) / 2
        if total(mid) < target_hours:
            lo = mid
        else:
            hi = mid
        if hi - lo < tol:
            break
    return (lo + hi) / 2


def first_level_over(waits, threshold_hours):
    """First upgrade (1-based 'from' level) whose wait exceeds the threshold.

    Useful to locate the 'wall' where a session no longer buys one upgrade.
    """
    for i, w in enumerate(waits, start=1):
        if w > threshold_hours:
            return i
    return None


def _fmt(name, rep, wall):
    return (f"{name:<26}{rep['total_hours']:>9.1f}{rep['first_wait_h']:>8.2f}"
            f"{rep['last_wait_h']:>9.1f}{rep['stretch']:>9.1f}"
            f"{wall if wall else '-':>7}")


if __name__ == "__main__":
    MAX = 50  # every design below costs ~100 coins for the first upgrade
    income = linear_income(base=100, per_level=20)   # coins/hour
    designs = {
        "poly L^2 (base 25)": polynomial_cost(25, 2),
        "poly L^3 (base 12.5)": polynomial_cost(12.5, 3),
        "geo x1.15 (base 87)": geometric_cost(87, 1.15),
    }
    print(f"{'curve':<26}{'total_h':>9}{'first':>8}{'last':>9}"
          f"{'stretch':>9}{'wall@':>7}")
    for name, cost in designs.items():
        w = wait_times(cost, income, MAX)
        print(_fmt(name, pacing_report(w), first_level_over(w, 4.0)))

    g = solve_growth_for_target(87, income, MAX, target_hours=24 * 14)
    w = wait_times(geometric_cost(87, g), income, MAX)
    print(_fmt(f"geo x{g:.4f} (14 days)", pacing_report(w),
               first_level_over(w, 4.0)))

    # Matched growth: compounding income keeps the wait flat.
    w = wait_times(geometric_cost(100, 1.15), geometric_income(100, 1.15), MAX)
    print(_fmt("geo x1.15 / income x1.15", pacing_report(w),
               first_level_over(w, 4.0)))
