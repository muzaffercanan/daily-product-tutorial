# Peeking at A/B Tests: Why Daily Checks Inflate False Positives, and the mSPRT Fix

> ⚠️ Not fully sourced: in this run the web pages I tried (evanmiller.org, arxiv.org, blog.acolyer.org) could not be opened because the session's network blocked them. Web search worked, but its result snippets are not pages I read, so nothing appears under **Sources**. Every number below comes from the simulation in this folder, is standard textbook statistics, or is labelled `(assumption)`. Check this entry against the further reading before relying on it.

## What
**Peeking** means looking at a running A/B test's p-value again and again (every morning, say) and stopping the first time it drops below 0.05. A classic fixed-horizon z-test promises a 5% false-positive rate only if you look **once**, at a sample size you chose in advance. Each extra look is one more chance for random noise to cross the line, so the real false-positive rate climbs well above 5%. **Sequential tests** are built to be checked continuously. The best known is the *mixture sequential probability ratio test* (mSPRT) behind "always-valid p-values" (Johari, Pekelis & Walsh; see further reading). They keep the error rate at α no matter when you stop, but you need more data to detect the same effect.

## Why it matters
Say you test a new starter-pack offer screen in a match-3 game: 4% baseline conversion, 500 new users per arm per day, 14 days planned (illustrative). By day 3, the producer sees "p = 0.03, +18%!" on the dashboard and wants to ship. Stopping like that makes many "winners" pure noise. Those wins get shipped and stacked, and revenue never moves as predicted.

## How it works
Under H0 (no real difference) the z-statistic wanders like a random walk. A fixed test asks: *is it outside ±1.96 at the end?* A peeking test asks: *was it **ever** outside ±1.96 on any of 14 days?* The second event is much more likely.

```
z |        .          peek threshold crossed on day 4 -> "ship it!"
1.96 ------*-----------------------------------------------
  |   .  .   .  .        .
0 |--.-----------.--.--.---.--.---.---   (truth: no effect)
  |                 .           .
-1.96 ----------------------------------------------------
     d1  d3  d5  d7  d9  d11  d13   day-14 fixed test: not significant
```

**mSPRT.** Treat each user pair's difference as approximately normal with variance V = p_A(1−p_A) + p_B(1−p_B). Instead of testing one alternative, average the likelihood ratio over a Normal(0, τ²) prior on the true lift. With n users per arm and observed difference d, the closed form is:

```
Λ_n = sqrt(V / (V + nτ²)) · exp( n²τ²d² / (2V(V + nτ²)) )
Stop and reject H0 the first time Λ_n ≥ 1/α.   Always-valid p_n = min(p_{n−1}, 1/Λ_n)
```

Under H0, Λ_n is a nonnegative martingale with mean 1. Ville's inequality then bounds the chance that it *ever* reaches 1/α by α, which is why you may look as often as you like. τ is a tuning knob: it should roughly match the size of lift you expect.

## Example
`peeking.py` simulates 1,000 experiments with three decision rules on the same data: **fixed** (one z-test at day 14), **peek** (daily z-test, stop at the first p < 0.05) and **msprt** (daily check, stop at Λ ≥ 20). Output from this run (seed 7):

| Scenario | fixed | peek | msprt |
|---|---|---|---|
| A/A, no true effect → false-positive rate | 4.7% | **21.8%** | 1.2% |
| A/B, 4% → 5% true lift → power | 80.6% | 87.5% | 46.8% |

Fourteen daily peeks turned a nominal 5% error rate into about 22%. In other words, about one in five "wins" on a null change. mSPRT stays below 5% but, at this sample size, catches the real lift less than half the time. In a side run, changing τ from 0.005 to 0.02 moved mSPRT power from about 36% to 45–47%, so τ matters. Peeking's higher "power" is bought with false positives. `test_peeking.py` checks the z-test, the Λ formula, and that peeking at least doubles false positives while mSPRT stays under α.

Run: `python3 peeking.py` and `python3 -m unittest -v test_peeking`.

## Pitfalls
- **Using a sequential test with a fixed-test sample size.** Always-valid inference pays for flexibility with power. Plan for more users or a larger MDE, or accept that it mainly stops clearly bad or clearly great tests early.
- **Mis-set τ.** If τ is much larger or smaller than realistic lifts, power drops. Set it from the effect sizes of past tests.
- **Early stops overstate effects.** A test that stops the first time it crosses a threshold tends to stop on a lucky high point, so the reported lift is biased upward. Re-measure after launch.
- **Day-of-week and novelty effects.** Stopping after 2–3 days can capture only weekend payers or the first-look novelty bump. Even with mSPRT, require at least one full weekly cycle (assumption: a common team rule, not a statistical requirement).
- **The normal approximation** here is rough for low conversion rates and small n.
- **It's a process problem too.** Hide fixed p-values until the planned end, or show only sequential ones.

## Takeaways
- A fixed-horizon p-value is valid for one look only. 14 daily looks pushed false positives from 5% to about 22% in this simulation.
- If stakeholders will watch the dashboard daily, use a sequential method (mSPRT / always-valid p-values) and stop when Λ ≥ 1/α.
- Sequential safety costs power. Budget more traffic, tune τ to realistic lifts, and treat early-stop effect sizes as optimistic.

## Sources
None could be opened in this run (see the warning at the top).

## Further reading (not consulted in this run)
- R. Johari, L. Pekelis, D. Walsh — "Always Valid Inference: Bringing Sequential Analysis to A/B Testing" (arXiv 1512.04922).
- Evan Miller — "How Not To Run an A/B Test".
- Adrian Colyer, The Morning Paper — "Peeking at A/B tests: continuous monitoring without pain" (2017).
- Wish engineering on Towards Data Science — "Wish tackles peeking with always valid p-values".
