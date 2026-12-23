"""Interstitial frequency cap: trade ad revenue against retention.

Two pieces a monetization PM needs when choosing a cap:
  1. impressions_per_session - how many interstitials a session really shows
     once you apply a first-ad delay, a cooldown and a per-session cap.
  2. evaluate_caps - for each candidate daily cap, simulate a cohort's
     retention and cumulative ad revenue per install (ad LTV), then pick the
     highest-revenue cap whose D7 retention stays within a guardrail.

All default parameters are ILLUSTRATIVE assumptions, not benchmarks.
Standard library only.
"""
import math


def impressions_per_session(break_times_s, cooldown_s, first_ad_break=1,
                            max_per_session=None):
    """Count interstitials shown in one session.

    break_times_s: seconds since session start of each natural break
                   (level end / game over), in order.
    cooldown_s:    minimum seconds between two interstitials (and from session
                   start to the first one).
    first_ad_break: 1-based index of the first break allowed to show an ad
                   (e.g. 3 = skip the first two level ends).
    """
    shown, last = 0, 0.0
    for i, t in enumerate(break_times_s, start=1):
        if i < first_ad_break:
            continue
        if max_per_session is not None and shown >= max_per_session:
            break
        if t - last >= cooldown_s:
            shown += 1
            last = t
    return shown


def baseline_retention(day, d1=0.40, decay=0.55):
    """Power-law retention R(t) = d1 * t^-decay, with R(0) = 1 (illustrative)."""
    return 1.0 if day == 0 else d1 * day ** (-decay)


def ecpm_at_load(ads_per_day, ecpm_first=12.0, ecpm_decay=0.92):
    """Average eCPM (USD) when a user sees `ads_per_day` interstitials.

    Each additional daily impression earns ecpm_decay x the previous one
    (assumption: later impressions are worth less as engagement drops).
    """
    if ads_per_day <= 0:
        return 0.0
    total = sum(ecpm_first * ecpm_decay ** k for k in range(ads_per_day))
    return total / ads_per_day


def simulate_cap(ads_per_day, days=90, churn_per_ad=0.0015, **ret_kw):
    """Return (retention curve list, cumulative ad revenue per install, USD).

    Ad load adds a daily hazard h = churn_per_ad * ads_per_day, so
    R_ads(t) = R(t) * (1 - h)^t  (simple illustrative churn model).
    """
    h = min(churn_per_ad * ads_per_day, 0.99)
    ecpm = ecpm_at_load(ads_per_day)
    curve, revenue = [], 0.0
    for t in range(days + 1):
        r = baseline_retention(t, **ret_kw) * (1 - h) ** t
        curve.append(r)
        revenue += r * ads_per_day * ecpm / 1000.0
    return curve, revenue


def evaluate_caps(caps, max_d7_drop=0.05, **sim_kw):
    """Simulate each daily cap and pick the best one under a D7 guardrail.

    max_d7_drop: largest allowed RELATIVE fall in D7 vs. the no-ads control.
    Returns (rows, best_cap); rows are dicts sorted by cap.
    """
    control_curve, _ = simulate_cap(0, **sim_kw)
    d7_control = control_curve[7]
    rows = []
    for cap in sorted(caps):
        curve, rev = simulate_cap(cap, **sim_kw)
        drop = 1 - curve[7] / d7_control
        rows.append({"cap": cap, "d7": curve[7], "d7_drop": drop,
                     "ad_ltv": rev, "ok": drop <= max_d7_drop})
    allowed = [r for r in rows if r["ok"]]
    best = max(allowed, key=lambda r: r["ad_ltv"])["cap"] if allowed else None
    return rows, best


def unconstrained_peak(caps, **sim_kw):
    """Cap with the highest ad LTV ignoring the guardrail (for comparison)."""
    return max(caps, key=lambda c: simulate_cap(c, **sim_kw)[1])


if __name__ == "__main__":
    # A 10-minute hyper-casual session with a level end every ~60 s (illustrative).
    breaks = [55, 118, 170, 236, 300, 361, 420, 488, 545, 600]
    for cd in (30, 60, 90, 120):
        n = impressions_per_session(breaks, cooldown_s=cd, first_ad_break=3)
        print(f"cooldown {cd:>3}s, first ad at break 3 -> {n} ads/session")

    caps = list(range(0, 31, 2))
    rows, best = evaluate_caps(caps, max_d7_drop=0.05)
    print("\ncap   D7     D7 drop  ad LTV(90d)  within guardrail")
    for r in rows:
        print(f"{r['cap']:>3}  {r['d7']:.3f}  {r['d7_drop']:6.1%}   "
              f"${r['ad_ltv']:.3f}      {'yes' if r['ok'] else 'no'}")
    print(f"\nRevenue-max cap (no guardrail): {unconstrained_peak(caps)}")
    print(f"Chosen cap with 5% D7 guardrail: {best}")
