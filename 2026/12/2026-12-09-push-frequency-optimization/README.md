# Push Notification Frequency: Incremental Returns vs. Opt-Out Cost

## What
Re-engagement push notifications are one of the cheapest retention levers in a mobile game, but they spend something: each push gives some players a reason to come back and annoys others into turning notifications off (or uninstalling). The **opted-in audience is an asset**, and push frequency decides whether you earn from it or burn it. This entry measures the real effect of a push with a **no-push holdout**, then models how much **more pushes per day** add, net of **diminishing returns** and **fatigue-driven opt-outs**, over a chosen horizon.

## Why it matters
An idle game sends one "your vault is full!" push a day to lapsed players (3+ days inactive). The CRM team wants three a day because the open-rate dashboard shows every extra push getting opens. Opens are not the same as **incremental returns**: many of those players would have come back anyway. Extra pushes also raise the opt-out rate, which quietly shrinks the audience for every future event, season launch and win-back campaign. A 7-day test will usually say "send more". Over a quarter the answer is often the opposite.

## How it works
**1. Measure incrementality with a holdout.** Randomly hold back pushes from part of the audience:

```
lift = return_rate(treatment) − return_rate(holdout)
SE   = sqrt(p_t(1−p_t)/n_t + p_h(1−p_h)/n_h)        95% CI = lift ± 1.96·SE
```

**2. Model frequency.** With `k` pushes per day:

```
daily_lift(k)  = r1 · (1 + d + d² + … + d^(k−1))        diminishing returns, decay d
optout(k)      = h0 · (1 + f·(k−1))                      per-push opt-out rises with frequency
reach_{t+1}    = reach_t · (1 − optout(k))^k
sessions       = Σ_t reach_t · daily_lift(k)
```

```
 more pushes ──▶ lift today ▲ (but flattening)
             └─▶ opt-outs ▲ ──▶ smaller audience ──▶ less lift every day after
```

The best `k` is the one that maximizes **total incremental returns over the horizon you care about**, not today's returns.

## Example
`push_frequency.py` has `holdout_lift()` for the test readout, a `PushModel` dataclass (first-push lift, decay, base opt-out, fatigue) and `simulate()`/`best_frequency()`, which compare k = 0…6 pushes/day. The demo reads a 14-day holdout test (60k vs. 60k lapsed players: 7.70% vs. 5.90% returned), which gives a **1.80pp lift (95% CI 1.52–2.08pp)**. It then plugs that into the model for 200k opted-in players:

```
Horizon 7 days:   best k = 4  (44.6k incremental returns, 73% reach left)
Horizon 90 days:  best k = 2  (299.6k, 31.5% reach left)
                       k = 1  (272.5k, 69.7% reach left)
                       k = 4  (162.1k,  1.7% reach left)
```

At 7 days the model says send 4 a day, while at 90 days that plan wrecks the channel. Even at the 90-day optimum, k = 2 adds only ~10% more returns than k = 1 and loses more than twice as much audience. That audience has value the model doesn't count, such as the next season launch. Run `python3 push_frequency.py`. The tests (`python3 -m unittest test_push_frequency`) check the CI behavior, the geometric-series lift, a one-day hand calculation, and that a longer horizon never favors more pushes.

## Pitfalls
- **Open rate ≠ impact.** Always use a holdout. Without one you credit pushes for players who were returning anyway.
- **Short tests reward spam.** Opt-out damage builds up slowly, so a 7-day A/B test favors high frequency. Run frequency tests for weeks and track opt-in rate and uninstalls as guardrails.
- **Closed-pool simplification.** The model ignores new players entering the lapsed pool and natural churn. Treat its output as a ranking of options, not a forecast.
- **Audience is not uniform.** Payers, recently lapsed and long-dormant players react very differently. Fit `r1` and opt-out per segment, and cap frequency per user rather than per campaign so LiveOps and CRM pushes don't stack.
- **Platform rules.** iOS requires explicit opt-in (and Android 13+ does too), so a lost opt-in is expensive to win back. Time-of-day and content relevance often matter more than count.

## Takeaways
- Measure push value as **incremental returns vs. a holdout**, never as opens.
- Treat opt-ins as a depleting asset: each push spends some of it, and the cost shows up weeks later.
- Pick frequency by maximizing value over a **long horizon**. The short-term optimum is usually too aggressive.

## Further reading
- *Game Analytics: Maximizing the Value of Player Data* — Seif El-Nasr, Drachen & Canossa (Springer, 2013).
- Kohavi, Tang & Xu — *Trustworthy Online Controlled Experiments* (Cambridge University Press, 2020), chapters on long-term effects and guardrail metrics.
- Deconstructor of Fun — blog and podcast, CRM and re-engagement discussions for mobile games.
