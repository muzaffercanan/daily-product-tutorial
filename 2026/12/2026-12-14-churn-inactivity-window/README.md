# Defining Churn: Choosing the Inactivity Window from Return Rates

## What
Every retention dashboard, churn model and win-back campaign depends on one quiet decision: **after how many days without a session do we call a player "churned"?** Pick it too short and you label players who are merely on a weekend break, then pay them comeback rewards they didn't need. Pick it too long and you notice churn weeks after you could have acted. The data-driven way is to measure, for each candidate window *k*, the share of players who were idle *k* days and **still came back on their own** within a follow-up horizon — the *false-churn rate* — and choose the smallest *k* where that rate falls below an agreed threshold (e.g. 10%).

## Why it matters
Imagine a casual match-3 with a "We miss you!" campaign: players flagged as churned get a push plus 50 free gems. With a 3-day window, ~72% of flagged players would have returned anyway — most of the gems are pure cannibalization, and the campaign's "uplift" looks great only because the targeted group was going to come back. With a 30-day window the free gems arrive long after the player has uninstalled. The same definition also labels churn-prediction models and reactivation KPIs. Genre matters: a daily-habit idle game may settle on 7 days, a mid-core strategy game with weekly guild wars on 14–21, a seasonal puzzle game even longer.

## How it works
For each player, split their timeline into **idle gaps** (consecutive days without a session).

```
day:      0  1  2  3  4  5  6  7  8  9 ... 20 ...      89 (obs end)
active:   X  X  .  .  .  X  .  .  .  . ...  X  . . . .  .
gaps:          [ 3 idle ]   [ 14 idle  ]      [ trailing, censored ]
```

For a window *k* and horizon *H*:

| Gap type | Counts as | Condition |
|---|---|---|
| Completed gap `g >= k` | **returned** | `g < k + H` |
| Completed gap `g >= k` | not returned | `g >= k + H` |
| Trailing (still open) gap `t` | not returned | `t >= k + H` |
| Trailing gap `k <= t < k + H` | **excluded** | outcome unknown (censored) |

`false_churn(k) = returned / (returned + not_returned)`

Then: `churn_window = min k such that false_churn(k) <= threshold`.

Excluding censored gaps matters: if you counted recent lapsers as "not returned", the false-churn rate would look artificially low and you'd pick a window that is too short.

## Example
`churn_window.py` simulates 3,000 players over 90 days. Each player has a base daily play probability (Beta(2,3)) that decays geometrically with every idle day. `idle_gaps()` splits activity into completed and trailing gaps, `return_rate_after_idle()` applies the table above, and `pick_window()` scans k = 1..30 and returns the first window meeting the target. Output (excerpt):

```
idle k | return rate | episodes
     1 |       88.6% |    21866
     3 |       72.3% |     8674
     7 |       41.1% |     3859
    14 |       12.0% |     2475
    15 |        9.8% |     2402  <- churn window
```

So in this cohort, "15 consecutive idle days" is the earliest point where fewer than 1 in 10 flagged players would return unaided. `test_churn_window.py` covers gap splitting, a hand-computed rate with a censored gap, the empty case, and that the chosen window is the smallest meeting the target. Run `python3 churn_window.py` and `python3 -m unittest test_churn_window`.

## Pitfalls
- **Ignoring censoring.** Recent lapsers haven't had time to return; counting them as churned biases the window short.
- **One window for everyone.** Payers, whales and new installs behave differently; compute per segment (a D3 install idle 5 days is far more "gone" than a 200-day veteran).
- **Horizon too short.** If *H* is shorter than your content cadence (e.g. monthly events pull players back), you'll undercount natural returns.
- **Session vs. login definition.** A background push-open that counts as a "session" will shorten gaps artificially — define activity as a meaningful action.
- **Drift.** Re-run after big LiveOps changes; a new weekly event can raise natural return rates.

## Takeaways
- The churn window is a business threshold on the **false-churn rate**, not a convention like "7 days".
- Handle right-censored (still-open) gaps explicitly, or your window will be too short.
- Use the same definition for win-back targeting, churn-model labels and reactivation KPIs — and segment it.

## Further reading
- Peter Fader & Bruce Hardie — work on "Buy 'Til You Die" (BG/NBD) models for non-contractual customer churn.
- Ron Kohavi, Diane Tang & Ya Xu — *Trustworthy Online Controlled Experiments* (for measuring win-back campaign incrementality).
- Michail Katkoff — *Deconstructor of Fun* articles on retention and re-engagement in mobile games.
