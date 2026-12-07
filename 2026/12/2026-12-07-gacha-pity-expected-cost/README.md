# Gacha Pity Systems: Effective Drop Rate & Expected Cost per Featured Item

## What
A **pity system** raises a gacha's drop chance for the top-rarity item the longer a player goes without one. *Soft pity* ramps the per-pull rate after a threshold; *hard pity* guarantees the drop on a fixed pull. Because of these rules, the advertised base rate (say 1%) is **not** the rate players actually experience. The real economic number is the **effective rate** = 1 / E[pulls to first drop], plus the spread around it (p50/p90/p99). Those numbers set what a featured character really costs in hard currency.

## Why it matters
Picture a mid-core hero collector: a limited banner costs 160 gems per pull and the top-rarity hero drops at 1%. The monetization team wants to price a "Banner Bundle" and to know how many gems free players earn per banner cycle relative to the cost of the hero. If you price from the 1% headline, you assume 100 pulls (16,000 gems). With an 80-pull hard pity and a ramp starting at pull 60, the true expectation is about **48 pulls (7,600 gems)**, and 99% of players get the hero by pull 70. Pricing, F2P earn rates and drop-rate disclosures (required in many markets) all depend on getting this right.

## How it works
Let `r(k)` be the drop chance on pull *k*, given no drop yet:

```
r(k) = base                         k < soft_start
     = base + step·(k−soft_start+1)  soft_start ≤ k < hard_pity   (capped at 1)
     = 1                             k = hard_pity

P(first drop on pull k) = r(k) · Π_{i<k} (1 − r(i))
E[pulls]                = Σ k · P(k)        effective rate = 1 / E[pulls]
```

```
rate
100% |                          ████  <- ramp hits 100% (pull 79)
     |                       ███
 50% |                   ████
     |               ████
  1% |▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁
     +----------------+-----------+---> pull
     1               60          80 (hard pity)
```

Rough rule: once the ramp kicks in, almost nobody reaches hard pity. The hard cap then works as a marketing promise more than a real mechanic, and the **soft-pity start** is what actually sets the price.

## Example
`gacha_pity.py` computes the exact first-drop distribution. It doesn't simulate; it multiplies the survival probabilities. It then summarizes expected pulls, effective rate, expected gem cost, percentiles and how many players reach hard pity. A seeded Monte Carlo (`simulate`) checks the exact result. Output:

```
config         E[pulls] eff.rate  E[gems]  p50  p90  p99  hard%     MC
no soft pity       55.2    1.81%     8840   69   80   80  45.2%   55.2
soft @60 +5%       47.6    2.10%     7610   61   67   70   0.0%   47.6
soft @50 +3%       42.9    2.33%     6870   52   59   64   0.0%   42.9
```

Notes:
- Hard pity alone already almost doubles the effective rate (1% → 1.81%). 45% of players reach the cap, so the "worst case" is also the most common single outcome.
- Adding a ramp at 60 cuts cost by about 14% and makes outcomes much more predictable (p90 drops from 80 to 67).
- An earlier, gentler ramp (@50 +3%) is cheaper still, even though it looks less generous per pull.

`test_gacha_pity.py` checks the closed form for a capped geometric, (1 − (1−p)^H)/p. It also checks that the pmf sums to 1, that the percentiles come out in order, and that the Monte Carlo agrees with the exact result. Run with `python3 gacha_pity.py` and `python3 -m unittest -v`.

## Pitfalls
- **Pricing from the base rate.** It overstates cost by about 2× and makes bundles look like bad value next to the real earn rate.
- **Forgetting 50/50 or featured-rate splits.** If only half of top-rarity drops are the featured hero, with a guarantee on the next one, the expected cost of the *featured* hero is about 1.5× the numbers above. Model it as a second stage.
- **Pity carry-over between banners.** Carried counters make players more willing to pull early (they bank progress), but they hurt the urgency of limited banners. Decide on purpose, and show the counter in the UI.
- **Ramp overshoot.** Here the ramp reaches 100% at pull 79, so the "80-pull hard pity" never fires. Disclosures have to describe the system as it actually behaves.
- **Averages hide the tail.** Spenders feel p90–p99 outcomes. Use those for refund risk, review sentiment and VIP tuning.

## Takeaways
- Price banners and bundles from the **effective rate**, not the headline rate. Pity often doubles it.
- The soft-pity start and slope drive cost and variance more than the hard-pity number does.
- Model the full distribution (p50/p90/p99), not just the mean, before setting earn rates or bundle sizes.

## Further reading
- Jeremy Gibson Bond, *Introduction to Game Design, Prototyping, and Development* (chapters on probability).
- Ian Schreiber & Brenda Romero, *Game Balance* (CRC Press, 2021): probability and economy chapters.
- Apple App Store Review Guidelines §3.1.1 and Google Play's policy on disclosing loot box odds.
