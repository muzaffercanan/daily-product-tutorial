# Event Milestone Tiers: Setting Point Thresholds from Target Completion Rates

## What
Most LiveOps events (a "Treasure Hunt" in a match-3, a "Raid Week" in a mid-core RPG) use a **milestone track**: collect event points and unlock rewards at fixed thresholds (Bronze → Legend). Designers often pick thresholds by gut feel, such as "500, 1,000, 2,500, 5,000". A better method starts from the **completion rate you want** for each tier, for example 80% of participants reach Bronze and 3% reach Legend. Then read the thresholds off the **points distribution from the last run of the event**, adjust them for anything that changes this run, and round them to numbers players like.

## Why it matters
Thresholds control both engagement and cost. Picture a match-3 that runs a weekend event. If Bronze is too hard, casual players see no progress in their first session and stop playing the event, and the event's DAU lift disappears. If Legend is too easy, a quarter of players claim the top reward. That cheapens it, kills the chase for whales, and drains your hard-currency economy. Gut-feel thresholds tend to fail both ways because event scores are **heavy-tailed**. The median player might score 800 points while the top 3% score 5,000 or more, so evenly spaced or doubling thresholds rarely match how many players actually reach each tier.

## How it works
1. **Define tier targets** as shares of *participants* (players who scored at least 1 point), strictly decreasing: `80%, 50%, 25%, 10%, 3%`.
2. **Take the score distribution** from the last comparable event (same length, same segment).
3. **Apply a growth factor** for known changes, such as a new booster, a longer event, or more point sources: `adj_score = score × growth`.
4. **Threshold = the (1 − target) quantile** of the adjusted scores. Reaching a tier means `score ≥ threshold`.
5. **Round to 2 significant figures** (1,734 → 1,700) and force the thresholds to increase strictly.
6. **Price the event:** `payout per participant = Σ actual_reach_i × reward_i`.

```
participants ▕████████████████████████████████████████ 100%
Bronze  380  ▕████████████████████████████████         80%
Silver  880  ▕████████████████████                     50%
Gold   1700  ▕██████████                               25%
Plat   3100  ▕████                                     10%
Legend 5700  ▕█                                         3%
```

Notice the spacing. Each step in reach (80→50→25→10→3) takes roughly **twice the points** of the previous one. With a lognormal score distribution, doubling thresholds come out naturally. Evenly spaced thresholds would not.

## Example
`event_tiers.py` simulates 20,000 participants with lognormal scores (median about 800). It then calls `set_thresholds(points, TIERS, growth=1.10)`, which assumes that this run's new booster makes points about 10% easier to earn. For each tier, the function:
- takes a linear-interpolated `quantile` at `1 − target_reach`,
- rounds the result with `nice_round` and bumps it by 1 if needed so each tier stays above the previous one (this matters when many players share the same score),
- recounts the **actual** reach after rounding and multiplies it by the tier's gem reward.

Output:

```
Tier       Points  Target  Actual  Gems/part
Bronze        380     80%   79.8%        8.0
Silver        880     50%   50.2%       10.0
Gold         1700     25%   25.3%       10.1
Platinum     3100     10%   10.2%        8.2
Legend       5700      3%    2.9%        4.4
Expected payout: 40.7 gems per participant (814,710 gems for 20,000 participants)
```

You can compare the 40.7 gems per participant against your economy budget before the event ships. Run the tests with `python3 -m unittest -v test_event_tiers`. They check quantiles, rounding, accuracy within 3 points of each target, the growth effect, input validation, and tie handling.

## Pitfalls
- **Survivorship in the base data.** The last event's scores already reflect its *own* thresholds. Players often stop just after claiming a tier, so scores cluster right above old thresholds. Smooth the data or use several past events.
- **Wrong denominator.** Targets based on *DAU* and targets based on *participants* give very different numbers. Choose one, and report the event's participation rate separately.
- **One track for everyone.** Whales and new players have score distributions that differ by orders of magnitude. Mature LiveOps teams set thresholds **per segment** (by level band or spend tier), or they scale point earn rates.
- **Ignoring growth.** New content, longer events, or a points-doubler offer inside the event all shift the curve to the right. If you don't adjust for them, Legend ends up handing out 3× the planned gems.
- **Paid accelerators.** If players can buy points, the top tiers are partly a monetization lever. Model payer and non-payer scores separately.

## Takeaways
- Start from **target reach per tier**, then derive point thresholds from real score quantiles.
- Heavy-tailed scores mean thresholds should grow **roughly geometrically**, not evenly.
- Always recompute actual reach after rounding and **price the payout** against your currency budget before launch.

## Further reading
- *Game Analytics: Maximizing the Value of Player Data*, Seif El-Nasr, Drachen & Canossa (eds.), Springer, 2013
- *Free-to-Play: Making Money from Games You Give Away*, Will Luton, 2013
- Deconstructor of Fun, blog and podcast analyses of LiveOps event design in top-grossing mobile games
- GDC talks on LiveOps and event design (GDC Vault), e.g. talks from King, Supercell and Playrix teams
