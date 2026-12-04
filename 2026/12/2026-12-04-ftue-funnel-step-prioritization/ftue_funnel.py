"""FTUE funnel analysis: which tutorial step should we fix first?

For each onboarding step we know how many players *reached* it and the D1
retention of players who *stopped* there. From this we compute:

  * step conversion (with a Wilson 95% interval, so tiny steps don't look scary),
  * players lost at each step,
  * the D1 value of getting a player *past* a step (downstream-weighted D1),
  * the expected D1 lift (pp of installs) if we recover a share of the drop.

Ranking fixes by D1 lift beats ranking by raw drop-off, because a drop late
in the funnel loses players who were already more likely to come back.
Standard library only.
"""
from dataclasses import dataclass
from math import sqrt


@dataclass(frozen=True)
class Step:
    name: str
    reached: int        # players who reached (started) this step
    d1_if_stop: float   # D1 retention of players whose last FTUE step was this one


def wilson_interval(successes: int, n: int, z: float = 1.96):
    """95% Wilson score interval for a proportion (robust for small n / extreme p)."""
    if n == 0:
        return (0.0, 1.0)
    p = successes / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def analyse(steps, completed: int, d1_completed: float, recovery: float = 0.25):
    """Return one dict per step, sorted by expected D1 lift (largest first).

    `completed` = players who finished the whole FTUE, with D1 `d1_completed`.
    `recovery`  = share of a step's drop-off we assume a fix wins back.
    """
    if not steps:
        raise ValueError("need at least one step")
    reached = [s.reached for s in steps] + [completed]
    if any(b > a for a, b in zip(reached, reached[1:])):
        raise ValueError("funnel counts must be non-increasing")
    installs = reached[0]

    # Walk backwards: value_after[i] = expected D1 of a player who passes step i.
    # Passing step i means reaching step i+1, whose expected D1 is a mix of
    # stopping there or passing it too.
    value_after = [0.0] * len(steps)
    v_next = d1_completed                      # value of "reached the end"
    for i in range(len(steps) - 1, -1, -1):
        value_after[i] = v_next
        n = steps[i].reached
        p_pass = reached[i + 1] / n if n else 0.0
        v_next = p_pass * value_after[i] + (1 - p_pass) * steps[i].d1_if_stop
    overall_d1 = v_next                        # expected D1 of an install

    rows = []
    for i, s in enumerate(steps):
        nxt = reached[i + 1]
        dropped = s.reached - nxt
        lo, hi = wilson_interval(nxt, s.reached)
        gain_per_player = value_after[i] - s.d1_if_stop
        lift_pp = 100 * recovery * dropped * gain_per_player / installs
        rows.append({
            "step": s.name,
            "conversion": nxt / s.reached if s.reached else 0.0,
            "ci95": (lo, hi),
            "lost": dropped,
            "lost_share_of_installs": dropped / installs,
            "d1_value_if_passed": value_after[i],
            "d1_lift_pp": lift_pp,
        })
    rows.sort(key=lambda r: r["d1_lift_pp"], reverse=True)
    return overall_d1, rows


if __name__ == "__main__":
    # Hypothetical match-3 FTUE, 20k installs from one UA cohort.
    funnel = [
        Step("app_open",          20000, 0.04),
        Step("loading_complete",  18600, 0.06),
        Step("level_1_start",     18100, 0.10),
        Step("level_1_win",       16500, 0.18),
        Step("booster_tutorial",  15900, 0.22),
        Step("name_entry",        14100, 0.25),
        Step("level_3_win",       13700, 0.33),
    ]
    d1, rows = analyse(funnel, completed=12900, d1_completed=0.46, recovery=0.25)
    print(f"Baseline D1 (model): {d1:.1%}\n")
    print(f"{'step':<18}{'conv':>7}{'95% CI':>15}{'lost':>7}{'V(pass)':>9}{'D1 lift':>9}")
    for r in rows:
        lo, hi = r["ci95"]
        print(f"{r['step']:<18}{r['conversion']:>7.1%}  [{lo:.1%},{hi:.1%}]"
              f"{r['lost']:>7}{r['d1_value_if_passed']:>9.1%}{r['d1_lift_pp']:>8.2f}pp")
