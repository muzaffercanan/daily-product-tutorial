"""Peeking at A/B tests: how daily significance checks inflate false positives,
and how a mixture SPRT (mSPRT) keeps continuous monitoring safe.

Standard library only. Run: python3 peeking.py
All inputs are illustrative, not taken from any source.
"""
import math
import random


def z_test_p(conv_a, n_a, conv_b, n_b):
    """Two-sided p-value of a pooled two-proportion z-test."""
    if n_a == 0 or n_b == 0:
        return 1.0
    pooled = (conv_a + conv_b) / (n_a + n_b)
    se = math.sqrt(pooled * (1 - pooled) * (1 / n_a + 1 / n_b))
    if se == 0:
        return 1.0
    z = (conv_b / n_b - conv_a / n_a) / se
    return math.erfc(abs(z) / math.sqrt(2))  # = 2 * (1 - Phi(|z|))


def msprt_lambda(conv_a, conv_b, n, tau):
    """mSPRT likelihood ratio for H0: p_b - p_a = 0 after n users per arm.

    Treats each pair (b_i - a_i) as roughly normal with variance V and puts a
    Normal(0, tau^2) mixture over the true difference. Closed form:
      Lambda_n = sqrt(V / (V + n tau^2)) * exp(n^2 tau^2 d^2 / (2 V (V + n tau^2)))
    where d is the observed difference in conversion rates.
    """
    if n == 0:
        return 1.0
    pa, pb = conv_a / n, conv_b / n
    v = pa * (1 - pa) + pb * (1 - pb)
    if v <= 0:
        return 1.0
    d = pb - pa
    denom = v + n * tau ** 2
    return math.sqrt(v / denom) * math.exp(n * n * tau ** 2 * d * d / (2 * v * denom))


def run_test(rate_a, rate_b, users_per_day, days, alpha, tau, rng):
    """Simulate one experiment. Returns which decision rules declared a winner.

    - 'fixed': one z-test at the planned end (the correct classic procedure)
    - 'peek':  z-test every day, stop at the first p < alpha (the mistake)
    - 'msprt': check every day, stop when Lambda >= 1/alpha (always valid)
    """
    ca = cb = n = 0
    peek_hit = msprt_hit = False
    for _ in range(days):
        for _ in range(users_per_day):
            ca += rng.random() < rate_a
            cb += rng.random() < rate_b
        n += users_per_day
        if not peek_hit and z_test_p(ca, n, cb, n) < alpha:
            peek_hit = True
        if not msprt_hit and msprt_lambda(ca, cb, n, tau) >= 1 / alpha:
            msprt_hit = True
    fixed_hit = z_test_p(ca, n, cb, n) < alpha
    return {"fixed": fixed_hit, "peek": peek_hit, "msprt": msprt_hit}


def simulate(rate_a, rate_b, users_per_day=500, days=14, alpha=0.05,
             tau=0.02, runs=1000, seed=7):
    """Share of runs where each rule declared significance."""
    rng = random.Random(seed)
    hits = {"fixed": 0, "peek": 0, "msprt": 0}
    for _ in range(runs):
        for rule, hit in run_test(rate_a, rate_b, users_per_day, days,
                                  alpha, tau, rng).items():
            hits[rule] += hit
    return {rule: count / runs for rule, count in hits.items()}


if __name__ == "__main__":
    # Illustrative: starter-pack offer screen, 4% baseline purchase conversion,
    # 500 new users per arm per day, 14-day test, checked once per day.
    print("A/A test (no real difference) -> false positive rate")
    for rule, rate in simulate(0.04, 0.04).items():
        print(f"  {rule:>5}: {rate:6.1%}")
    print("A/B test (+1 pp true lift, 4% -> 5%) -> power")
    for rule, rate in simulate(0.04, 0.05).items():
        print(f"  {rule:>5}: {rate:6.1%}")
