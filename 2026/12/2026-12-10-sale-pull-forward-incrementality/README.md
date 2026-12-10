# Limited-Time Sales: Measuring Net Incrementality and Pull-Forward

## What
A limited-time offer (LTO) or store-wide sale almost always shows a revenue spike on the dashboard. The real question is how much of that spike is **new** spend and how much is **pull-forward**: players who were going to buy next week anyway and simply bought earlier at a discount. Pull-forward shows up as a **revenue trough after the event**. Net incrementality compares the event window *and* the post-event window against a counterfactual baseline, so the trough is subtracted from the spike before anyone celebrates.

## Why it matters
A match-3 game runs a 3-day "+50% bonus gems" sale. Revenue doubles on Monday and the LiveOps team wants to run it every two weeks. But if half of the uplift is followed by a dip in the next week, the team is giving away 50% more hard currency (inflating the economy) for revenue it would have earned anyway. Repeated too often, players also learn to **wait for sales**, which lowers full-price conversion between events. The pull-forward ratio is the number that tells you how often a sale can run and how deep the discount can safely be.

## How it works
1. **Build a counterfactual.** Average pre-event revenue by **day of week** (weekends are often 30–40% higher in mobile games), using at least 2 clean weeks with no other events.
2. **Compare both windows** against it:

```
gross_uplift       = Σ event_actual − Σ event_expected
post_dip           = Σ post_expected − Σ post_actual
net_incremental    = gross_uplift − post_dip
pull_forward_ratio = post_dip / gross_uplift
```

```
revenue
  ▲        ┌──┐
  │        │  │  ← gross uplift
  │ ─ ─ ─ ─│─ │─ ─ ─ ─ ─ ─ ─ baseline
  │        │  │└──┐ ← post dip (pull-forward)
  │        │  │   └──────────
  └──pre───┴ev┴───post──────▶ time
```

| Pull-forward ratio | Read |
|---|---|
| < 0.3 | Mostly incremental, so the cadence can stay |
| 0.3 – 0.6 | Partial shift. Space events out or reduce the discount depth |
| > 0.6 | Mostly timing. The sale mainly subsidizes purchases that were coming anyway |

## Example
`sale_incrementality.py` takes three contiguous daily revenue series (pre, event, post) and the weekday of the first pre day.
- `weekday_baseline` averages pre-period revenue per weekday.
- `expected` projects that baseline onto any window, aligned to the correct weekday.
- `analyze_sale` returns gross uplift, post dip, net incremental revenue, the pull-forward ratio and net lift %.

The demo uses 14 pre days ($9.5k weekdays to $13.5k Saturday), a Mon–Wed sale at about $19–21k/day, and a 7-day post window that starts about 15–20% below baseline and recovers by the weekend. The result is $29.4k gross uplift, a $4.5k dip, **$24.9k net**, and a pull-forward ratio of **0.15**, so the sale is mostly incremental. The tests cover a fully incremental case, a pure pull-forward case (ratio 1.0), and a weekend-only event that must *not* count normal weekend seasonality as uplift.

```
python3 sale_incrementality.py
python3 -m unittest -v test_sale_incrementality
```

## Pitfalls
- **The post window is too short.** Whale purchase cycles can be 2–3 weeks. Measure at least as long as your typical repurchase interval.
- **The baseline is contaminated.** A pre-period that contains another event, a feature launch or a UA burst inflates the expected revenue. Exclude those days or use a **holdout region/segment** that doesn't get the sale, which is the gold standard.
- **Only revenue is counted.** Also track the extra hard currency granted (economy inflation), and how full-price conversion behaves over the following cycles.
- **Sale conditioning.** One clean measurement does not hold forever. Pull-forward tends to grow as players learn the cadence, so re-measure every few events.
- **Organic trends.** A growing or decaying install base shifts the baseline. Normalize by DAU (ARPDAU) when the audience size moves.

## Takeaways
- The spike alone isn't the result. Revenue lost in the weeks after the event has to be subtracted before judging a sale.
- Use a weekday-aligned baseline, or better, a holdout, so that weekend seasonality isn't mistaken for uplift.
- Use the pull-forward ratio to set sale cadence and discount depth, and re-measure it as players adapt.

## Further reading
- *Trustworthy Online Controlled Experiments* by Kohavi, Tang & Xu (holdouts and counterfactuals)
- *Game Monetization Design* talks from GDC on LiveOps sale cadence
- Deconstructor of Fun blog/podcast episodes on LiveOps and offer strategy
