# Payer Concentration: Measuring Whale Dependency with Top-Share, Gini & Whale Shock

## What
**Payer concentration** describes how unevenly revenue is spread across a game's paying players. A few numbers capture it: the **top-X% share** (what share of revenue the top 1% or 10% of payers bring in), the **Gini coefficient** of spend (0 = every payer spends the same, close to 1 = one payer pays for almost everything), and **whale shock** (the share of revenue you lose if your N biggest spenders stop paying). It also gives you data-driven **minnow / dolphin / whale** segments: thresholds come from spend rank, not from round numbers someone picked years ago.

## Why it matters
Two games can both make $30k a month and still be very different businesses. A casual match-3 with wide, shallow spend can absorb a bad week from any single player. A mid-core 4X game where the top 1% pays 40% of revenue is **fragile**. If ten guild leaders quit after an alliance drama, the monthly number drops by a quarter, and no A/B test explains why. Concentration tells the PM:
- **How noisy revenue metrics are.** Concentrated spend makes ARPDAU tests need far more users, or capped and winsorized metrics.
- **Where to invest.** Whale VIP care, alliance health and high-tier offers matter more in concentrated games. Broadening conversion through starter packs and ads matters more in flat ones.
- **Risk.** Product teams and finance both want to know how much of the run-rate depends on a few dozen people.

## How it works
Sort 30-day spend per payer in ascending order: `x_1 ≤ … ≤ x_n`.

| Metric | Formula | Rough read |
|---|---|---|
| Top-X% share | Σ top ⌈X·n⌉ spends / Σ all | top 10% > 60% → whale-driven |
| Gini | `2·Σ i·x_i / (n·Σx) − (n+1)/n` | < 0.5 flat · 0.5–0.7 typical F2P · > 0.7 concentrated |
| Whale shock(N) | Σ top N spends / Σ all | > 20% for N=10 → key-person risk |

Rank-based segments (defaults: whales = top 10%, dolphins = next 30%, minnows = rest):

```
spend rank:  [■■■■ whales 10% ][■■■■■■■■■■ dolphins 30% ][········ minnows 60% ]
revenue:     [■■■■■■■■■■■■■■■■■■■■ 67% ][■■■■■ 19% ][■■■ 14% ]   (mid-core)
```

Each segment's **entry threshold** (its lowest spend) is the number to use for targeting, e.g. "VIP offers for anyone above $8.13 in the last 30 days".

## Example
`payer_concentration.py` simulates 5,000 payers per game. Spend follows a Pareto distribution, capped at $5,000. A lower `alpha` gives a fatter whale tail. The script prints the concentration report for each game:

| Game | Gini | Top 1% | Top 10% | Lose top 10 payers |
|---|---|---|---|---|
| Casual match-3 (α=1.6) | 0.44 | 16% | 40% | −8.5% |
| Mid-core 4X (α=1.1) | 0.71 | 41% | 67% | −27.8% |

`segment()` returns the count, revenue share, ARPPU and entry threshold for each tier. `whale_shock()` computes the churn stress test. The tests check that Gini is 0 when everyone spends the same and (n−1)/n when one payer pays everything, that segments add up to 100% of payers and revenue, and that a fatter tail always scores as more concentrated. Run `python3 payer_concentration.py` and `python3 -m unittest test_payer_concentration`.

## Pitfalls
- **Payers only vs. all users.** Gini over all users (mostly zeros) mixes conversion with concentration. Track conversion separately and compute concentration over payers.
- **Window length.** A 7-day window looks more concentrated than a lifetime window because one big purchase dominates. Keep the window fixed when you compare games or periods.
- **Fraud and refunds.** A single chargeback abuser can look like your biggest whale. Use net revenue after refunds.
- **Fixed dollar tiers.** "Whale = $100+" means nothing across games, regions or years. Rank-based cuts stay comparable.
- **Concentration is not bad by itself.** It is a risk measure. Reducing it by nerfing high-end offers usually lowers revenue. Broadening the base is the healthier fix.

## Takeaways
- Report **top 1% / top 10% share and Gini** next to ARPPU. Averages hide whale dependency.
- Use **whale shock** to size key-person risk, and justify VIP or community management when it is large.
- Define segments **by spend rank** and target offers by each segment's entry threshold.

## Further reading
- *Free-to-Play: Making Money from Games You Give Away* — Will Luton.
- Corrado Gini, "Variabilità e mutabilità" (1912), the origin of the Gini coefficient. See also any econometrics text on Lorenz curves.
- Deconstructor of Fun blog/podcast, articles on payer segmentation in mid-core and 4X games.
