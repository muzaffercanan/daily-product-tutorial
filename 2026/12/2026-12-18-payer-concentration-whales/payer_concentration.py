"""Payer concentration: how dependent is a game's revenue on its whales?

Given per-payer spend for a period (e.g. last 30 days), compute:
  * spend-percentile segments (minnow / dolphin / whale)
  * revenue share of the top X% of payers
  * Gini coefficient of spend (0 = everyone spends equally, 1 = one payer pays all)
  * "whale shock": revenue at risk if the top-N payers churn

Standard library only. Run: python3 payer_concentration.py
"""
import random
from typing import Dict, List, Sequence


def top_share(spend: Sequence[float], top_fraction: float) -> float:
    """Share of total revenue from the top `top_fraction` of payers (0..1)."""
    if not 0 < top_fraction <= 1:
        raise ValueError("top_fraction must be in (0, 1]")
    ordered = sorted(spend, reverse=True)
    total = sum(ordered)
    if total == 0:
        return 0.0
    k = max(1, round(len(ordered) * top_fraction))  # at least one payer
    return sum(ordered[:k]) / total


def gini(spend: Sequence[float]) -> float:
    """Gini coefficient via the sorted-rank formula.

    G = (2 * sum(i * x_i)) / (n * sum(x)) - (n + 1) / n,  i = 1..n, x ascending
    """
    xs = sorted(spend)
    n, total = len(xs), sum(xs)
    if n == 0 or total == 0:
        return 0.0
    weighted = sum(i * x for i, x in enumerate(xs, start=1))
    return 2 * weighted / (n * total) - (n + 1) / n


def segment(spend: Sequence[float], whale_pct: float = 0.10,
            dolphin_pct: float = 0.30) -> Dict[str, Dict[str, float]]:
    """Split payers by spend rank: top whale_pct = whales, next dolphin_pct =
    dolphins, the rest = minnows. Returns count, revenue, share, ARPPU and the
    minimum spend (entry threshold) per segment."""
    ordered = sorted(spend, reverse=True)
    n, total = len(ordered), sum(ordered)
    n_whale = max(1, round(n * whale_pct))
    n_dolphin = round(n * dolphin_pct)
    cuts = {
        "whale": ordered[:n_whale],
        "dolphin": ordered[n_whale:n_whale + n_dolphin],
        "minnow": ordered[n_whale + n_dolphin:],
    }
    out = {}
    for name, xs in cuts.items():
        rev = sum(xs)
        out[name] = {
            "payers": len(xs),
            "revenue": rev,
            "share": rev / total if total else 0.0,
            "arppu": rev / len(xs) if xs else 0.0,
            "min_spend": min(xs) if xs else 0.0,
        }
    return out


def whale_shock(spend: Sequence[float], n_churn: int) -> float:
    """Fraction of revenue lost if the `n_churn` biggest payers stop paying."""
    ordered = sorted(spend, reverse=True)
    total = sum(ordered)
    return sum(ordered[:n_churn]) / total if total else 0.0


def simulate_spend(n_payers: int, alpha: float, min_spend: float = 0.99,
                   cap: float = 5000.0, seed: int = 7) -> List[float]:
    """Pareto-distributed 30-day spend. Lower alpha = fatter tail (more whale-y).
    Capped to mimic store/limit policies."""
    rng = random.Random(seed)
    return [min(cap, round(min_spend * rng.paretovariate(alpha), 2))
            for _ in range(n_payers)]


def report(name: str, spend: Sequence[float]) -> None:
    print(f"\n== {name}: {len(spend)} payers, revenue ${sum(spend):,.0f} ==")
    print(f"Gini {gini(spend):.2f} | top 1% share {top_share(spend, 0.01):.0%}"
          f" | top 10% share {top_share(spend, 0.10):.0%}")
    for seg, s in segment(spend).items():
        print(f"  {seg:<8} {s['payers']:>5} payers  {s['share']:>5.0%} of rev"
              f"  ARPPU ${s['arppu']:>8.2f}  entry >= ${s['min_spend']:.2f}")
    print(f"  Lose top 10 payers -> -{whale_shock(spend, 10):.1%} revenue")


if __name__ == "__main__":
    # Match-3 style: broad, shallow spend. Mid-core 4X style: fat whale tail.
    report("Casual match-3 (alpha=1.6)", simulate_spend(5000, alpha=1.6))
    report("Mid-core 4X (alpha=1.1)", simulate_spend(5000, alpha=1.1))
