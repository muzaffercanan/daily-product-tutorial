# CUPED: Cutting A/B Test Variance with Pre-Experiment Data

## What
CUPED (Controlled-experiment Using Pre-Experiment Data) is a variance-reduction technique for A/B tests, introduced by Microsoft's experimentation team in 2013. You take a metric you already measured for each user *before* the test started (e.g. levels played last two weeks) and subtract the part of the in-test metric that this covariate predicts. Because the covariate was fixed before assignment, it cannot be affected by the treatment, so the effect estimate stays unbiased — but the noise from "some players just play a lot" disappears. Same users, tighter confidence intervals.

## Why it matters
A match-3 studio tests a booster bundle offered on the level-fail screen and wants to know whether it changes levels played per user. Engagement in match-3 is extremely heterogeneous: a casual player does 5 levels a fortnight, a grinder does 150. That spread dominates the variance, so a real +3% effect can easily come back "not significant" after two weeks. The PM's options are: run longer (delays the roadmap, more novelty decay), allocate more traffic (risks more players on a possibly bad variant), or use CUPED and get the same power with roughly a third of the users. Most large experimentation platforms (Statsig, Eppo, Optimizely, in-house tools at big studios) ship CUPED or a variant of it for exactly this reason.

## How it works
```
Y_cuped = Y − θ · (X − mean(X))        θ = cov(X, Y) / var(X)

Var(Y_cuped) = Var(Y) · (1 − ρ²)       ρ = corr(X, Y)
```
- **X** = pre-period value of the same metric (best covariate in practice), measured over a window of similar length.
- **θ** = OLS slope, estimated on pooled control + treatment data.
- The adjustment has mean zero, so each arm's mean is preserved in expectation; the *difference* between arms is still the treatment effect.
- Variance shrinks by ρ². Required sample size shrinks by the same factor:

| corr(pre, post) | variance reduction | users needed vs. raw |
|---|---|---|
| 0.3 | 9% | 91% |
| 0.5 | 25% | 75% |
| 0.7 | 49% | 51% |
| 0.8 | 64% | 36% |

Engagement metrics (sessions, levels, playtime) usually have ρ of 0.6–0.8 for existing players; spend metrics are lower and noisier.

## Example
`cuped.py` simulates 4,000 players per arm. Each player has a latent engagement level (lognormal, median ≈ 20 levels per 14 days); pre- and post-period levels are that level plus noise, and treatment gets a true +3% lift. `analyze()` estimates θ on pooled data, adjusts both arms, and runs a normal-approximation Welch test on raw and adjusted metrics.

```
$ python3 cuped.py
theta = 0.797   corr(pre, post) = 0.791
  raw: diff = +0.611 levels  SE = 0.386  z = 1.58  p = 0.1131
cuped: diff = +0.516 levels  SE = 0.236  z = 2.19  p = 0.0288
variance reduction = 62.6%  (same power with ~37% of the users)
```
The raw test misses the effect (p = 0.11); CUPED detects it (p = 0.03) on the same data. Variance reduction (62.6%) matches ρ² ≈ 0.63. `test_cuped.py` checks θ on an exact linear relation, mean preservation, variance reduction ≈ ρ², unbiasedness across 20 replications, and that A/A tests don't over-fire.

Run: `python3 cuped.py` and `python3 -m unittest -v test_cuped`.

## Pitfalls
- **Never use a covariate measured after assignment.** In-test sessions as a covariate for in-test revenue absorbs the treatment effect and biases the result.
- **New installs have no pre-period.** For FTUE tests, fill missing X with the mean (adjustment becomes zero for them) or use other pre-assignment features such as install source or device tier; expect much smaller gains.
- **Weak covariates help little.** ρ = 0.3 buys only 9%. Check ρ before promising stakeholders shorter tests.
- **Heavy-tailed revenue.** Whales distort both θ and variance; cap/winsorize spend (e.g. at p99) before applying CUPED.
- **Don't shop for covariates** after seeing results — pick X in the test plan, like any other analysis decision.
- CUPED changes the variance, not the bias from broken randomization: run the SRM check first.

## Takeaways
- CUPED = regress the test metric on its own pre-period value and test the residual; variance falls by ρ².
- For engagement metrics on existing players it routinely cuts needed sample size or runtime by 40–60%.
- Only pre-assignment covariates are safe; new-user tests get little benefit.

## Further reading
- Deng, Xu, Kohavi & Walker, "Improving the Sensitivity of Online Controlled Experiments by Utilizing Pre-Experiment Data" (WSDM 2013).
- Kohavi, Tang & Xu, *Trustworthy Online Controlled Experiments* (Cambridge University Press, 2020) — chapter on variance reduction.
- Previous entries: [A/B sample size & runtime](../2026-12-06-ab-test-sample-size-runtime/) and [Sample Ratio Mismatch](../2026-12-16-sample-ratio-mismatch/).
