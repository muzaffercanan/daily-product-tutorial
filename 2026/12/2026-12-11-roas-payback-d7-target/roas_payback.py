"""ROAS curve & UA payback: derive a D7 ROAS target and grade campaigns.

Standard library only. Run: python3 roas_payback.py
"""
import math

# Historical blended cumulative ROAS by day since install (revenue / spend).
# Typical shape for a casual hybrid-monetized game: steep early, flattening later.
HISTORICAL_CURVE = {1: 0.08, 3: 0.15, 7: 0.24, 14: 0.34, 30: 0.48, 60: 0.63, 90: 0.73}


def fit_power_law(curve, min_day=1):
    """Fit ROAS(t) = a * t**b by least squares in log-log space.

    `min_day` drops the earliest points: D1-D3 are dominated by first-session
    purchases and bend the fit, which then over-predicts the long tail.
    Returns (a, b). Requires >= 2 points with positive day and ROAS.
    """
    pts = [(math.log(d), math.log(r)) for d, r in curve.items()
           if d >= max(min_day, 1) and r > 0]
    if len(pts) < 2:
        raise ValueError("need at least two positive points to fit")
    n = len(pts)
    mx = sum(x for x, _ in pts) / n
    my = sum(y for _, y in pts) / n
    sxx = sum((x - mx) ** 2 for x, _ in pts)
    if sxx == 0:
        raise ValueError("need at least two distinct days")
    b = sum((x - mx) * (y - my) for x, y in pts) / sxx
    a = math.exp(my - b * mx)
    return a, b


def roas_at(day, a, b):
    """Predicted cumulative ROAS on a given day from the fitted curve."""
    return a * day ** b


def multiplier(target_day, a, b, base_day=7):
    """How many times D7 ROAS grows by target_day (e.g. D180/D7)."""
    return roas_at(target_day, a, b) / roas_at(base_day, a, b)


def required_d7_roas(target_roas, target_day, a, b, margin=0.0):
    """D7 ROAS a cohort needs so that ROAS hits target_roas by target_day.

    `margin` adds a safety buffer (0.10 = demand 10% more) for curve decay
    on newer cohorts, platform fees not netted out, etc.
    """
    return target_roas * (1 + margin) / multiplier(target_day, a, b)


def payback_day(a, b, breakeven=1.0, cap=730):
    """Day when cumulative ROAS reaches breakeven; None if beyond cap."""
    if b <= 0:
        return None  # curve never grows
    day = (breakeven / a) ** (1 / b)
    return math.ceil(day) if day <= cap else None


def grade_campaigns(campaigns, required, watch_band=0.85):
    """Classify campaigns by observed D7 ROAS vs the required D7 target.

    scale: >= required; watch: within watch_band of required; cut: below.
    """
    out = {}
    for name, d7 in campaigns.items():
        if d7 >= required:
            out[name] = "scale"
        elif d7 >= required * watch_band:
            out[name] = "watch"
        else:
            out[name] = "cut"
    return out


if __name__ == "__main__":
    a, b = fit_power_law(HISTORICAL_CURVE, min_day=7)
    print(f"Fitted curve: ROAS(t) = {a:.4f} * t^{b:.3f}")
    for d in (7, 30, 90, 180, 365):
        print(f"  D{d:<3} ROAS ~ {roas_at(d, a, b):6.1%}   (x{multiplier(d, a, b):.2f} of D7)")
    print(f"Blended payback day: {payback_day(a, b)}")

    # Business goal: 100% ROAS (break-even) by D180, with a 10% safety margin.
    target = required_d7_roas(1.0, 180, a, b, margin=0.10)
    print(f"\nRequired D7 ROAS for break-even by D180 (+10% margin): {target:.1%}")

    campaigns = {"US_iOS_broad": 0.31, "DE_Android_lal": 0.26, "BR_Android_aeo": 0.19}
    for name, grade in grade_campaigns(campaigns, target).items():
        print(f"  {name:<16} D7 {campaigns[name]:5.1%} -> {grade}")
