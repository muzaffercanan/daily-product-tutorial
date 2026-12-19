# Daily Login Calendars: Strict Streak vs. Grace Day vs. Cumulative

## What
A daily login calendar pays a reward every day a player opens the game, usually ramping toward a big "jackpot" on day 7 (or day 28). The key design decision is **what happens when a player misses a day**. A *strict streak* resets them to day 1; a *grace* calendar forgives one miss per cycle; a *cumulative* calendar never resets — the next login just claims the next slot. That single rule decides how much currency you give away, who ever sees the jackpot, and whether the calendar creates *pressure to return* (loss aversion) or merely *rewards* returning. This entry models the three rules exactly so you can price them before shipping.

## Why it matters
Take a casual match-3 with a 7-day calendar ending in 1,000 coins (≈ 1–2 boosters). Core players (log in 90% of days) hit the jackpot under any rule. But your largest segment — "regulars" at ~65% — reaches the jackpot only 37% of the time under a strict streak versus 100% under cumulative. Strict streaks feel punishing to them (a missed Sunday wipes progress, a classic churn trigger), while cumulative calendars nearly double the coin faucet without changing behaviour at all. A grace day is the usual middle ground — and the question a PM must answer is whether the extra logins a streak *causes* are worth its cost and its frustration.

## How it works
State = (calendar position, grace used). Each day the player logs in with probability `q`:

```
q = p                       (cumulative, or no streak yet)
q = p + streak_bonus        (strict/grace with pos > 0: something to lose)

login:  claim calendar[pos]; pos += 1 (after day 7 -> pos = 0, grace refills)
miss:   strict     -> pos = 0
        grace      -> first miss in cycle keeps pos, second resets
        cumulative -> pos unchanged
```

Because the chain is small we propagate the whole probability distribution day by day — no Monte Carlo noise. Useful closed form for sanity checks: under a strict streak, P(jackpot within the first 7 days) = `p^7` (0.65^7 ≈ 4.9%).

Output for a 28-day window (no streak bonus):

| Segment (p) | Policy | Coins | Coins/login | P(jackpot) |
|---|---|---|---|---|
| regular (0.65) | strict | 1,716 | 94 | 37.1% |
| regular (0.65) | grace | 2,203 | 121 | 60.9% |
| regular (0.65) | cumulative | 3,695 | 203 | 100% |
| casual (0.35) | strict | 560 | 57 | 0.9% |
| casual (0.35) | cumulative | 1,802 | 184 | 90.8% |

## Example
`login_calendar.py` defines the calendar and `simulate(p, policy, days, streak_bonus)`, which returns expected logins, currency paid, jackpots claimed and the probability of having reached the jackpot at least once. `compare(segments)` blends results across segments weighted by their share of DAU. The demo uses a 25/45/30 core/regular/casual mix:

- Without a behavioural effect, all three rules produce **identical logins (17.4 per 28 days)** — cumulative just pays 73% more coins than strict (3,504 vs 2,028).
- With a `streak_bonus` of +5 pp (players are 5 pp more likely to return while holding a streak), strict and grace gain ~1 login per player per month; grace gets the most logins (18.38) because its streak survives longer, so the bonus applies on more days.

Run it: `python3 login_calendar.py`; tests: `python3 -m unittest -v test_login_calendar`.

## Pitfalls
- **Assuming the streak causes retention.** Players with long streaks retain better because they were already engaged. Measure `streak_bonus` with an A/B test of the rule itself, not by comparing streak holders with non-holders.
- **Forgetting the economy cost.** A cumulative calendar silently becomes one of your biggest soft-currency sources; feed its expected payout into your sink/source model.
- **Jackpot no one sees.** If casuals have ~1% jackpot odds, the "hook" reward is invisible to the segment that needs it most. Check P(jackpot) per segment, not on average.
- **Reset frustration.** Hard resets create churn moments; a paid "streak restore" monetizes that frustration — handle with care.
- **Day boundaries.** Use the player's local midnight plus a buffer, or night owls lose streaks unfairly.

## Takeaways
- The miss rule, not the reward list, determines who reaches the jackpot and how much currency you mint.
- A streak only earns its cost if it creates *incremental* logins; without that, it just pays engaged players less.
- Grace days usually win: most of the loss-aversion pull, far less punishment for mid-engagement players.

## Further reading
- Nir Eyal, *Hooked: How to Build Habit-Forming Products* (variable rewards and investment).
- Daniel Kahneman & Amos Tversky, "Prospect Theory: An Analysis of Decision under Risk" (1979) — the basis of loss aversion.
- Duolingo's public engineering/product blog posts on streaks and streak freezes.
