"""Rewarded-ad cap sizing with IAP cannibalization (ad/IAP hybrid model).

Every extra rewarded-ad view per day earns ad revenue, but it also hands out
free value (boosters, soft currency) that some players would otherwise have
bought. This script finds the daily rewarded-view cap that maximises *net*
ARPDAU = IAP ARPDAU + ad ARPDAU, not just ad revenue.

All inputs are illustrative; plug in your own numbers from an A/B test.
"""
from dataclasses import dataclass


@dataclass
class HybridParams:
    iap_arpdau: float          # baseline IAP revenue per DAU with no rewarded ads ($)
    watcher_share: float       # share of DAU who watch >= 1 rewarded ad (0..1)
    base_ecpm: float           # eCPM of the 1st view of the day ($ per 1000 views)
    ecpm_decay: float          # each later view earns ecpm * decay (waterfall gets thinner)
    fill_rate: float           # share of ad requests that actually get an ad (0..1)
    usage_decay: float         # share of watchers who still watch view k+1 given they watched k
    cannibal_per_view: float   # IAP ARPDAU lost (relative) per average daily view, e.g. 0.02 = 2%


def expected_views_per_watcher(cap: int, usage_decay: float) -> float:
    """Average views/day of a watcher under a cap: 1 + d + d^2 + ... (cap terms)."""
    return sum(usage_decay ** k for k in range(cap))


def ad_arpdau(cap: int, p: HybridParams) -> float:
    """Ad revenue per DAU: sum over slots of reach(k) * fill * eCPM(k) / 1000."""
    revenue_per_watcher = 0.0
    for k in range(cap):
        reach = p.usage_decay ** k              # fraction of watchers reaching view k+1
        ecpm = p.base_ecpm * p.ecpm_decay ** k  # later slots monetise worse
        revenue_per_watcher += reach * p.fill_rate * ecpm / 1000
    return p.watcher_share * revenue_per_watcher


def iap_arpdau(cap: int, p: HybridParams) -> float:
    """IAP ARPDAU after cannibalisation; loss grows with avg views per DAU, floored at 0."""
    views_per_dau = p.watcher_share * expected_views_per_watcher(cap, p.usage_decay)
    return p.iap_arpdau * max(0.0, 1 - p.cannibal_per_view * views_per_dau)


def net_arpdau(cap: int, p: HybridParams) -> float:
    return iap_arpdau(cap, p) + ad_arpdau(cap, p)


def best_cap(p: HybridParams, max_cap: int = 20) -> int:
    """Cap (0..max_cap) with the highest net ARPDAU. 0 means 'no rewarded ads'."""
    return max(range(max_cap + 1), key=lambda c: net_arpdau(c, p))


def breakeven_cannibalization(cap: int, p: HybridParams) -> float:
    """Relative IAP drop at which this cap's ad revenue is fully eaten (net lift = 0)."""
    if p.iap_arpdau == 0:
        return float("inf")
    return ad_arpdau(cap, p) / p.iap_arpdau


def report(p: HybridParams, caps=(0, 1, 3, 5, 8, 12)) -> str:
    rows = [f"{'cap':>4} {'views/DAU':>10} {'ad':>8} {'iap':>8} {'net':>8} {'lift':>7}"]
    base = net_arpdau(0, p)
    for c in caps:
        views = p.watcher_share * expected_views_per_watcher(c, p.usage_decay)
        net = net_arpdau(c, p)
        rows.append(f"{c:>4} {views:>10.2f} {ad_arpdau(c, p):>8.4f} "
                    f"{iap_arpdau(c, p):>8.4f} {net:>8.4f} {(net / base - 1):>+7.1%}")
    return "\n".join(rows)


if __name__ == "__main__":
    # A casual match-3: modest IAP, lots of non-payers happy to watch for boosters.
    match3 = HybridParams(iap_arpdau=0.060, watcher_share=0.45, base_ecpm=18.0,
                          ecpm_decay=0.85, fill_rate=0.95, usage_decay=0.75,
                          cannibal_per_view=0.03)
    print("Casual match-3 (net ARPDAU in $):")
    print(report(match3))
    print(f"best cap = {best_cap(match3)}, "
          f"break-even IAP drop at cap 5 = {breakeven_cannibalization(5, match3):.1%}\n")

    # A mid-core RPG: big IAP base, rewarded videos hand out the same currency payers buy.
    midcore = HybridParams(iap_arpdau=0.250, watcher_share=0.35, base_ecpm=22.0,
                           ecpm_decay=0.85, fill_rate=0.95, usage_decay=0.75,
                           cannibal_per_view=0.06)
    print("Mid-core RPG (net ARPDAU in $):")
    print(report(midcore))
    print(f"best cap = {best_cap(midcore)}, "
          f"break-even IAP drop at cap 5 = {breakeven_cannibalization(5, midcore):.1%}")
