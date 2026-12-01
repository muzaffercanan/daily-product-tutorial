"""Estimate player LTV by fitting a power-law retention curve.

Model:  retention(t) = a * t ** (-b)   for day t >= 1  (day 0 = 100%)
Fit:    ln r = ln a - b * ln t   -> ordinary least squares in log-log space
LTV:    ARPDAU * expected active days = ARPDAU * (1 + sum_{t=1..H} r(t))

Standard library only.
"""
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class PowerLawFit:
    a: float  # scale (roughly the D1 retention)
    b: float  # decay exponent (bigger = players churn faster)

    def retention(self, day: int) -> float:
        """Predicted share of the install cohort active on `day`."""
        if day < 0:
            raise ValueError("day must be >= 0")
        if day == 0:
            return 1.0  # everyone who installed is active on day 0
        return min(1.0, self.a * day ** (-self.b))


def fit_power_law(observed: dict[int, float]) -> PowerLawFit:
    """Least-squares fit of ln(r) = ln(a) - b*ln(t) to observed retention points.

    `observed` maps day -> retention fraction, e.g. {1: 0.40, 7: 0.18, 30: 0.08}.
    """
    points = [(d, r) for d, r in observed.items() if d >= 1]
    if len(points) < 2:
        raise ValueError("need at least two retention points with day >= 1")
    if any(not 0 < r <= 1 for _, r in points):
        raise ValueError("retention values must be in (0, 1]")

    xs = [math.log(d) for d, _ in points]
    ys = [math.log(r) for _, r in points]
    n = len(points)
    mean_x, mean_y = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mean_x) ** 2 for x in xs)
    if sxx == 0:
        raise ValueError("retention points must be on distinct days")
    sxy = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    slope = sxy / sxx
    intercept = mean_y - slope * mean_x
    return PowerLawFit(a=math.exp(intercept), b=-slope)


def expected_active_days(fit: PowerLawFit, horizon: int) -> float:
    """Average number of days a new install is active within [0, horizon]."""
    return sum(fit.retention(t) for t in range(horizon + 1))


def ltv(fit: PowerLawFit, arpdau: float, horizon: int) -> float:
    """Cumulative revenue per install up to `horizon` days."""
    return arpdau * expected_active_days(fit, horizon)


def payback_day(fit: PowerLawFit, arpdau: float, cpi: float, max_day: int = 3650):
    """First day on which cumulative LTV covers the cost per install (or None)."""
    total = 0.0
    for t in range(max_day + 1):
        total += arpdau * fit.retention(t)
        if total >= cpi:
            return t
    return None


if __name__ == "__main__":
    # A casual puzzle game's soft-launch cohort (illustrative numbers).
    observed = {1: 0.42, 3: 0.28, 7: 0.19, 14: 0.135, 30: 0.09}
    fit = fit_power_law(observed)
    print(f"fit: r(t) = {fit.a:.3f} * t^-{fit.b:.3f}")
    print("day  observed  predicted")
    for d, r in observed.items():
        print(f"{d:>3}  {r:>8.3f}  {fit.retention(d):>9.3f}")
    print(f"D90 / D180 predicted: {fit.retention(90):.3f} / {fit.retention(180):.3f}")

    arpdau, cpi = 0.12, 2.50
    for h in (30, 90, 180, 365):
        print(f"LTV{h:<3} = ${ltv(fit, arpdau, h):.2f}")
    print(f"payback day at CPI ${cpi:.2f}: {payback_day(fit, arpdau, cpi)}")
