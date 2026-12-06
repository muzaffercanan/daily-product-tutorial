# A/B Test Planning: Sample Size, MDE & Runtime for a D7 Retention Test

## What
Before launching an experiment, a game PM has to answer one question: **how long does this test need to run before its result means anything?** The answer depends on four inputs: the **baseline rate** (e.g. D7 retention = 18%), the **minimum detectable effect (MDE)**, which is the smallest lift worth detecting, the **significance level α** (false-positive risk, usually 5%), and the **power** (chance of detecting a real effect of that size, usually 80%). Combine these with your daily install volume and you get a **sample size per arm** and a **calendar runtime**. Fix the runtime first instead, and you get the smallest MDE the test can detect.

## Why it matters
Say a mid-core RPG gets 6,000 organic installs a day, and the team wants to test a new hero-unlock pacing on half of them. Without a plan, there are two common ways this goes wrong:
- **Underpowered tests.** The test runs "for a week", shows +0.6 pp D7 with p = 0.3, and gets labelled "no effect". The test could never have detected a lift that small, so a good change gets thrown away.
- **Peeking and calling it early.** Someone checks the dashboard every day and ships on the first green day. This inflates the false-positive rate well above 5%.

A plan agreed before launch fixes the stopping rule in advance and sets expectations with stakeholders: *"We can detect +1 pp or larger in 28 days. Anything smaller needs a bigger test."*

## How it works
Two-sided two-proportion z-test, players per arm:

```
        ( z₁₋α/₂·√(2·p̄(1−p̄))  +  z₁₋β·√(p₁(1−p₁) + p₂(1−p₂)) )²
  n  =  ────────────────────────────────────────────────────────      p̄ = (p₁+p₂)/2
                            (p₂ − p₁)²
```

- n scales with **1 / MDE²**. Halving the MDE needs about **4×** as many players.
- **Enrollment days** = n ÷ (installs/day × traffic share ÷ arms). Round this up to **whole weeks** so both arms see the same weekday/weekend mix. Weekend installs retain differently.
- **Total runtime** = enrollment + **metric window**. The last player enrolled needs 7 more days before their D7 can be read.

```
day 0 ───── enrollment (whole weeks) ─────┤──── +7 maturation ────┤ read result
```

## Example
`ab_planner.py` provides four functions:
- `sample_size_per_arm(p_base, lift_abs)` implements the formula above, using `statistics.NormalDist` for the z-scores.
- `power_at_n(...)` runs the formula in reverse to give the power for a given n. The tests use it to check that n gives 80% power.
- `runtime_days(...)` converts n into enrollment days (rounded up to whole weeks) plus the D7 maturation window.
- `mde_for_n(...)` bisects on the lift to find the smallest effect detectable at a fixed n.

Output for the RPG scenario (50% of 6,000 installs/day, 2 arms → 1,500 players per arm per day):

```
     MDE    rel     n/arm  enroll  total
   2.0pp  11.1%     6,039      7d    14d
   1.0pp   5.6%    23,668     21d    28d
   0.5pp   2.8%    93,680     63d    70d

14-day window -> 21,000/arm -> MDE = 1.06pp
```

The ±0.5 pp test would take 10 weeks, which is longer than the next content update, so it isn't feasible. The usual way out is to raise the traffic share or accept a 1 pp MDE. `test_ab_planner.py` checks a textbook value (10%→12% ≈ 3,841/arm), the 4× scaling, the power and MDE round trips, week rounding, and input validation.

Run: `python3 ab_planner.py && python3 -m unittest -v`

## Pitfalls
- **Absolute vs. relative MDE.** "+5% lift" can mean +5 pp or +5% of 18% (= 0.9 pp). These lead to very different sample sizes, so write down which one you mean.
- **Revenue metrics aren't proportions.** ARPU is heavy-tailed because whales drive variance, so this formula underestimates n badly. Use the variance of the actual revenue data, cap outliers (winsorize), or test payer conversion instead.
- **Multiple arms and metrics.** Three variants against control, judged on five KPIs, means many chances for a false positive. Correct α (e.g. Bonferroni) and name **one** primary metric up front.
- **Novelty effects.** A shiny new feature can boost early cohorts and then fade. Short tests that only measure D1 overstate the long-term lift.
- **Network effects.** In guild or PvP games, treated and control players interact, which violates independence. Randomize by cluster (guild or server) when that matters.

## Takeaways
- Decide the MDE, α, power, and stopping date **before** launch. Never stop a test because it looks good on one day.
- Sample size grows with 1/MDE², and D7 metrics add 7 days on top of enrollment, so real runtimes are longer than people expect.
- When the required runtime is too long, turn the question around: report the **MDE you can afford** and decide whether a change that small is worth testing.

## Further reading
- Ron Kohavi, Diane Tang & Ya Xu — *Trustworthy Online Controlled Experiments* (Cambridge University Press, 2020)
- Evan Miller — "How Not To Run an A/B Test" (blog essay on peeking) and his online sample size calculator
- Jacob Cohen — *Statistical Power Analysis for the Behavioral Sciences* (1988)
