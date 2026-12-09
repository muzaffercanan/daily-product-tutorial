"""Push notification frequency: incremental sessions vs. opt-out cost.

Two pieces a retention PM needs:
1. holdout_lift(): the *incremental* return rate a push causes, measured
   against a no-push holdout group (with a 95% confidence interval).
2. simulate(): what that lift is worth over a horizon once you account for
   diminishing returns per extra push and players who opt out (or uninstall)
   because of notification fatigue. The opted-in audience is an asset;
   every push spends a little of it.
"""
from dataclasses import dataclass
from math import sqrt

Z95 = 1.959964


def holdout_lift(treat_returned, treat_n, hold_returned, hold_n):
    """Return (lift, lo, hi) as absolute rates: treatment minus holdout.

    Uses a normal approximation for the difference of two proportions.
    """
    if min(treat_n, hold_n) <= 0:
        raise ValueError("group sizes must be positive")
    p_t = treat_returned / treat_n
    p_h = hold_returned / hold_n
    lift = p_t - p_h
    se = sqrt(p_t * (1 - p_t) / treat_n + p_h * (1 - p_h) / hold_n)
    return lift, lift - Z95 * se, lift + Z95 * se


@dataclass
class PushModel:
    first_push_lift: float   # incremental return prob. from the 1st push of a day
    decay: float             # each extra push same day is worth `decay` x the previous
    base_optout: float       # opt-out prob. per push when sending 1/day
    fatigue: float           # opt-out per push grows by this factor per extra daily push

    def daily_lift(self, k):
        """Incremental return prob. per reachable player when sending k pushes/day.

        Geometric series: r1 * (1 + d + d^2 + ... + d^(k-1)), capped at 1.
        """
        if k == 0:
            return 0.0
        d = self.decay
        total = self.first_push_lift * (k if d == 1 else (1 - d ** k) / (1 - d))
        return min(total, 1.0)

    def optout_per_push(self, k):
        """Opt-out hazard per push; more frequent pushes annoy more per push."""
        return min(self.base_optout * (1 + self.fatigue * (k - 1)), 1.0)

    def daily_retained_reach(self, k):
        """Share of the opted-in audience still reachable after one day."""
        if k == 0:
            return 1.0
        return (1 - self.optout_per_push(k)) ** k


def simulate(model, audience, k, days):
    """Return (incremental_sessions, final_reachable) after `days` at k pushes/day."""
    reach = float(audience)
    sessions = 0.0
    for _ in range(days):
        sessions += reach * model.daily_lift(k)
        reach *= model.daily_retained_reach(k)
    return sessions, reach


def best_frequency(model, audience, days, max_k=6):
    """Pick k (pushes/day) maximising incremental sessions over the horizon."""
    results = {k: simulate(model, audience, k, days) for k in range(max_k + 1)}
    best = max(results, key=lambda k: results[k][0])
    return best, results


def main():
    # Holdout readout from a 14-day test on lapsed (3+ days inactive) idle-game players.
    lift, lo, hi = holdout_lift(treat_returned=4_620, treat_n=60_000,
                                hold_returned=3_540, hold_n=60_000)
    print(f"Measured lift of 1 push/day: {lift:.2%}  (95% CI {lo:.2%} .. {hi:.2%})\n")

    model = PushModel(first_push_lift=lift, decay=0.55,
                      base_optout=0.004, fatigue=0.6)
    audience = 200_000
    for horizon in (7, 90):
        best, results = best_frequency(model, audience, days=horizon)
        print(f"Horizon {horizon} days, {audience:,} opted-in lapsed players")
        print(" k/day  daily lift  opt-out/push  incr. sessions  reach left")
        for k, (sess, reach) in results.items():
            mark = "  <- best" if k == best else ""
            print(f"  {k:>3}   {model.daily_lift(k):>8.2%}   "
                  f"{(model.optout_per_push(k) if k else 0):>10.2%}   "
                  f"{sess:>13,.0f}   {reach / audience:>9.1%}{mark}")
        print()


if __name__ == "__main__":
    main()
