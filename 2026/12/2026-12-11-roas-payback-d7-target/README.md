# ROAS Payback: Setting a D7 ROAS Target for User Acquisition

## What
**ROAS** (return on ad spend) is cumulative cohort revenue divided by the UA spend that acquired the cohort. A UA team cannot wait 180 days to learn whether a campaign paid back, so it judges campaigns on an **early ROAS (usually D7)** and relies on a **ROAS curve**: the historical multiplier that converts D7 ROAS into D30/D90/D180 ROAS. The PM's job is to turn a business goal ("break even by D180") into a single, defensible D7 target that the UA team can use to scale, watch, or cut campaigns.

## Why it matters
Picture a casual puzzle game with IAP plus rewarded ads. The UA manager reports that a US iOS campaign has 31% D7 ROAS and a Brazil Android campaign has 19%. Is either one good? You can't say without knowing the curve. If the game monetizes late (whales spending through season passes, ad revenue that builds up slowly), 19% might be fine. If it monetizes early (starter packs bought in the first sessions), 31% might be too low. Set the target too high and you starve growth. Set it too low and you burn cash on cohorts that never pay back. The D7 target is also where product and UA meet: improving D30 retention or late-game monetization raises the multiplier, which lowers the D7 bar and lets UA bid higher.

## How it works
1. **Collect historical cumulative ROAS** for mature cohorts at D1, D3, D7 … D90.
2. **Fit a curve** to project past the data you have. Cumulative ROAS often follows a power law, `ROAS(t) = a · tᵇ`, which becomes a straight line in log-log space and can be fitted with ordinary least squares.
3. **Multiplier:** `M(T) = ROAS(T) / ROAS(7)`.
4. **Required D7 ROAS:** `target_ROAS(T) × (1 + margin) / M(T)`.
5. **Payback day:** solve `a · tᵇ = 1` → `t = (1/a)^(1/b)`.

```
cumulative ROAS
 100% ┤· · · · · · · · · · · · · · ·╭──── payback (~D175)
      │                      ╭──────╯
  50% ┤             ╭────────╯
      │      ╭──────╯
  25% ┤ ╭────╯ ← D7: you decide here
      └─┴────┴────────┴────────────┴───▶ day
        7    30       90           180
```

| Signal vs. required D7 | Action |
|---|---|
| ≥ 100% of target | scale budget / raise bids |
| 85–100% | watch: give it more volume or creative tests |
| < 85% | cut or rework targeting |

## Example
`roas_payback.py` fits a power law to a blended historical curve (D7–D90, `min_day=7`). It prints the projected D30 to D365 ROAS with multipliers and the payback day (~D175). It then sets the D7 target for breaking even by D180 with a 10% safety margin (≈26.8%) and grades three campaigns: US iOS → **scale**, DE Android → **watch**, BR Android → **cut**. `test_roas_payback.py` checks that the fit recovers a known power law. It also checks that a cohort at exactly the required D7 ROAS reaches 100% by D180, checks payback edge cases (flat curve, beyond cap) and the grading thresholds, and verifies that dropping D1–D3 tracks the D90 tail better.

```
python3 roas_payback.py
python3 -m unittest -v test_roas_payback
```

## Pitfalls
- **Fitting the early days over-predicts the tail.** With D1–D3 included, this curve projects D90 at 79% against 73% observed and pays back ~30 days "earlier". Fit from D7 onward and always compare the projection with your most mature cohorts.
- **One blended curve hides mix effects.** iOS vs Android, tier-1 vs LATAM, and IAP-heavy vs ad-heavy cohorts have very different multipliers. Ad-heavy geos often have flatter curves, so build curves per platform and geo once the volume supports it.
- **Gross vs net revenue.** Store fees (15–30%), VAT, and ad-network rev share must be removed consistently in both the curve and the D7 readout.
- **Curves decay.** New features, LiveOps cadence, and price changes shift the multiplier. Refit monthly, and add a margin while new cohorts are unproven.
- **SKAN/privacy delays** on iOS make D7 data noisy and late. Use modeled or probabilistic ROAS and don't act on tiny campaigns.
- **Payback isn't profit.** Break-even at D180 still ties up cash for six months, so finance may impose a stricter day or require ROAS above 100%.

## Takeaways
- A D7 ROAS number means nothing without the game's ROAS curve: target = goal ÷ multiplier.
- Fit the curve on mature cohorts from D7 onward, split it by platform and geo, and refit regularly.
- Retention and late monetization improvements raise the multiplier, which lets UA bid more for the same payback.

## Further reading
- Eric Seufert, *Freemium Economics* (Morgan Kaufmann, 2013): chapters on LTV and user acquisition.
- Mobile Dev Memo (Eric Seufert): articles on ROAS curves, predictive LTV, and SKAdNetwork.
- GameAnalytics and AppsFlyer annual mobile gaming benchmark reports, for typical ROAS and retention ranges by genre.
