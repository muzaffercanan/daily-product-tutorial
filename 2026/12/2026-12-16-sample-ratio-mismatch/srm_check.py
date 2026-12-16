"""Sample Ratio Mismatch (SRM) check for A/B tests.

Before reading any metric from an experiment, verify that the observed
number of users per variant matches the configured traffic split.
A chi-square goodness-of-fit test tells us whether the deviation is
plausibly random or a sign of a broken assignment / logging pipeline.

Standard library only.
"""
import math


def _upper_incomplete_gamma_q(a, x):
    """Regularized upper incomplete gamma Q(a, x) = 1 - P(a, x).

    Uses the series expansion for x < a + 1 and a continued fraction
    (modified Lentz) otherwise -- the classic Numerical Recipes approach.
    """
    if x <= 0:
        return 1.0
    log_prefix = -x + a * math.log(x) - math.lgamma(a)
    if x < a + 1:
        # Series for P(a, x), then Q = 1 - P.
        term = total = 1.0 / a
        n = a
        for _ in range(1000):
            n += 1
            term *= x / n
            total += term
            if abs(term) < abs(total) * 1e-15:
                break
        return max(0.0, 1.0 - total * math.exp(log_prefix))
    # Continued fraction for Q(a, x).
    tiny = 1e-300
    b = x + 1 - a
    c = 1 / tiny
    d = 1 / b
    h = d
    for i in range(1, 1000):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = tiny if abs(d) < tiny else d
        c = b + an / c
        c = tiny if abs(c) < tiny else c
        d = 1 / d
        delta = d * c
        h *= delta
        if abs(delta - 1) < 1e-15:
            break
    return min(1.0, h * math.exp(log_prefix))


def chi2_sf(stat, df):
    """Survival function (p-value) of the chi-square distribution."""
    return _upper_incomplete_gamma_q(df / 2.0, stat / 2.0)


def srm_test(observed, expected_ratios, alpha=0.001):
    """Chi-square goodness-of-fit test for sample ratio mismatch.

    observed:        user counts per variant, e.g. [50_412, 49_211]
    expected_ratios: configured split, e.g. [0.5, 0.5] or [1, 1] (normalized)
    alpha:           strict threshold; 0.001 is the common SRM convention
                     because the check runs on every experiment.
    Returns a dict with the statistic, p-value, verdict and per-arm detail.
    """
    if len(observed) != len(expected_ratios) or len(observed) < 2:
        raise ValueError("need >= 2 arms and matching lengths")
    if any(r <= 0 for r in expected_ratios) or any(o < 0 for o in observed):
        raise ValueError("ratios must be > 0 and counts >= 0")
    total = sum(observed)
    if total == 0:
        raise ValueError("no users observed")
    weight_sum = sum(expected_ratios)
    expected = [total * r / weight_sum for r in expected_ratios]
    stat = sum((o - e) ** 2 / e for o, e in zip(observed, expected))
    p_value = chi2_sf(stat, len(observed) - 1)
    arms = [
        {"observed": o, "expected": round(e, 1),
         "share": o / total, "diff_pct": (o - e) / e * 100}
        for o, e in zip(observed, expected)
    ]
    return {"chi2": stat, "p_value": p_value,
            "srm": p_value < alpha, "arms": arms}


def report(name, observed, ratios):
    res = srm_test(observed, ratios)
    verdict = "SRM DETECTED - do not read results" if res["srm"] else "OK"
    print(f"{name}: chi2={res['chi2']:.2f}  p={res['p_value']:.2e}  -> {verdict}")
    for i, arm in enumerate(res["arms"]):
        print(f"   arm {i}: observed={arm['observed']:>7,} expected="
              f"{arm['expected']:>9,.1f} share={arm['share']:.4f} "
              f"diff={arm['diff_pct']:+.2f}%")


if __name__ == "__main__":
    # Match-3 FTUE test, configured 50/50.
    report("Healthy 50/50", [50_180, 49_820], [0.5, 0.5])
    # Same test but the new tutorial crashes on low-end Android before
    # the 'experiment_exposure' event fires: ~2.4% of B users vanish.
    report("Crashing variant B", [50_000, 48_800], [0.5, 0.5])
    # 3-arm price test configured 80/10/10.
    report("80/10/10 price test", [80_310, 9_870, 9_820], [80, 10, 10])
