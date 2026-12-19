"""Daily login calendar design: strict streak vs. grace day vs. cumulative.

Exact dynamic programming over a Markov chain (no randomness):
each day a player logs in with probability p (plus an optional
"streak bonus" while they hold an unbroken streak, modelling loss
aversion). On login they claim the reward at their calendar position.
On a miss the calendar behaves according to the policy:

  strict     -> position resets to day 1
  grace      -> first miss per cycle is forgiven (position kept);
                a second miss in the same cycle resets
  cumulative -> position is simply kept (no reset, no pressure)

After the final (jackpot) day is claimed the cycle restarts at day 1.
"""

CALENDAR = [50, 50, 100, 100, 150, 150, 1000]  # soft currency, day 7 = jackpot
POLICIES = ("strict", "grace", "cumulative")


def simulate(p, policy, days=28, calendar=CALENDAR, streak_bonus=0.0):
    """Return dict with expected logins, currency paid and jackpot stats.

    State = (position in calendar, grace_used). We propagate the full
    probability distribution day by day, so results are exact.
    """
    if policy not in POLICIES:
        raise ValueError(f"unknown policy {policy!r}")
    if not 0.0 <= p <= 1.0:
        raise ValueError("p must be in [0, 1]")
    n = len(calendar)
    jackpot = calendar[-1]
    # dist[(pos, grace_used, jackpot_claimed_yet)] = probability
    dist = {(0, False, False): 1.0}
    exp_logins = exp_currency = exp_jackpots = 0.0

    for _ in range(days):
        new = {}

        def add(state, prob):
            new[state] = new.get(state, 0.0) + prob

        for (pos, grace_used, got_jp), prob in dist.items():
            # Loss aversion only applies when there is a streak to lose.
            at_risk = pos > 0 and policy != "cumulative"
            q = min(1.0, p + (streak_bonus if at_risk else 0.0))

            # --- login: claim reward, advance ---
            reward = calendar[pos]
            exp_logins += prob * q
            exp_currency += prob * q * reward
            if pos == n - 1:  # jackpot claimed -> new cycle, grace refills
                exp_jackpots += prob * q
                add((0, False, True), prob * q)
            else:
                add((pos + 1, grace_used, got_jp), prob * q)

            # --- miss: apply the policy ---
            miss = prob * (1.0 - q)
            if policy == "cumulative":
                add((pos, grace_used, got_jp), miss)
            elif policy == "grace" and not grace_used:
                add((pos, True, got_jp), miss)
            else:
                add((0, False, got_jp), miss)
        dist = new

    reached = sum(pr for (_, _, got), pr in dist.items() if got)
    return {
        "policy": policy,
        "logins": exp_logins,
        "currency": exp_currency,
        "currency_per_login": exp_currency / exp_logins if exp_logins else 0.0,
        "jackpots": exp_jackpots,
        "jackpot_share_of_cost": exp_jackpots * jackpot / exp_currency if exp_currency else 0.0,
        "p_reach_jackpot": reached,
    }


def compare(segments, days=28, streak_bonus=0.0):
    """Compare policies across player segments: {name: (share, p)}."""
    rows = []
    for policy in POLICIES:
        tot = {"logins": 0.0, "currency": 0.0, "p_reach_jackpot": 0.0}
        for share, p in segments.values():
            r = simulate(p, policy, days, streak_bonus=streak_bonus)
            for key in tot:
                tot[key] += share * r[key]
        tot["policy"] = policy
        rows.append(tot)
    return rows


if __name__ == "__main__":
    # Casual match-3 player base, segmented by daily login probability.
    segments = {"core": (0.25, 0.90), "regular": (0.45, 0.65), "casual": (0.30, 0.35)}
    print("Per-segment, 28 days, no streak bonus")
    print(f"{'segment':<8} {'policy':<11} {'logins':>6} {'coins':>7} {'coins/login':>11} {'P(jackpot)':>10}")
    for name, (_, p) in segments.items():
        for policy in POLICIES:
            r = simulate(p, policy)
            print(f"{name:<8} {policy:<11} {r['logins']:6.1f} {r['currency']:7.0f} "
                  f"{r['currency_per_login']:11.1f} {r['p_reach_jackpot']:10.1%}")
    for bonus in (0.0, 0.05):
        print(f"\nBlended player base, streak_bonus={bonus:+.2f}")
        for row in compare(segments, streak_bonus=bonus):
            print(f"  {row['policy']:<11} logins={row['logins']:5.2f}  coins={row['currency']:6.0f}  "
                  f"P(jackpot)={row['p_reach_jackpot']:.1%}")
