# Sink/Source Balance & Soft-Currency Inflation

## What
Every free-to-play economy has **sources** (faucets that create currency: quests, idle income, login rewards, rewarded ads) and **sinks** (drains that destroy it: upgrades, crafting, shop refreshes, repairs). The **sink:source ratio** is the share of earned currency that players spend back in a given period. When sources persistently outpace sinks, average wallet balances balloon, prices feel trivial, rewards lose their pull, and the currency stops driving behaviour. That is soft-currency **inflation**. Balancing the two flows is one of the core jobs of an economy designer or game PM.

## Why it matters
Picture an idle RPG three months after launch. Each LiveOps event added new coin rewards, but no new places to spend coins. Veterans now hold 500k coins, the "premium" 15k upgrade tier is a non-event, and the coin pack in the shop has stopped converting. Event rewards no longer feel rewarding, so event participation falls too. The root cause isn't any single reward. It's that nobody tracked the aggregate flow. Match-3 games see the same thing with coins hoarded for boosters, and mid-core games with gold that no longer gates progression. Fixing inflation after the fact is painful: a big new sink feels like a tax, and wiping balances causes outrage. So you watch the ratio continuously.

## How it works
Instrument every currency grant and spend with a `source`/`sink` tag, then aggregate per active player per day:

```
 sources/day ──►  [ wallet ]  ──► sinks/day
   3,500 coins     +700/day       2,800 coins     ratio = 2800/3500 = 0.80
```

Key quantities:

| Metric | Formula | Healthy signal |
|---|---|---|
| Sink:source ratio | Σ sinks / Σ sources | ~0.85–1.0 for engaged cohorts (a heuristic, tune per game) |
| Net flow | Σ sources − Σ sinks | Small positive: room to save toward goals |
| Wallet / reference price | avg balance / next aspirational purchase | < 1 most of the time |
| Inflation day | first day balance > reference price | Late, or never |

Two levers keep a long-lived economy closed:
1. **Progression-scaled sinks.** Upgrade costs that grow with level (e.g. +0.5%/day of play) absorb rising income.
2. **New sinks.** Cosmetics, rerolls, crafting, time-skips. Ideally optional and desirable, not taxes.

Segment the analysis: early players *should* run below 1.0 (they need to feel rich), whales and veterans are where hoarding shows up first.

## Example
`economy_flow.py` models a mid-core idle RPG with four sources and three sinks:

- `sink_source_ratio()` computes the static ratio from per-DAU daily flows.
- `project_wallet()` simulates the average balance day by day, optionally growing sink prices (`price_growth`) or scaling sink spend (`sink_scale`). Balances are floored at zero, because players can't spend coins they don't have.
- `inflation_day()` finds when the wallet first exceeds the next aspirational purchase (15k coins).
- `report()` returns the *realized* ratio over the horizon, which differs from the static one once prices grow.
- `sink_needed()` tells you how many extra coins/player/day a new sink must absorb to hit a target ratio.

```
scenario                   ratio  day60 bal  inflates on
baseline (flat prices)       0.8      42000           22
upgrade costs +0.5%/day     0.93      14644           32
new sink: +20% spend        0.96       8400        never
Extra sink needed for 95% ratio: 525 coins/player/day
```

The baseline inflates past the 15k tier by day 22. Scaling costs delays that to day 32. A new sink absorbing ~20% more spend keeps the wallet below the aspirational price for the whole horizon. Run `python3 economy_flow.py` and `python3 -m unittest test_economy_flow`.

## Pitfalls
- **Averages hide distributions.** A 0.9 average can mean whales hoarding millions while new players are starved. Look at median and p90 balances per segment.
- **Over-tightening.** A ratio ≥ 1.0 for new players means they can never save for anything. That kills the goal-gradient and hurts D7 retention.
- **Untagged flows.** Compensation grants, CS refunds and bug exploits are sources too. Missing them makes the dashboard lie.
- **Taxes vs. desires.** Repair fees and price hikes close the loop but feel punitive. Sinks players *want* (cosmetics, gacha pulls, convenience) do the same job without resentment.
- **Ignoring hard currency.** Soft→hard conversion rates and premium-currency pools need the same audit.

## Takeaways
- Tag every currency grant and spend, and track sink:source ratio and wallet-vs-price per segment weekly.
- Inflation is an aggregate problem. Review new event rewards against the sinks that exist, not in isolation.
- Prefer progression-scaled costs and desirable new sinks over balance wipes or blunt price hikes.

## Further reading
- Edward Castronova, *Synthetic Worlds: The Business and Culture of Online Games* (2005), on virtual-world economies and inflation.
- Ernest Adams & Joris Dormans, *Game Mechanics: Advanced Game Design* (2012): the sources/drains/converters framework (Machinations).
- Ramin Shokrizade, "The Top F2P Monetization Tricks" (Gamasutra/Game Developer, 2013), on currency design in free-to-play.
