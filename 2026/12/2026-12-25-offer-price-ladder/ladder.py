"""Personalized offer price ladder vs. a fixed-price offer.

Each player has a hidden willingness to pay (WTP, in USD per offer).
Every "offer slot" (e.g. one per LiveOps event) the game shows ONE pack
at one price point. Policies:

  fixed  - everyone always sees the same price point.
  ladder - start at `start` rung; after a purchase step UP one rung,
           after `down_after` consecutive declines step DOWN one rung.

All inputs are illustrative assumptions, not benchmarks.
"""
import math
import random

# Common store price points (USD). Illustrative ladder.
RUNGS = [0.99, 1.99, 4.99, 9.99, 19.99, 49.99, 99.99]


def buy_probability(price, wtp, softness=0.35):
    """Logistic purchase probability: ~50% when price == wtp.

    `softness` widens the curve in log-price space; smaller = sharper.
    """
    z = (math.log(price) - math.log(wtp)) / softness
    return 1.0 / (1.0 + math.exp(z))


def make_players(n, seed=7, payer_share=0.08, median_wtp=3.0, sigma=1.1):
    """Return a list of WTP values; non-payers get WTP 0 (never buy)."""
    rng = random.Random(seed)
    return [rng.lognormvariate(math.log(median_wtp), sigma)
            if rng.random() < payer_share else 0.0 for _ in range(n)]


def run_player(wtp, slots, rng, policy, start=1, down_after=2, fixed=2):
    """Simulate one player's offer slots. Returns (revenue, purchases)."""
    rung = fixed if policy == "fixed" else start
    declines = revenue = purchases = 0
    for _ in range(slots):
        price = RUNGS[rung]
        if wtp > 0 and rng.random() < buy_probability(price, wtp):
            revenue += price
            purchases += 1
            declines = 0
            if policy == "ladder":
                rung = min(rung + 1, len(RUNGS) - 1)
        else:
            declines += 1
            if policy == "ladder" and declines >= down_after:
                rung = max(rung - 1, 0)
                declines = 0
    return revenue, purchases


def simulate(players, slots=20, policy="ladder", seed=11, **kw):
    """Aggregate KPIs over all players for one policy."""
    rng = random.Random(seed)
    total_rev = buyers = purchases = 0
    for wtp in players:
        rev, n = run_player(wtp, slots, rng, policy, **kw)
        total_rev += rev
        purchases += n
        buyers += n > 0
    n = len(players)
    return {
        "policy": policy,
        "rev_per_player": total_rev / n,
        "payer_conversion": buyers / n,
        "purchases_per_buyer": purchases / buyers if buyers else 0.0,
        "avg_price": total_rev / purchases if purchases else 0.0,
    }


def main():
    players = make_players(20000)
    rows = [simulate(players, policy="fixed", fixed=i) for i in (0, 2, 3)]
    for start, down in ((0, 2), (1, 2), (1, 1), (2, 3)):
        r = simulate(players, policy="ladder", start=start, down_after=down)
        r["policy"] = f"ladder s={RUNGS[start]} d={down}"
        rows.append(r)
    rows[0]["policy"], rows[1]["policy"], rows[2]["policy"] = (
        "fixed $0.99", "fixed $4.99", "fixed $9.99")
    print(f"{'policy':<22}{'rev/player':>11}{'conv':>8}{'buys/buyer':>12}{'avg $':>8}")
    for r in rows:
        print(f"{r['policy']:<22}{r['rev_per_player']:>11.2f}"
              f"{r['payer_conversion']:>8.1%}{r['purchases_per_buyer']:>12.2f}"
              f"{r['avg_price']:>8.2f}")


if __name__ == "__main__":
    main()
