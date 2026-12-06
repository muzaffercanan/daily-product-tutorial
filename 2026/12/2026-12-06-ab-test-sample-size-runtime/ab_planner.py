"""A/B test planner for retention / conversion experiments in a mobile game.

Answers the three questions a PM must settle *before* launching a test:
  1. How many players per arm do I need to detect a given lift?   (sample_size_per_arm)
  2. How many calendar days will that take with my install volume? (runtime_days)
  3. If I only have N days, what is the smallest lift I can see?   (mde_for_n)

Standard library only (statistics.NormalDist for z-scores).
"""
import math
from statistics import NormalDist

_Z = NormalDist()


def sample_size_per_arm(p_base, lift_abs, alpha=0.05, power=0.80):
    """Players per arm for a two-sided two-proportion z-test.

    p_base   -- control rate (e.g. D7 retention 0.18)
    lift_abs -- absolute minimum detectable effect (e.g. 0.01 = +1 pp)
    """
    p1, p2 = p_base, p_base + lift_abs
    if not (0 < p1 < 1 and 0 < p2 < 1) or lift_abs == 0:
        raise ValueError("rates must be in (0, 1) and lift non-zero")
    z_a = _Z.inv_cdf(1 - alpha / 2)
    z_b = _Z.inv_cdf(power)
    p_bar = (p1 + p2) / 2
    num = (z_a * math.sqrt(2 * p_bar * (1 - p_bar))
           + z_b * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2
    return math.ceil(num / lift_abs ** 2)


def power_at_n(p_base, lift_abs, n_per_arm, alpha=0.05):
    """Inverse check: probability of a significant result with n players per arm."""
    p1, p2 = p_base, p_base + lift_abs
    p_bar = (p1 + p2) / 2
    z_a = _Z.inv_cdf(1 - alpha / 2)
    se0 = math.sqrt(2 * p_bar * (1 - p_bar) / n_per_arm)          # SE under H0
    se1 = math.sqrt((p1 * (1 - p1) + p2 * (1 - p2)) / n_per_arm)  # SE under H1
    return _Z.cdf((abs(lift_abs) - z_a * se0) / se1)


def runtime_days(n_per_arm, daily_installs, traffic_share=1.0, arms=2,
                 metric_window=7, round_to_weeks=True):
    """Calendar days from launch until the last enrolled cohort's metric matures.

    Enrollment ends once each arm has n_per_arm new players; a D7 metric then
    needs another `metric_window` days before the final cohort can be read.
    Enrollment is rounded up to whole weeks so weekday/weekend mix is balanced.
    """
    per_arm_per_day = daily_installs * traffic_share / arms
    enroll = math.ceil(n_per_arm / per_arm_per_day)
    if round_to_weeks:
        enroll = 7 * math.ceil(enroll / 7)
    return {"enroll_days": enroll, "total_days": enroll + metric_window}


def mde_for_n(p_base, n_per_arm, alpha=0.05, power=0.80):
    """Smallest absolute lift detectable with n players per arm (bisection)."""
    lo, hi = 1e-6, 1 - p_base - 1e-6
    for _ in range(100):
        mid = (lo + hi) / 2
        if power_at_n(p_base, mid, n_per_arm, alpha) >= power:
            hi = mid
        else:
            lo = mid
    return hi


def main():
    # Mid-core RPG: 6,000 organic installs/day, D7 retention 18%.
    base, installs = 0.18, 6000
    print("Test: new hero-unlock pacing vs control, metric = D7 retention")
    print(f"{'MDE':>8} {'rel':>6} {'n/arm':>9} {'enroll':>7} {'total':>6}")
    for lift in (0.02, 0.01, 0.005):
        n = sample_size_per_arm(base, lift)
        rt = runtime_days(n, installs, traffic_share=0.5)
        print(f"{lift*100:>6.1f}pp {lift/base:>6.1%} {n:>9,} "
              f"{rt['enroll_days']:>6}d {rt['total_days']:>5}d")
    # Flip the question: we only have a two-week enrollment window.
    n_2w = int(14 * installs * 0.5 / 2)
    print(f"\n14-day window -> {n_2w:,}/arm -> MDE = "
          f"{mde_for_n(base, n_2w)*100:.2f}pp")


if __name__ == "__main__":
    main()
