# Rewarded Ads vs. IAP Cannibalization: Sizing the Daily Ad Cap

## What
In a hybrid-monetized game, rewarded video ads ("watch an ad, get 50 gems / an extra move / a free spin") add a second revenue stream next to in-app purchases. But every rewarded view hands out value for free — and some of that value is exactly what a player would otherwise have *bought*. That lost IAP revenue is **cannibalization**. The PM question is never "how much do ads earn?" but "how much does **net ARPDAU** (IAP + ads) change?", and the main lever is the **daily rewarded-view cap** and what each view gives away.

## Why it matters
Picture two games adding the same "watch for 3 boosters" button:

- A **casual match-3** with IAP ARPDAU of $0.06. Most players never pay; for them an ad is pure upside. Even a 5–7% IAP dip is easily covered by ad revenue.
- A **mid-core RPG** with IAP ARPDAU of $0.25, where the ad grants the *same premium currency* payers buy. A generous cap can turn a +1% net lift into a loss, even though the ad dashboard shows "+$0.02 ARPDAU from ads!".

Ad revenue is visible on day one in the mediation dashboard; cannibalization only shows up as a quiet drop in payer conversion and ARPPU. Teams that look only at ad revenue over-serve ads.

## How it works
Net ARPDAU for a cap `C`:

```
ad_ARPDAU(C)  = watcher_share × Σ_{k=0..C-1} reach(k) × fill × eCPM(k) / 1000
                reach(k) = usage_decay^k     (fewer people watch the 5th ad than the 1st)
                eCPM(k)  = base_eCPM × ecpm_decay^k  (later impressions monetise worse)

iap_ARPDAU(C) = iap_base × (1 − cannibal_per_view × views_per_DAU(C))

net(C) = iap_ARPDAU(C) + ad_ARPDAU(C)
```

Each extra slot has **diminishing marginal ad revenue** (fewer viewers × cheaper impressions), while cannibalization grows roughly linearly with views. So net ARPDAU rises, peaks, and falls:

```
net
 │        ___
 │      /     ‾‾‾‾\___      ← mid-core: peaks early, then declines
 │    /
 │  /
 └──────────────────── cap
   0  1  2  3  5  8  12
```

A useful quick check is the **break-even cannibalization**: `ad_ARPDAU / iap_ARPDAU`. If your A/B test shows IAP dropping by more than that percentage, the ad placement is net-negative.

## Example
`hybrid_monetization.py` models both games above (illustrative numbers):

| cap | match-3 net lift | mid-core net lift |
|-----|------------------|-------------------|
| 1   | +11.5%           | +0.8%             |
| 3   | +23.1%           | **+1.1%** (best)  |
| 8   | +29.6%           | +0.3%             |
| 12  | +30.0%           | −0.1%             |

- `ad_arpdau` sums revenue slot by slot, applying the reach and eCPM decay.
- `iap_arpdau` applies relative cannibalization proportional to views per DAU (floored at 0).
- `best_cap` scans caps 0–20 for maximum net ARPDAU; `breakeven_cannibalization` gives the max tolerable IAP drop. At cap 5 that is 31.7% for the match-3 but only 7.2% for the RPG.
- `test_hybrid_monetization.py` covers the closed-form cases, the "no ads" baseline, an interior optimum, and the break-even formula.

Run: `python3 hybrid_monetization.py` and `python3 -m unittest test_hybrid_monetization`.

## Pitfalls
- **Measuring ads in isolation.** Always A/B the placement and read *total* ARPDAU, payer conversion and ARPPU — and keep the test long enough (2–4 weeks) to catch delayed purchase effects.
- **Ignoring segments.** Cannibalization is concentrated in payers and "near-payers". Common fixes: lower caps or different rewards for payers, or no rewarded ads for recent purchasers.
- **Reward design matters more than the cap.** Granting time-savers or consumables that are *adjacent* to what you sell (extra lives, chest speed-ups) cannibalizes less than granting the premium currency itself.
- **Forgetting the upside.** Rewarded ads can *increase* IAP by giving non-payers a taste of premium items, and they often lift retention, which raises LTV. Model those as negative cannibalization if your test shows them.
- **Linear model limits.** The model here is a planning tool; real eCPMs vary by geo, OS and season.

## Takeaways
- Optimise **net ARPDAU (IAP + ads)**, never ad revenue alone.
- Marginal ad revenue per slot decays while cannibalization grows, so there is an optimal cap — usually lower in IAP-heavy games.
- Use `ad_ARPDAU / iap_ARPDAU` as the break-even IAP drop to judge A/B test results quickly.

## Further reading
- *Freemium Economics* — Eric Benjamin Seufert (Morgan Kaufmann, 2014)
- Mobile Dev Memo (Eric Seufert) — articles on hybrid monetization and rewarded video
- Deconstructor of Fun — essays on ad monetization in casual and hybrid-casual games
- GDC talks on rewarded video design (search the GDC Vault for "rewarded video")
