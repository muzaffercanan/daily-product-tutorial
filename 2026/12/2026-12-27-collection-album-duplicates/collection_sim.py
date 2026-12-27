"""Card-collection album math: how many card drops does a set take to finish,
and how much does a duplicate-exchange ("trade 5 dupes for any missing card")
shorten the tail?

Standard library only. Run:  python3 collection_sim.py
"""
import math
import random
from statistics import mean


def expected_draws_uniform(n):
    """Expected drops to own all n equally likely cards: n * H_n."""
    return n * sum(1.0 / i for i in range(1, n + 1))


def prob_complete_uniform(n, t):
    """P(all n equally likely cards seen within t drops), by inclusion-exclusion:
    sum_k (-1)^k C(n,k) (1 - k/n)^t."""
    return sum((-1) ** k * math.comb(n, k) * (1 - k / n) ** t for k in range(n + 1))


def draws_for_quantile_uniform(n, q):
    """Smallest t with P(complete by t) >= q (e.g. q=0.9 -> the 'P90 player')."""
    t = n
    while prob_complete_uniform(n, t) < q:
        t += 1
    return t


def simulate_one(weights, rng, exchange_cost=None):
    """Open single-card drops until the set is complete.

    weights: relative drop weight per card (rarer card = smaller weight).
    exchange_cost: if set, every duplicate gives 1 star and `exchange_cost`
    stars buy the rarest missing card. Returns number of drops opened.
    """
    n = len(weights)
    owned = [False] * n
    missing, stars, drops = n, 0, 0
    cards = list(range(n))
    while missing:
        card = rng.choices(cards, weights)[0]
        drops += 1
        if owned[card]:
            stars += 1
        else:
            owned[card] = True
            missing -= 1
        # Spend stars on the rarest missing card whenever we can afford one.
        while exchange_cost and missing and stars >= exchange_cost:
            rarest = min((w, i) for i, w in enumerate(weights) if not owned[i])[1]
            owned[rarest] = True
            missing -= 1
            stars -= exchange_cost
    return drops


def summarize(weights, exchange_cost=None, runs=4000, seed=7):
    """Mean / P50 / P90 drops to finish the set over `runs` simulated players."""
    rng = random.Random(seed)
    res = sorted(simulate_one(weights, rng, exchange_cost) for _ in range(runs))
    return {"mean": mean(res), "p50": res[runs // 2], "p90": res[int(runs * 0.9)]}


def main():
    # 1) Uniform album: where do the drops go?
    n = 50
    e = expected_draws_uniform(n)
    print(f"Uniform set of {n}: expected drops {e:.1f}, "
          f"duplicates {1 - n / e:.0%}, P90 player needs "
          f"{draws_for_quantile_uniform(n, 0.9)} drops")
    print(f"  the LAST card alone costs {n} drops on average "
          f"({n / e:.0%} of the whole journey)\n")

    # 2) Illustrative rarity-weighted set: 6 common, 2 rare, 1 epic.
    weights = [10] * 6 + [4] * 2 + [1]
    print("Rarity-weighted set (6 common w=10, 2 rare w=4, 1 epic w=1), illustrative")
    print(f"{'exchange':>12} {'mean':>7} {'P50':>5} {'P90':>5}")
    for cost in (None, 10, 5, 3):
        s = summarize(weights, cost)
        label = "none" if cost is None else f"{cost} dupes"
        print(f"{label:>12} {s['mean']:7.1f} {s['p50']:5d} {s['p90']:5d}")


if __name__ == "__main__":
    main()
