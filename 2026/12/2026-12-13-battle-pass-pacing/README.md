# Battle Pass Pacing: XP per Tier, Completion Rate & Tier-Skip Revenue

## What
A battle pass sells a track of rewards (typically 30–100 tiers) that players unlock by earning XP during a fixed season. **Pacing** is the choice of how much XP each tier costs relative to how much XP real players earn per day. It decides who finishes the pass, when they finish, and how many players end the season a few tiers short and pay to "skip" the rest. Pacing is the most important lever in battle-pass design. 

## Why it matters
Picture a mid-core squad shooter with a $9.99 premium pass, 50 tiers and a 6-week season. Players buy the pass partly as a promise: "if I play normally, I'll get the legendary skin at tier 50."
- **Too fast:** whales finish in week 2 and have no reason to log in, and the next season's pass feels like a weaker deal.
- **Too slow:** most buyers miss the final reward. They feel cheated, refund requests and negative reviews go up, and next-season pass conversion falls.
- **Just right:** the median engaged payer finishes about a week early. A visible group of near-miss players buys a few tier skips. Casual buyers still reach the mid-pass rewards they cared about.

## How it works
Model the payers as segments, each with a pace:

```
season_xp(seg)  = season_days × (days_per_week / 7) × xp_per_active_day
final_tier(seg) = min(tiers, season_xp // xp_per_tier)
days_to_finish  = tiers × xp_per_tier / (days_per_week/7 × xp_per_day)
```

Then sum over segments:

| Output | Formula |
|---|---|
| Completion rate | Σ share of segments with `final_tier == tiers` |
| Tier-skip $/owner | Σ share × propensity × missing_tiers × skip_price, only when `missing ≤ skip_window` |

To pick the XP per tier, reverse the formula for a target segment and leave a buffer:

```
xp_per_tier = (season_days − buffer) × days_per_week/7 × xp_per_day / tiers
```

```
tier 50 ┤                ●━━ core finishes day 35 (buffer 7d)
        │           ╱
        │      ╱          ← casual payers stall ~tier 29
tier  0 ┼──────────────────────────── day 42 (season end)
```

## Example
`battle_pass.py` defines three premium-owner segments: hardcore (20%, 6.5 days/week), core (45%, 5 days/week) and casual (35%, 3 days/week). It then tests four XP-per-tier values on a 50-tier, 42-day pass:

| XP/tier | Completion | Skip $/owner | Read |
|---|---|---|---|
| 550 | 65% | $0.00 | Core finishes on day 35. Healthy |
| 700 | 20% | $0.47 | Core ends 3 tiers short. Skip revenue, but 45% of buyers feel short-changed |
| 1000 | 20% | $0.00 | Core is 17 tiers short. Too far to buy skips; they just churn |
| 1200 | 0% | $0.35 | Nobody finishes. Only hardcore players buy skips |

`xp_per_tier_for_target()` solves for the 7-day buffer, which gives 550 XP for the core segment. The tests check the tier cap, the skip-window logic, the shares-must-sum-to-one check, and that the solved value really gives the buffer.

Run it: `python3 battle_pass.py` and `python3 -m unittest -v test_battle_pass`.

## Pitfalls
- **Using averages:** mean XP/day is skewed upward by whales. Build segments from the payer XP distribution (percentiles), not one mean player.
- **Optimizing skip revenue alone:** the 700-XP row "earns more", but it breaks the promise for the biggest payer segment. Count next-season pass conversion as a cost.
- **Ignoring non-linear sources:** weekly challenges, XP boosts and catch-up mechanics change late-season pace. Model them before the flat curve.
- **Modelling free players with payer pace:** payers play more. Free-track pacing needs its own segments.
- **Changing pacing mid-season:** players notice. Use catch-up XP or bonus weekends instead of silently changing tier costs.

## Takeaways
- Set XP per tier so the **median engaged payer finishes about a week early**, then check what happens to casual and hardcore payers.
- Tier skips come mostly from players **a few tiers short**. Players far behind don't buy; they churn.
- Treat the pass's completion rate as a **trust metric** that predicts next season's conversion, not only as a revenue lever.

## Further reading
- Deconstructor of Fun (Michail Katkoff et al.): battle pass deconstructions of Fortnite, Clash Royale and others
- GDC Vault: talks on season/battle pass design and LiveOps
