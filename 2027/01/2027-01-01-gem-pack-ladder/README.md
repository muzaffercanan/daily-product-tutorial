# Gem Pack Ladders: Bonus Curves, Dominated Packs & the Real Price of a Pull

> Area: ⚖️ Game economy · Date: 2027-01-01
>
> Note: this run's network policy blocked industry sites (e.g. Game Developer), so the sources below are platform docs only. The bonus-curve shape and purchase mix in the example are illustrative design inputs, not benchmarks.

## What

A **gem pack ladder** is the fixed set of hard-currency bundles in a free-to-play store (e.g. $0.99 … $99.99), where bigger packs usually give more gems per dollar (a "bonus %"). It is a price-discrimination tool *and* your economy's exchange rate: every gem-priced item (pull, speed-up, refill) has a real-money price that depends on which pack was bought. Designing it means choosing tiers, a base rate and a bonus curve, then checking that no pack is a trap.

## Why it matters

Picture a mid-core hero collector where a 10-pull costs 1,600 gems. With the example ladder, that 10-pull is worth **$15.84** to a $0.99-pack buyer and **$10.67** to a $99.99-pack buyer, a 33% gap. An event offer "worth 2 pulls" is only honest for some buyers. Ladder mistakes are also public: players compare gems per dollar, and a mid tier beaten by two small packs looks like a trick. Apple requires that currency bought through in-app purchase **never expires** [1]. Your ladder therefore also sets the real-money value of every unspent gem sitting in player wallets.

## How it works

**1. Tiers come from the store's price grid.** You don't pick arbitrary prices. App Store Connect offers up to 800 price points by default, plus 100 higher points on request, up to $10,000 [2]. The grid is fine at the low end and coarser higher up: $0.10 steps up to $10 and $0.50 steps from $10 to $50 [3]. You set a base storefront, and Apple generates equalized prices for the other 174 storefronts from exchange rates and taxes. Apple never changes your base price, but it may adjust other storefronts over time [2]. 

**2. Bonus curve.** Define the base rate *r* (gems per $ in the smallest pack). Then:

```
gems(pack)    = price × r × (1 + bonus(pack))
bonus %       = gems_per_$ / base_gems_per_$ − 1
item $ @ pack = item_gems / gems_per_$(pack)
blended $/gem = Σ share_i·price_i / Σ share_i·gems_i
```

**3. Two integrity checks.**

| Check | Rule | Failure looks like |
|---|---|---|
| Monotonic value | gems/$ strictly rises with price | "Medium" pack gives fewer gems/$ than "small" |
| No domination | no combo of *other* packs costing ≤ P gives ≥ gems | 2 × $4.99 = 1,100 gems beats a $9.99 pack of 1,050 |

Monotonic value is necessary but not sufficient. Domination is an unbounded knapsack, solved exactly in the example at cent resolution.

**4. Delivery.** On Google Play, gem packs are consumables: verify, grant, then *consume* so they can be bought again; purchases not processed within three days are auto-refunded, and since consume calls can fail, the backend should track tokens to avoid double grants [4].

## Example

`gem_ladder.py` defines a `Pack` (price in cents, gems) and helpers for bonus %, monotonic violations, knapsack domination (`dominated_packs`), the dollar price of a 1,600-gem 10-pull at each tier, and blended $/gem for an illustrative purchase mix. The designed ladder (about 100 gems/$, bonus rising to about +48%) passes both checks. The "broken" variant sets the $9.99 pack to 1,050 gems. The script flags it twice: it breaks monotonic value after "small", and two small packs (1,100 gems for $9.98) dominate it. Run it with `python3 gem_ladder.py`, and run the tests with `python3 -m unittest -v test_gem_ladder`.

## Pitfalls

- **Inconsistent bonus base.** Show every tile's bonus against the same base pack.
- **Pricing sinks at the top-tier rate** makes content look cheap. Use blended $/gem and check the smallest tier.
- **Storefront drift.** Equalization can move local prices while gem counts stay fixed [2]. Recheck after price updates.
- **Wallet liability.** Gems can't expire [1], so generous bonuses plus hoarding build a large outstanding balance that any later price change hits at once.
- **First-purchase doublers and subscriptions** can dominate the whole ladder on gems/$. Run them through the same check.
- **Double grants.** Grant gems only after a server-verified purchase, and deduplicate by token [4].

## Takeaways

- The ladder sets your economy's exchange rate. Quote sink prices as a range across tiers, or at the blended $/gem, not at the best rate.
- Check two things: value must rise strictly with price, *and* no pack may be beaten by a combination of cheaper packs.
- Build on the store's price grid and its equalization behaviour [2][3], and treat unspent non-expiring gems [1] as a liability you track.

## Sources

1. *App Store Review Guidelines* (section 3.1.1 In-App Purchase), Apple Developer. https://developer.apple.com/app-store/review/guidelines/
2. *Set a price for an In-App Purchase*, App Store Connect Help, Apple Developer. https://developer.apple.com/help/app-store-connect/manage-in-app-purchases/set-a-price-for-an-in-app-purchase/
3. *App Store pricing upgrades have expanded to all purchase types*, Apple Developer News, 2023 (March 9). https://developer.apple.com/news/?id=dbrszv62
4. *Integrate the Google Play Billing Library into your app*, Android Developers (Google). https://developer.android.com/google/play/billing/integrate

## Further reading (not consulted)

- "Premium currency banks in top games", Game Developer (the network blocked it in this run).
- "Making sense of premium currency", Game Developer (the network blocked it in this run).
