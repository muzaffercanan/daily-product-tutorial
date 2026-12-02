"""Soft-currency sink/source audit for a mobile game economy.

Given daily per-player currency sources (faucets) and sinks (drains),
compute the sink:source ratio, project wallet balances, and flag
"wallet inflation": when the average balance outgrows the price of the
next meaningful purchase, the currency stops motivating players.

Standard library only. Run: python3 economy_flow.py
"""
from dataclasses import dataclass


@dataclass
class Flow:
    name: str
    amount_per_day: float  # average coins per active player per day


def total(flows):
    return sum(f.amount_per_day for f in flows)


def sink_source_ratio(sources, sinks):
    """Share of earned currency that is spent back. 1.0 = perfectly closed."""
    earned = total(sources)
    if earned <= 0:
        raise ValueError("sources must earn a positive amount")
    return total(sinks) / earned


def project_wallet(sources, sinks, days, start=0.0, price_growth=0.0,
                   sink_scale=1.0):
    """Project the average wallet balance day by day.

    price_growth: daily % growth of sink prices (e.g. upgrade costs rising
    with player level). Sinks that scale with progression are what keep a
    long-lived economy from inflating.
    sink_scale: multiplier on sink spend (e.g. a new sink adds +20%).
    Balances never go below zero: players cannot spend coins they lack.
    """
    balance, history = start, []
    earn, spend = total(sources), total(sinks) * sink_scale
    for day in range(days):
        spend_today = spend * (1 + price_growth) ** day
        balance = max(0.0, balance + earn - spend_today)
        history.append(round(balance, 2))
    return history


def inflation_day(history, reference_price):
    """First day the average wallet exceeds `reference_price` (the next
    aspirational purchase). None if it never does in the horizon."""
    for day, bal in enumerate(history, start=1):
        if bal > reference_price:
            return day
    return None


def sink_needed(sources, sinks, target_ratio):
    """Extra daily sink per player required to reach `target_ratio`."""
    return max(0.0, target_ratio * total(sources) - total(sinks))


def report(sources, sinks, days, reference_price, **kw):
    """Realized ratio = coins actually spent / coins earned over the horizon
    (spent = earned - balance growth, so the zero-balance floor is honored)."""
    hist = project_wallet(sources, sinks, days, **kw)
    earned = total(sources) * days
    spent = earned + kw.get("start", 0.0) - hist[-1]
    return {
        "ratio": round(spent / earned, 3),
        "final_balance": hist[-1],
        "inflation_day": inflation_day(hist, reference_price),
    }


if __name__ == "__main__":
    # A mid-core idle RPG: coins per DAU per day (from telemetry)
    sources = [Flow("idle_offline", 1800), Flow("quests", 900),
               Flow("daily_login", 300), Flow("rewarded_ads", 500)]
    sinks = [Flow("hero_upgrades", 2000), Flow("gear_crafting", 600),
             Flow("shop_refresh", 200)]
    ref_price = 15000  # cost of the next "wow" upgrade tier
    print(f"Earned/day {total(sources):.0f}, spent/day {total(sinks):.0f}, "
          f"static ratio {sink_source_ratio(sources, sinks):.2f}")

    scenarios = {
        "baseline (flat prices)": {},
        "upgrade costs +0.5%/day": {"price_growth": 0.005},
        "new sink: +20% spend": {"sink_scale": 1.2},
    }
    print(f"{'scenario':<26}{'ratio':>6}{'day60 bal':>11}{'inflates on':>13}")
    for label, kw in scenarios.items():
        r = report(sources, sinks, 60, ref_price, **kw)
        infl = r["inflation_day"] or "never"
        print(f"{label:<26}{r['ratio']:>6}{r['final_balance']:>11.0f}"
              f"{str(infl):>13}")
    gap = sink_needed(sources, sinks, target_ratio=0.95)
    print(f"Extra sink needed for 95% ratio: {gap:.0f} coins/player/day")
