# Interstitial Frequency Caps: Trading Ad Revenue Against D7 Retention

> ⚠️ Not fully sourced: web search worked in this run, but every page I tried to open (unity.com, firebase.google.com, docs.crazygames.com, developers.facebook.com, mobiledevmemo.com) was blocked by the session's network policy, so no source could be read. The entry relies on general monetization reasoning, and every number in it is labelled illustrative or an assumption. Treat it as a decision method, not as a benchmark.

## What
An **interstitial frequency cap** is the set of rules that limits how often a full-screen, non-rewarded ad can interrupt a player. In practice it has several knobs: a **first-ad delay** (no ads before level N or before day N), a **cooldown** (minimum seconds between two interstitials), a **per-session cap** and a **per-day cap**. Setting it is a trade-off. Each extra impression earns money, but it also adds friction that pushes some players to churn, and those lost players would have seen ads (or bought IAP) later.

## Why it matters
Picture a hyper-casual puzzle game where 95%+ of players never pay (assumption) and interstitials are most of the revenue. Raising the cap lifts ARPDAU right away, so the change looks like a clear win on a dashboard after three days. But fewer players come back on day 7 and day 30, and because ad revenue is *impressions × surviving players*, the cumulative revenue per install can end up flat or even lower. A PM has to choose the cap by its effect on **cumulative revenue per install** under a **retention guardrail**, not on short-term ARPDAU.

## How it works
Two layers:

**1. From rules to real impressions.** A cap only matters if the game produces enough natural breaks (level ends, game-over screens) to reach it. With breaks at times `t_i`, an ad shows at break *i* only if *i* ≥ first-ad break, `t_i − t_last_ad ≥ cooldown`, and the session cap is not yet reached. A long cooldown can make a high daily cap unreachable.

**2. Revenue vs. retention.** The model in the code uses three assumptions:

```
Baseline retention   R(t)     = d1 · t^(-decay),  R(0) = 1
Ad-load churn        R_ads(t) = R(t) · (1 − h)^t,  h = churn_per_ad · ads_per_day
eCPM decay           impression k earns ecpm_first · ecpm_decay^(k−1)
Ad LTV (D days)      Σ_t R_ads(t) · ads_per_day · avg_eCPM / 1000
```

```
 ad LTV ▲            ______ peak (revenue-max cap)
        |        __/       ‾‾‾‾\__
        |     _/                  ‾‾ more ads, fewer players
        |   /  ▲ guardrail-limited cap (D7 drop ≤ 5%)
        |  /
        +--------------------------------▶ daily cap
```

The curve rises, flattens and finally falls. The revenue-max cap is where one more impression earns less than the revenue lost from the players it drives away. A **guardrail** (for example "D7 may not fall more than 5% relative to control") usually binds *before* that peak. That's on purpose: retention losses also hurt IAP, virality and UA efficiency (better retention lets you bid more), and the model doesn't count any of those.

## Example
`interstitial_cap.py` (standard library only) has:

- `impressions_per_session()` applies the first-ad break, cooldown and session cap to a list of break times. In the demo, a 10-minute session with a level end about every 60 s (illustrative) shows 8 ads with a 30 s cooldown, 6 with 60 s and 4 with 90–120 s, all with the first ad at break 3.
- `simulate_cap()` builds the retention curve and 90-day ad LTV for a daily ad load.
- `evaluate_caps()` tests candidate caps, computes the relative D7 drop against a no-ads control, and returns the highest-LTV cap that passes the guardrail.

With the illustrative defaults (D1 40%, decay 0.55, eCPM $12 falling 8% per extra daily impression, +0.15 pp daily churn per daily ad), ad LTV peaks at about **20 ads/day (~$0.49)**. But D7 is then down 19%. The 5% guardrail picks **4 ads/day (~$0.26)**, and D7 is down 4.1%. The gap between those two numbers is the size of the decision you're actually making. Run with `python3 interstitial_cap.py`; test with `python3 -m unittest -v test_interstitial_cap`.

## Pitfalls
- **Reading ARPDAU after a few days.** Revenue goes up right away, but retention loss builds up over weeks. Run the test long enough to see D7, and ideally D14/D30.
- **Showing interstitials to payers.** A payer you lose costs far more than a few impressions earn. Exclude IAP buyers (and often rewarded-ad watchers who engage a lot) from interstitials, or cap them much lower.
- **Ignoring cannibalization.** Heavy interstitial load can reduce rewarded-ad views and IAP. Measure total revenue per user, not ad revenue only.
- **Day-0 ads.** Interrupting the first session hits FTUE completion and D1. A first-ad delay is usually the cheapest protection.
- **Caps that do nothing.** If the cooldown and break frequency already limit impressions below the cap, raising the cap changes nothing. Check delivered impressions per DAU, not configured caps.
- **Model parameters are guesses.** `churn_per_ad` and `ecpm_decay` here are made up. Estimate them from your own A/B test arms before you trust the chosen cap.

## Takeaways
- Choose the cap on **cumulative revenue per install over 30–90 days**, with an explicit D1/D7 guardrail, not on ARPDAU.
- Cooldown, first-ad delay and natural break frequency decide how many impressions you actually deliver. Model them together with the daily cap.
- Segment: protect payers and new players first, then tune the cap for the non-paying majority with a multi-arm A/B test.

## Sources
No sources could be opened in this run (see the warning at the top). All numbers are illustrative or assumptions.

## Further reading (not consulted in this run)
- Unity blog, "Best practices for maximizing revenue from interstitial ads in your app" (found via search, not opened).
- Firebase docs, "Optimize ad frequency" tutorial (AdMob frequency-capping experiments with Remote Config / A/B Testing) (found via search, not opened).
- CrazyGames developer docs, "Midgame ads pacing" (found via search, not opened).
- Meta for Developers, Games "Monetization Best Practices" (found via search, not opened).
- Previous entries: [Rewarded Ads vs. IAP Cannibalization](../2026-12-03-rewarded-ad-cannibalization/), [A/B Test Planning](../2026-12-06-ab-test-sample-size-runtime/), [LTV from a Retention Curve](../2026-12-01-ltv-from-retention-curve/).
