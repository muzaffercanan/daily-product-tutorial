"""Leaderboard tournament brackets: random vs. matched grouping and group size.

A weekly tournament splits players into brackets of `size`; the top `k` of each
bracket earn the prize. We simulate many event weeks and measure, per player,
how often they finish in the prize zone. Two questions for the LiveOps PM:
  * Who ever wins? (share of players with a "real shot", reward concentration)
  * What does it cost? (prizes paid per participant = k / size)
Standard library only; deterministic via a seeded RNG.
"""
import math
import random


def make_players(n, seed=7, sigma=0.9):
    """Return each player's underlying strength (log-normal: few grinders, many casuals)."""
    rng = random.Random(seed)
    return [rng.lognormvariate(0.0, sigma) for _ in range(n)]


def form_brackets(strengths, size, mode, rng):
    """Group player indices into brackets of `size` (the last one may be smaller).

    mode='random'  -> shuffle everyone (classic open leaderboard groups)
    mode='matched' -> sort by strength so similar players compete together
    """
    idx = list(range(len(strengths)))
    if mode == "random":
        rng.shuffle(idx)
    elif mode == "matched":
        idx.sort(key=lambda i: strengths[i])
    else:
        raise ValueError(f"unknown mode: {mode}")
    return [idx[i:i + size] for i in range(0, len(idx), size)]


def simulate(strengths, size, k, mode, weeks=200, noise=0.5, est_noise=0.4, seed=1):
    """Return per-player probability of finishing top-k in their bracket.

    Weekly score = strength * lognormal(0, noise): the noise term is the
    'any given week' luck (sessions, boosters, level RNG).
    Matching never sees true strength, only a noisy estimate (e.g. last
    event's score): estimate = strength * lognormal(0, est_noise).
    """
    if not 0 < k <= size:
        raise ValueError("need 0 < k <= size")
    rng = random.Random(seed)
    estimate = [x * rng.lognormvariate(0.0, est_noise) for x in strengths]
    wins = [0] * len(strengths)
    for _ in range(weeks):
        for bracket in form_brackets(estimate, size, mode, rng):
            scores = {i: strengths[i] * rng.lognormvariate(0.0, noise) for i in bracket}
            # small trailing brackets still pay proportionally fewer prizes
            prizes = max(1, round(k * len(bracket) / size))
            for i in sorted(bracket, key=scores.get, reverse=True)[:prizes]:
                wins[i] += 1
    return [w / weeks for w in wins]


def summarize(win_prob, strengths, shot_threshold=0.10):
    """Key LiveOps numbers from per-player win probabilities."""
    n = len(win_prob)
    order = sorted(range(n), key=lambda i: strengths[i])  # weakest -> strongest
    q = n // 4
    quartile = [sum(win_prob[i] for i in order[j * q:(j + 1) * q]) / q for j in range(4)]
    total = sum(win_prob)
    top10 = sorted(win_prob, reverse=True)[: max(1, n // 10)]
    return {
        "prizes_per_player": total / n,                       # cost per participant per week
        "real_shot_share": sum(p >= shot_threshold for p in win_prob) / n,
        "never_win_share": sum(p == 0 for p in win_prob) / n,
        "top10_reward_share": sum(top10) / total if total else 0.0,
        "win_by_quartile": quartile,                          # Q1 = weakest players
    }


def report(n_players=2000, configs=((50, 3), (20, 3), (50, 5)), weeks=200):
    strengths = make_players(n_players)
    print(f"{n_players} players, {weeks} simulated weeks\n")
    print(f"{'size':>4} {'k':>2} {'mode':>8} {'cost/pl':>8} {'shot>=10%':>10} "
          f"{'never':>6} {'top10%':>7}   win% by strength quartile (Q1..Q4)")
    for size, k in configs:
        for mode in ("random", "matched"):
            s = summarize(simulate(strengths, size, k, mode, weeks=weeks), strengths)
            quart = " ".join(f"{100 * x:5.1f}" for x in s["win_by_quartile"])
            print(f"{size:>4} {k:>2} {mode:>8} {s['prizes_per_player']:8.3f} "
                  f"{100 * s['real_shot_share']:9.1f}% {100 * s['never_win_share']:5.1f}% "
                  f"{100 * s['top10_reward_share']:6.1f}%   {quart}")


if __name__ == "__main__":
    report()
