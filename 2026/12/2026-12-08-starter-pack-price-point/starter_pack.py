"""Starter-pack price point picker.

Models first-purchase conversion as a logistic curve in log-price and values each
converted payer as (net first-purchase revenue + incremental follow-on revenue).
Shows why the price that maximises *immediate* revenue is usually higher than the
price that maximises *total* value: a first purchase turns a player into a payer.
"""
from dataclasses import dataclass

# Typical app-store price tiers (USD) a PM can actually pick from.
PRICE_TIERS = (0.99, 1.99, 2.99, 4.99, 6.99, 9.99, 14.99, 19.99)


@dataclass(frozen=True)
class OfferParams:
    max_conversion: float   # share of eligible non-payers who'd buy if the pack were ~free
    p50: float              # price at which conversion falls to half of max_conversion
    steepness: float        # how sharply conversion drops as price rises (>1 = sensitive)
    store_fee: float = 0.30 # platform cut
    follow_on_value: float = 0.0  # net 90-day revenue from a NEW payer after the pack
    anyway_share: float = 0.0     # share of buyers who'd have become payers without the pack


def conversion(price: float, p: OfferParams) -> float:
    """Share of eligible non-payers who buy the pack at `price`."""
    if price <= 0:
        return p.max_conversion
    return p.max_conversion / (1.0 + (price / p.p50) ** p.steepness)


def immediate_revenue(price: float, p: OfferParams) -> float:
    """Net pack revenue per eligible player (what the offer dashboard shows)."""
    return conversion(price, p) * price * (1.0 - p.store_fee)


def total_value(price: float, p: OfferParams) -> float:
    """Pack revenue + incremental follow-on revenue per eligible player.

    Only buyers who would NOT have converted anyway add follow-on value; the
    'anyway' buyers would have spent it regardless.
    """
    incremental_payers = conversion(price, p) * (1.0 - p.anyway_share)
    return immediate_revenue(price, p) + incremental_payers * p.follow_on_value


def best_price(p: OfferParams, objective=total_value, tiers=PRICE_TIERS) -> float:
    """Price tier that maximises the given objective (ties -> lower price)."""
    return max(tiers, key=lambda t: (round(objective(t, p), 9), -t))


def report(p: OfferParams, eligible_players: int, tiers=PRICE_TIERS) -> str:
    """Table of conversion, immediate and total value per tier for a cohort."""
    lines = [f"{'price':>7} {'conv':>7} {'pack rev':>10} {'total val':>10}"]
    for t in tiers:
        lines.append(
            f"${t:>6.2f} {conversion(t, p):>7.2%} "
            f"${immediate_revenue(t, p) * eligible_players:>9,.0f} "
            f"${total_value(t, p) * eligible_players:>9,.0f}"
        )
    lines.append(f"best for pack revenue: ${best_price(p, immediate_revenue, tiers):.2f}")
    lines.append(f"best for total value:  ${best_price(p, total_value, tiers):.2f}")
    return "\n".join(lines)


if __name__ == "__main__":
    # Casual match-3: 100k players reach day 3 without paying and see the offer.
    match3 = OfferParams(max_conversion=0.12, p50=3.0, steepness=2.0,
                         follow_on_value=6.0, anyway_share=0.35)
    print("Match-3 starter pack, 100k eligible non-payers")
    print(report(match3, 100_000))
