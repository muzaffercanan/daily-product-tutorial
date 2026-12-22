# Speed-Up Pricing: Building a Gems-for-Time Curve That Can't Be Gamed

> ⚠️ Not fully sourced: web search worked in this run, but every page I tried to open (gamedeveloper.com, arxiv.org, unity.com, xsolla.com, kolibrigames.com) was blocked by the session's network policy, so no source could be read. The entry relies on general economy-design reasoning, and every number in it is labelled illustrative or an assumption. Treat it as a design method, not as a benchmark.

## What
A **speed-up** (also called a skip or rush) lets a player spend hard currency to finish a timer at once: a building upgrade, a troop queue, a research node or a crafting job. The designer has to decide how many gems a given amount of time should cost. That price curve sets the real-money price of time in your game. A curve with an inconsistency gets found and exploited. A curve that's too steep turns the gem store into a "nope" screen. This entry builds the curve from a few **anchor points** (e.g. 1 min, 1 h, 1 day, 7 days), interpolates between them, and runs automated checks so that you can't ship a table where splitting a long skip into short ones saves gems.

## Why it matters
In a mid-core base builder with upgrades from 30 seconds to 7 days, speed-ups are often the main hard-currency sink (assumption), so every gem pack effectively answers "how much waiting does $4.99 remove?" Three PM questions depend on the curve:
- **Real-money price of a day:** at your typical bundle rate, what does skipping 24 h cost in dollars?
- **F2P reachability:** how many days of free gem income does a skip cost? Small skips should feel affordable, and huge skips should be aspirational.
- **Exploitability:** can a player beat the curve by waiting part of a timer, or by skipping in chunks?

## How it works
1. **Pick anchors.** Set a gem price for a handful of durations. Price per minute should fall as duration grows, because big skips need a bulk discount or nobody buys them (assumption, a common design convention).
2. **Interpolate in log-log space.** Between two anchors `(t0, g0)` and `(t1, g1)`:

```
slope k = ln(g1/g0) / ln(t1/t0)        # 0 < k < 1 → concave
gems(t) = ceil( g0 * (t / t0) ** k )
```

   This gives a smooth power-law segment. With `k < 1`, a longer skip costs more gems in total but fewer gems per minute. A floor (the first anchor) makes sure a 5-second skip still costs 1 gem.

3. **Check the curve** at probe durations:

| Check | Rule | What breaks if violated |
|---|---|---|
| Monotonic | cost(t) never falls as t rises | Players wait 1 min more to get a cheaper skip |
| Bulk discount | gems/min never rises with t | Splitting a 3-day skip into 1-day skips is cheaper |

4. **Translate into money and patience:** `USD = gems × (bundle price / bundle gems)` and `F2P days = gems / free gems per day`.

```
gems/min
 0.8 |*
     | *
 0.3 |   *  *
 0.1 |          *    *     *
     +--------------------------> skip length (log)
     5m  1h  8h  1d   3d   7d
```

## Example
`speedup_pricing.py` uses an **illustrative** anchor table: 1 min → 1 gem, 1 h → 20, 1 day → 260, 7 days → 1000. It also assumes **illustrative** values of $4.99 for 500 gems and 30 free gems per day. Output:

| Skip | Gems | USD | Gems/min | F2P days |
|---|---|---|---|---|
| 5 min | 4 | 0.04 | 0.800 | 0.1 |
| 1 hour | 20 | 0.20 | 0.333 | 0.7 |
| 8 hours | 108 | 1.08 | 0.225 | 3.6 |
| 1 day | 260 | 2.59 | 0.181 | 8.7 |
| 3 days | 557 | 5.56 | 0.129 | 18.6 |
| 7 days | 1000 | 9.98 | 0.099 | 33.3 |

Under these assumptions, one starter-size bundle buys roughly a 2-day skip, and F2P players can afford ~1-hour skips daily but have to save for weeks for big ones. Whether that's right depends on your economy. The script then checks a **bad** table where 1 day costs 120 and 3 days cost 900. `check_curve` flags that gems per minute *rises* from the 1-day to the 3-day mark, so players would be better off skipping a day at a time. `test_speedup_pricing.py` (8 `unittest` cases) checks that anchors are hit exactly, the floor holds, extrapolation works, the bad curve is caught, and USD/F2P-day conversions are correct.

Run: `python3 speedup_pricing.py` and `python3 -m unittest -v test_speedup_pricing`.

## Pitfalls
- **The "wait then skip the tail" pattern.** A concave curve makes the last few minutes cheap, so players wait most of a timer and skip the rest. That is usually fine and is often the most common skip. Just don't build revenue forecasts on full-length skips.
- **Rounding creates steps.** `ceil` can make adjacent durations cost the same, or make tiny skips relatively expensive. Run the checks on rounded values, as the code does, not on the smooth formula.
- **Separate currencies drift apart.** If gold → gems and time → gems are priced on separate tables, players can arbitrage between them (e.g. buy resources instead of time). Derive both from one "gems per hour of progress" value (assumption).
- **Bundle bonuses change the dollar price.** Bigger packs give more gems per dollar, so the USD column depends on which pack your payers actually buy. Use a revenue-weighted average rate.
- **Free speed-up items** (30-min tokens from events) are a parallel currency. Include them in F2P income, or the F2P-days column overstates scarcity.

## Takeaways
- Define speed-up prices with a few anchors and log-log interpolation. Keep the segment slope below 1 so gems per minute fall with duration.
- Automatically check that cost is monotonic and per-minute cost never rises. Otherwise chunked skipping becomes an exploit.
- Read every skip in two units, dollars at your real bundle rate and days of F2P income, before you lock the table.

## Sources
No sources could be opened in this run (see the warning at the top). All numbers are illustrative or assumptions.

## Further reading (not consulted in this run)
- "Clash of Clans – Time Monetization Formulas Demystified", Game Developer (article found via search, not opened).
- Unity, "How to design a game economy that supports IAP, hybrid, and D2C transactions" (guide found via search, not opened).
- Xsolla blog, "Player motivations to purchase time saving" (found via search, not opened).
- Previous entries: [Energy Systems](../2026-12-12-energy-system-cap-regen/), [Upgrade Cost Curves](../2026-12-17-upgrade-cost-curves/).
