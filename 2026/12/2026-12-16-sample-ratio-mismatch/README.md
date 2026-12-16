# Sample Ratio Mismatch: Checking Your A/B Split Before Reading Results

## What
A **Sample Ratio Mismatch (SRM)** happens when the number of users who land in each experiment variant differs from the configured split by more than chance allows — e.g. you set 50/50 but see 50,000 vs 48,800. SRM is the single most useful *data-quality* check in experimentation: it is cheap (a chi-square goodness-of-fit test on user counts), it needs no metric, and when it fires it means the users in the two arms are no longer comparable, so **every metric in that test is suspect** — including the one that looks like a big win.

## Why it matters
Imagine a match-3 game testing a new FTUE. Variant B adds an animated tutorial that crashes on some low-end Android devices *before* the `experiment_exposure` event is sent. Those players are silently missing from B. The ones who remain are, on average, on better devices — and better-device players retain and pay more. The dashboard shows B with +3% D7 retention and +8% ARPDAU. The PM ships it, and the real-world effect is negative. A 1.2% deviation in arm sizes, invisible to the eye, was the only clue.

Common SRM causes in mobile games:
- Crashes / slow loads in one arm before exposure logging.
- Exposure logged on a screen only one variant reaches (e.g. the new shop).
- Bot/fraud filtering or "remove test accounts" steps applied after assignment and correlated with the variant.
- Assignment by device ID while users reinstall (resetting ID) more often in one arm.

## How it works
With *k* arms, total users *N*, and configured ratios *rᵢ* (summing to 1):

```
expectedᵢ = N · rᵢ
χ²        = Σ (observedᵢ − expectedᵢ)² / expectedᵢ
df        = k − 1
p-value   = P(Χ²_df ≥ χ²)
```

Use a **strict threshold (p < 0.001)**: the check runs on every experiment, so α = 0.05 would cry wolf in 1 of 20 healthy tests.

The key intuition is that SRM sensitivity scales with sample size:

| Split observed     | Total   | Gap   | χ²    | p        | Verdict |
|--------------------|---------|-------|-------|----------|---------|
| 510 / 490          | 1,000   | 2.0%  | 0.40  | 0.53     | OK      |
| 50,180 / 49,820    | 100,000 | 0.36% | 1.30  | 0.25     | OK      |
| 50,000 / 48,800    | 98,800  | 1.21% | 14.57 | 1.3e-4   | **SRM** |

A 2% gap on 1,000 users is noise; a 1.2% gap on 100k users is almost certainly a bug.

## Example
`srm_check.py` implements the test with the standard library only:
- `chi2_sf(stat, df)` computes the chi-square p-value via the regularized upper incomplete gamma function (series + continued fraction, the Numerical Recipes method), so it works for any number of arms.
- `srm_test(observed, expected_ratios, alpha=0.001)` normalizes the ratios (so `[80, 10, 10]` and `[0.8, 0.1, 0.1]` are equivalent), computes χ², the p-value, and per-arm share and percent deviation.
- The `__main__` block runs three scenarios: a healthy 50/50 FTUE test, the same test with the crashing variant (SRM detected), and an 80/10/10 price test that passes.

`test_srm_check.py` validates the p-values against textbook critical values (3.841 → 0.05 at df=1) and closed forms (df=1: `erfc(√(x/2))`, df=2: `e^(−x/2)`), plus the SRM verdicts and input validation.

```
python3 srm_check.py
python3 -m unittest -v test_srm_check
```

## Pitfalls
- **Reading metrics first.** Run SRM before opening the results dashboard, and gate the dashboard on it if you can.
- **Ignoring it because the gap "looks small".** At scale, 1% is huge. Trust the p-value, not the eye.
- **Checking only the total.** Slice by platform, country, app version and day — an SRM confined to Android 8 on day 1 points straight at the bug.
- **"Fixing" by reweighting or trimming.** You can't recover the missing users' outcomes. Find the root cause, fix it, and restart the test.
- **Wrong unit.** Count *users* (the randomization unit), not sessions or events — sessions legitimately differ between arms.

## Takeaways
- SRM is a cheap, metric-free test that tells you whether your experiment's results can be trusted at all.
- Use a chi-square goodness-of-fit test with p < 0.001; sensitivity grows with sample size, so small gaps matter in big tests.
- When SRM fires, don't interpret the results — find the cause (crashes, logging, filters), fix it, and rerun.

## Further reading
- Ron Kohavi, Diane Tang, Ya Xu — *Trustworthy Online Controlled Experiments* (Cambridge University Press, 2020), chapter on Sample Ratio Mismatch and trust-related guardrail metrics.
- Fabijan et al. — "Diagnosing Sample Ratio Mismatch in Online Controlled Experiments: A Taxonomy and Rules of Thumb for Practitioners" (KDD 2019).
