"""Hard-currency (gem) pack ladder checker.

Given a ladder of gem packs, report:
  * gems per dollar and effective bonus vs. the smallest pack,
  * monotonic value (each bigger pack must be strictly better per dollar),
  * dominated packs (a combo of other packs that costs <= and gives >= gems),
  * the real-money cost of a sink item bought at each tier,
  * the blended price per gem for an assumed purchase mix.

Standard library only. All numbers in __main__ are illustrative.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Pack:
    name: str
    price_cents: int  # store price in cents, e.g. 499 for $4.99
    gems: int

    @property
    def gems_per_dollar(self) -> float:
        return self.gems / (self.price_cents / 100)


def bonus_vs_base(ladder):
    """Effective bonus % of each pack relative to the first (base) pack's rate."""
    base = ladder[0].gems_per_dollar
    return {p.name: round((p.gems_per_dollar / base - 1) * 100, 1) for p in ladder}


def monotonic_violations(ladder):
    """Pairs (smaller, bigger) where the bigger pack is NOT better per dollar."""
    ordered = sorted(ladder, key=lambda p: p.price_cents)
    return [(a.name, b.name) for a, b in zip(ordered, ordered[1:])
            if b.gems_per_dollar <= a.gems_per_dollar]


def max_gems_within(budget_cents, packs):
    """Unbounded knapsack: most gems buyable with <= budget using `packs`."""
    best = [0] * (budget_cents + 1)
    for c in range(1, budget_cents + 1):
        best[c] = best[c - 1]  # leftover cents are simply unspent
        for p in packs:
            if p.price_cents <= c:
                best[c] = max(best[c], best[c - p.price_cents] + p.gems)
    return best[budget_cents]


def dominated_packs(ladder):
    """Packs a player can beat by buying other packs for the same or less money."""
    out = []
    for p in ladder:
        others = [q for q in ladder if q is not p]
        combo = max_gems_within(p.price_cents, others)
        if combo >= p.gems:
            out.append((p.name, combo))
    return out


def item_cost_by_tier(item_gems, ladder):
    """Dollar value of a sink item (e.g. a 10-pull) priced at each pack's rate."""
    return {p.name: round(item_gems / p.gems_per_dollar, 2) for p in ladder}


def blended_price_per_gem(ladder, unit_share):
    """Average $ per gem given the share of transactions each pack gets.

    unit_share: {pack name: share of purchases}, shares should sum to 1.
    """
    if abs(sum(unit_share.values()) - 1) > 1e-9:
        raise ValueError("shares must sum to 1")
    by_name = {p.name: p for p in ladder}
    dollars = sum(s * by_name[n].price_cents / 100 for n, s in unit_share.items())
    gems = sum(s * by_name[n].gems for n, s in unit_share.items())
    return dollars / gems


def report(ladder, item_gems, unit_share):
    bonus = bonus_vs_base(ladder)
    cost = item_cost_by_tier(item_gems, ladder)
    print(f"{'pack':<10}{'price':>8}{'gems':>7}{'gems/$':>8}{'bonus%':>8}"
          f"{'item $':>8}")
    for p in ladder:
        print(f"{p.name:<10}{p.price_cents / 100:>8.2f}{p.gems:>7}"
              f"{p.gems_per_dollar:>8.1f}{bonus[p.name]:>8.1f}{cost[p.name]:>8.2f}")
    print("monotonic violations:", monotonic_violations(ladder) or "none")
    print("dominated packs:", dominated_packs(ladder) or "none")
    print(f"blended $/gem: {blended_price_per_gem(ladder, unit_share):.5f}")


if __name__ == "__main__":
    # Illustrative ladder: base 100 gems/$ with a rising bonus curve.
    ladder = [
        Pack("tiny", 99, 100),
        Pack("small", 499, 550),
        Pack("medium", 999, 1200),
        Pack("large", 1999, 2600),
        Pack("huge", 4999, 7000),
        Pack("mega", 9999, 15000),
    ]
    mix = {"tiny": 0.30, "small": 0.30, "medium": 0.20,
           "large": 0.10, "huge": 0.06, "mega": 0.04}  # illustrative
    print("== Designed ladder ==")
    report(ladder, item_gems=1600, unit_share=mix)

    # A common mistake: a flat-ish mid tier that two smaller packs beat.
    broken = list(ladder)
    broken[2] = Pack("medium", 999, 1050)
    print("\n== Broken ladder (medium = 1050 gems) ==")
    report(broken, item_gems=1600, unit_share=mix)
