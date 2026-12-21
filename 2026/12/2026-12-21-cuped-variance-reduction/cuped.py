"""CUPED (Controlled-experiment Using Pre-Experiment Data) for an A/B test.

Scenario: a match-3 game tests a new "booster bundle" on the level-fail
screen. Metric Y = levels played per user during the 14-day test.
Covariate X = levels played per user in the 14 days BEFORE the test.
Because X is measured before assignment, it is independent of treatment,
so removing the part of Y explained by X keeps the estimate unbiased
while shrinking its variance.

    Y_cuped = Y - theta * (X - mean(X)),   theta = cov(X, Y) / var(X)

Standard library only.
"""
import math
import random
import statistics


def theta(xs, ys):
    """OLS slope of Y on X, estimated on pooled (control + treatment) data."""
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (len(xs) - 1)
    return cov / statistics.variance(xs)


def cuped_adjust(xs, ys, th, x_mean):
    """Return covariate-adjusted metric values."""
    return [y - th * (x - x_mean) for x, y in zip(xs, ys)]


def welch_z(a, b):
    """Difference in means (b - a), its standard error and a two-sided p-value.

    With thousands of users per arm the normal approximation is fine.
    """
    diff = statistics.fmean(b) - statistics.fmean(a)
    se = math.sqrt(statistics.variance(a) / len(a) + statistics.variance(b) / len(b))
    z = diff / se
    p = math.erfc(abs(z) / math.sqrt(2))
    return {"diff": diff, "se": se, "z": z, "p": p}


def analyze(control, treatment):
    """control/treatment: lists of (pre_metric, post_metric) tuples."""
    cx, cy = zip(*control)
    tx, ty = zip(*treatment)
    all_x, all_y = cx + tx, cy + ty
    th = theta(all_x, all_y)
    x_mean = statistics.fmean(all_x)  # pooled mean keeps both arms on one baseline
    raw = welch_z(cy, ty)
    adj = welch_z(cuped_adjust(cx, cy, th, x_mean), cuped_adjust(tx, ty, th, x_mean))
    rho = statistics.correlation(all_x, all_y)
    return {
        "theta": th,
        "rho": rho,
        "raw": raw,
        "cuped": adj,
        # Variance of the estimator shrinks by ~rho^2; sample size needed
        # for the same power shrinks by the same factor.
        "variance_reduction": 1 - (adj["se"] / raw["se"]) ** 2,
    }


def simulate_players(n, lift, seed):
    """Players with a stable personal engagement level plus daily noise.

    Pre and post periods share the same latent engagement, which is what
    makes the pre-period a strong covariate (typical rho 0.6-0.8).
    """
    rng = random.Random(seed)
    rows = []
    for _ in range(n):
        engagement = rng.lognormvariate(3.0, 0.6)  # ~20 levels / 14 days median
        pre = max(0.0, engagement + rng.gauss(0, 8))
        post = max(0.0, engagement * (1 + lift) + rng.gauss(0, 8))
        rows.append((pre, post))
    return rows


def main():
    control = simulate_players(4000, lift=0.0, seed=3)
    treatment = simulate_players(4000, lift=0.03, seed=4)  # true +3% levels
    res = analyze(control, treatment)
    print(f"theta = {res['theta']:.3f}   corr(pre, post) = {res['rho']:.3f}")
    for name in ("raw", "cuped"):
        r = res[name]
        print(f"{name:>5}: diff = {r['diff']:+.3f} levels  SE = {r['se']:.3f}  "
              f"z = {r['z']:.2f}  p = {r['p']:.4f}")
    vr = res["variance_reduction"]
    print(f"variance reduction = {vr:.1%}  "
          f"(same power with ~{1 - vr:.0%} of the users)")


if __name__ == "__main__":
    main()
