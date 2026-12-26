# Growth Accounting: Splitting MAU into New, Retained, Resurrected & Churned

> ⚠️ Partly sourced: most article pages (Medium, Sequoia, Amplitude, Productboard, TheVentureCity, bytepawn) were blocked by this run's network policy. The three sources I could read are GitHub code pages by the authors of the method or its community ports. They support the definitions and formulas. They contain **no benchmarks**, so this entry gives no target quick-ratio number. Every number in the example is illustrative.

## What
Growth accounting breaks a change in active users into its flows. Each period's actives are **new** (first period ever active), **retained** (also active in the prior period) or **resurrected** (inactive in the prior period but active at some earlier time). Users who were active last period and are not active now are **churned**. The method is linked to Jonathan Hsu's "Diligence at Social Capital" essays. The SQL gist that commenters tie to those essays encodes two identities [1][2]:

```
active(t)   = retained(t) + new(t) + resurrected(t)
active(t-1) = retained(t) + churned(t)
=> net change = new + resurrected − churned
```

The **quick ratio** sums up the balance as `(new + resurrected) / churned` [3]. Above 1, the game grows. Below 1, churn outpaces inflow.

## Why it matters
Picture two match-3 games, each with about 11k MAU and growing a few percent a month. A headline MAU chart can't tell them apart. Growth accounting can. Game A buys 4,500 installs a month and keeps about 55% of last month's players. Game B gets 1,500 installs a month and keeps about 85%. Game A depends on UA spend: in the illustrative model below, pausing UA for one month would cut its MAU by roughly 40%. Game B has a durable core. For a PM, the split shows which lever drives growth (UA, retention, or win-back via resurrection) and which lever you are actually changing when you ship a feature.

## How it works
1. **Choose the period**: monthly is the classic view [1]. The same logic applies to daily or weekly actives, and to rolling windows. TheVentureCity's code defaults to rolling 28-day windows and computes a quick ratio for each day [3].
2. **Classify each user** by comparing their activity in this period with the prior period and with their first active period [1][2]. Here is the state table:

| active t−1 | active t | ever active before t−1? | state |
|---|---|---|---|
| no | yes | no | new |
| yes | yes | – | retained |
| no | yes | yes | resurrected |
| yes | no | – | churned |

3. **Derive ratios**: quick ratio = `(new + resurrected) / churned` [3]. Gross retention = `retained / active(t−1)`. Resurrected share of inflow = `resurrected / (new + resurrected)`.
4. **Revenue version**: the same split works for payer revenue. It adds *expansion* (a user spends more than last period) and *contraction* (spends less). Revenue quick ratio = `(new + resurrected + expansion) / (churned + contraction)` [2][3].

## Example
`growth_accounting.py` takes an ordered dict of `period → set(user_ids)` and returns one row per period: the four states, net change, quick ratio, gross retention and resurrected share. Assertions check both identities on every row, so a bad join or duplicate IDs fail loudly. `simulate()` is a toy model (illustrative). It adds a fixed number of installs each month, keeps each active user with probability `keep_rate`, and brings each lapsed user back with probability `return_rate`.

Running `python3 growth_accounting.py` prints both games (illustrative inputs). By M6 they have similar MAU: 11,960 for A and 11,337 for B. A's quick ratio is about 1.1 with 56% gross retention, and it churns about 5,000 users a month. B's quick ratio is about 1.25 with 85% gross retention, and it churns about 1,600. Both games show a quick ratio above 1, but A needs three times the installs to get there. Read gross retention next to the quick ratio, not just the ratio alone. Run the tests with `python3 -m unittest test_growth_accounting.py`. They cover the state definitions, the zero-churn case, net change equalling the change in actives, and the fact that QR > 1 holds exactly when actives grow.

## Pitfalls
- **Ratio hides scale.** In the example, A and B have similar quick ratios but very different churn volumes. Report the raw counts too.
- **Window choice changes the answer.** Monthly buckets count a user who plays on 31 Jan and 1 Feb as retained. They count a user who plays every 5 weeks as churned, then resurrected. Pick the window to match your game's natural play frequency, and keep it fixed.
- **"New" depends on identity.** A reinstall on a new device, or a guest account that later logs in, can show up as "new" when it is really a resurrection. That inflates UA's apparent contribution. The Hsu SQL notes that you can swap first activity for registration date [1].
- **Resurrection inflows are often campaign-driven.** A big win-back push or a seasonal event lifts resurrected users for one period, and many of them churn again the next. Track the next period's retention of resurrected users separately.
- **Undefined at zero churn**: the code returns `None` in that case, as TheVentureCity's returns NaN [3].
- **No universal target.** I could not open any benchmark source in this run. Compare a game against its own history and its genre peers, not against a rule of thumb.

## Takeaways
- Net change in actives = new + resurrected − churned. Every MAU chart should come with this split.
- A quick ratio above 1 means growth, but pair it with gross retention and raw churn to see whether the growth depends on UA.
- Fix the window and the user-identity rules before trending the numbers. Both change the split more than most features do.

## Sources
1. "growth_accounting_and_ltv.sql" (fork of hsurreal's gist), alysonla, GitHub Gist, 2016. https://gist.github.com/alysonla/73507d7029a87ce19437
2. Growth accounting / MRR accounting / LTV SQL, hsurreal, GitHub Gist (a commenter links it to Hsu's Social Capital essays), comments from 2016–2020. https://gist.github.com/hsurreal/4062f2639d4bb6fab6fb
3. "Startup Metrics and Growth Accounting" repository (README and `growth_accounting.py`), dksmith01 / TheVentureCity, GitHub, year not stated. https://github.com/dksmith01/TheVentureCity (code: https://github.com/dksmith01/TheVentureCity/blob/master/growth_accounting.py)

## Further reading (not consulted: found in search, but blocked in this run)
- Jonathan Hsu, "Diligence at Social Capital Part 1: Accounting for User Growth" and "Part 2: Accounting for Revenue Growth", Medium (The Startup), 2015.
- Sequoia Capital, "Measuring Product Health".
- Amplitude, "How to Analyze the Health of Your App's Product-Market Fit Through Growth Accounting".
- TheVentureCity, "Quick ratio as a shortcut to understand product growth" and "Rolling quick ratios for product decision making".
