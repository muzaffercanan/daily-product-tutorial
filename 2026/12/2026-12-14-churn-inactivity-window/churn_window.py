"""Pick the inactivity window that defines a "churned" player.

For each candidate window k (days without a session), we measure how many
players who reached k idle days still came back within a follow-up horizon H.
That return rate is the "false churn" rate: players you'd label churned (and
maybe pay to win back) who would have returned on their own.

Standard library only. Run: python3 churn_window.py
"""
import random

def idle_gaps(active_days, obs_end):
    """Split one player's activity into idle gaps.

    active_days: sorted, unique day indices with at least one session.
    obs_end: last observed day index (inclusive).
    Returns (completed_gaps, trailing_gap): completed gaps are idle runs that
    ended with a return; the trailing gap is still open at obs_end (censored).
    """
    completed = [b - a - 1 for a, b in zip(active_days, active_days[1:]) if b - a > 1]
    trailing = obs_end - active_days[-1]
    return completed, trailing

def return_rate_after_idle(players, obs_end, k, horizon):
    """P(return within `horizon` days | player has been idle k days).

    A completed gap g >= k returns within the horizon iff g < k + horizon.
    A censored trailing gap t >= k is a known non-return only if t >= k + horizon;
    if shorter, we can't tell yet, so it is excluded (no survivorship bias).
    Returns (rate, n_episodes). rate is None if no episodes qualify.
    """
    returned = not_returned = 0
    for days in players:
        completed, trailing = idle_gaps(days, obs_end)
        for g in completed:
            if g >= k:
                if g < k + horizon:
                    returned += 1
                else:
                    not_returned += 1
        if trailing >= k + horizon:
            not_returned += 1
    n = returned + not_returned
    return (returned / n if n else None), n

def pick_window(players, obs_end, horizon=14, max_false_churn=0.10, candidates=range(1, 31)):
    """Smallest k whose false-churn rate is <= max_false_churn.

    Returns (chosen_k or None, table) where table rows are (k, rate, n).
    """
    table = []
    chosen = None
    for k in candidates:
        rate, n = return_rate_after_idle(players, obs_end, k, horizon)
        table.append((k, rate, n))
        if chosen is None and rate is not None and rate <= max_false_churn:
            chosen = k
    return chosen, table

def simulate_players(n=3000, days=90, seed=7):
    """Synthetic casual-game cohort: each player's daily play probability
    decays with idle time, so long absences become 'sticky' (true churn)."""
    rng = random.Random(seed)
    players = []
    for _ in range(n):
        engagement = rng.betavariate(2, 3)        # base daily play prob
        decay = rng.uniform(0.70, 0.92)            # how fast interest fades when idle
        active, idle = [0], 0                      # everyone installs on day 0
        for day in range(1, days):
            p = engagement * (decay ** idle)
            if rng.random() < p:
                active.append(day)
                idle = 0
            else:
                idle += 1
        players.append(active)
    return players, days - 1

if __name__ == "__main__":
    players, obs_end = simulate_players()
    horizon, target = 14, 0.10
    k, table = pick_window(players, obs_end, horizon, target)
    print(f"{len(players)} players, {obs_end + 1} days, horizon={horizon}d, target false-churn<={target:.0%}")
    print(f"{'idle k':>6} | {'return rate':>11} | {'episodes':>8}")
    for kk, rate, n in table[:21]:
        mark = "  <- churn window" if kk == k else ""
        shown = f"{rate:.1%}" if rate is not None else "n/a"
        print(f"{kk:>6} | {shown:>11} | {n:>8}{mark}")
    print(f"\nDefine churn as {k} consecutive idle days." if k else "\nNo window met the target.")
