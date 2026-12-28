# VIP Subscriptions: Weekly vs. Monthly LTV, Payment Recovery & the 85% Year-Two Split

> ⚠️ Partly sourced: most web hosts (Naavik, RevenueCat, Statista, Airbridge, Mistplay, Google Play Console pages) were blocked by this run's network policy. The three sources I could read are official Apple and Android developer docs. They support the **store revenue-split and billing-recovery rules**. They contain **no game subscription benchmarks**, so every renewal rate and price below is illustrative or labelled `(assumption)`.

## What
A VIP subscription is an auto-renewing pass (e.g. "+20% XP, daily 50 gems, no interstitials") sold through the App Store or Google Play. Its lifetime value (LTV) per new subscriber is the sum over billing cycles of *price × probability the subscriber is still paying × the developer's share of the price*. That probability depends on two kinds of churn. **Voluntary churn** is when the player cancels. **Involuntary churn** is when a renewal charge fails and is never recovered. The developer's share also changes over time: on Apple it is 70% during a subscriber's first year of paid service and 85% afterwards [1].

## Why it matters
A mid-core squad RPG is choosing between a $4.99 weekly VIP and a $14.99 monthly VIP. On an early dashboard the weekly plan looks better, because a renewing payer has paid ~$20 by day 28. But it also faces four cancel decisions a month. The PM needs one number that combines price, period, renewal curve, failed payments and platform split.

## How it works
```
cycle k:  pay ──► renew? (voluntary: r1 at k=1, r_later after)
                 └─► charge ok? (1 − p_fail) ──► else recovered? (recovery)
survival_k = r_k × (1 − p_fail × (1 − recovery))
LTV_net    = Σ_k  price × Π_{j≤k} survival_j × share(paid_days_before_k)
share      = 0.70 if paid_days < 365 else 0.85   (0.85 always for Small Business Program)
```
- **Platform split.** Apple pays 70% per billing cycle in the first year of paid service and 85% after one accumulated paid year. Members of the Small Business Program get 85% from the start [1]. Free trials do not count as paid days. Up/down/crossgrades inside one subscription group keep the count, but moving to a different group resets it. A lapse that is recovered within 60 days resumes the count, and a resubscribe after more than 60 days starts again at 70% [1].
- **Recovery of failed payments.** Apple keeps trying to recover a failed renewal for up to 60 days [1]. With *Billing Grace Period* the subscriber keeps access for 3, 16 or 28 days, and a recovery inside that window does not interrupt paid days or revenue. For weekly plans the grace period is capped at 6 days [2]. On Google Play, a declined payment first goes into an optional grace period (the user keeps access) and then into account hold (access removed). Google warns that setting these shorter than the defaults may recover fewer subscriptions. Google can also show a daily in-app message prompting the user to fix their payment [3].
- **Renewal curve.** The first renewal is usually the weakest, and later renewals hold better `(assumption)`. That is why the model keeps `first_renewal` and `later_renewal` as separate inputs.

## Example
`subscription_ltv.py` walks billing cycles over a 2-year horizon, applying survival at each renewal and the 70/85 split by paid days accumulated. `breakeven_later_renewal` uses bisection to find the steady-state renewal rate one plan needs to match another plan's net LTV. Illustrative run:

| Plan (illustrative inputs) | r1 / r_later | Net LTV (2 yrs) | Expected paid cycles |
|---|---|---|---|
| Weekly $4.99 | 0.70 / 0.90 | $22.96 | 6.57 |
| Monthly $14.99 | 0.55 / 0.80 | $36.32 | 3.43 |

- For the weekly plan to match the monthly plan, its week-to-week renewal must reach **~95.1%**. Losses compound over 52 renewals a year.
- Raising failed-payment recovery from 50% to 75% (e.g. a longer grace period plus in-app payment prompts) lifts monthly net LTV from $36.32 to **$37.92**. (+4%).
- The effective share is ~70% for both plans. Almost nobody reaches year two at these retention levels, so the 85% step barely matters.

Run it: `python3 subscription_ltv.py` · tests: `python3 -m unittest -v test_subscription_ltv`

## Pitfalls
- **Comparing gross day-7 revenue between periods.** Compare net LTV over the same horizon instead.
- **Assuming 85% everywhere.** It needs 365 *paid* days in the same subscription group. Trials, group switches and lapses longer than 60 days all affect the count [1].
- **Treating all churn as voluntary.** Failed payments are their own lever. Grace period length, account hold and payment prompts all change recovery [2][3].
- **Ignoring cannibalisation.** A VIP's daily gems may replace gem-pack IAP. Measure *incremental* revenue against a holdout, not the subscription's revenue alone.
- **Weekly grace is capped at 6 days on Apple** [2]. Weekly plans recover less of their failed payments.

## Takeaways
- Model subscription LTV per cycle as price × survival × share, with separate first and later renewal rates and an involuntary-churn term.
- Weekly plans must keep very high week-over-week renewal to beat monthly. Compute the break-even rate before you launch.
- Turn on and tune grace periods and payment-recovery messaging. That is cheap LTV, and the year-two 85% split only pays off if retention gets players there.

## Sources
1. "Auto-renewable subscriptions", Apple Developer (App Store), page current as of 2026. https://developer.apple.com/app-store/subscriptions/
2. "Enable billing grace period for auto-renewable subscriptions", Apple App Store Connect Help, page current as of 2026. https://developer.apple.com/help/app-store-connect/manage-subscriptions/enable-billing-grace-period-for-auto-renewable-subscriptions
3. "About subscriptions" (subscription lifecycle, payment declines, grace period & account hold), Android Developers / Google Play Billing, page current as of 2026. https://developer.android.com/google/play/billing/subscriptions

## Further reading (not consulted: found in search, but blocked in this run)
- "VIP subscriptions: the recurring revenue revolution", Naavik.
- "Weekly subscriptions: when do seven-day plans make sense?", RevenueCat blog (discusses SOSA 2025 data).
- "App subscriptions renewal rates", Statista (RevenueCat 2022 data on first vs. later renewals).
- "Google Play subscriptions boost engagement for games", Google Play Console.
