"""Push-permission prompt timing: how many installs can we still reach by push?

Compares three ways to ask for notification permission in a mobile game:
  * launch      - system prompt on first launch (day 0)
  * contextual  - system prompt at a meaningful moment on day k
                  (only players still active on day k ever see it)
  * soft        - in-game "pre-prompt" on day k; "yes" goes to the system
                  prompt, "not now" is asked again on day m. The one-shot
                  system prompt is never spent on a player who said "not now".

All rates below are ILLUSTRATIVE inputs, not benchmarks.
"""

from dataclasses import dataclass


def active_share(retention, day):
    """Share of installs active on `day`, linear interpolation between points.

    `retention` maps day -> share of installs still playing (day 0 must be 1.0).
    """
    days = sorted(retention)
    if day <= days[0]:
        return retention[days[0]]
    for lo, hi in zip(days, days[1:]):
        if lo <= day <= hi:
            w = (day - lo) / (hi - lo)
            return retention[lo] + w * (retention[hi] - retention[lo])
    return retention[days[-1]]


@dataclass
class Result:
    name: str
    asked: float      # share of installs that saw the system prompt
    granted: float    # share of installs that granted permission
    lapsed_reach: float  # granted players who have lapsed by `horizon` day


def _result(name, asked, grants, retention, horizon):
    """grants: list of (ask_day, share_of_installs_granted_that_day)."""
    granted = sum(g for _, g in grants)
    r_h = active_share(retention, horizon)
    # Players granted on day d who are no longer active at the horizon:
    # assumes granting is independent of later retention (a simplification).
    lapsed = sum(g * (1 - r_h / active_share(retention, d)) for d, g in grants)
    return Result(name, asked, granted, lapsed)


def launch(retention, grant_rate, horizon=30):
    exposed = active_share(retention, 0)
    return _result("launch", exposed, [(0, exposed * grant_rate)],
                   retention, horizon)


def contextual(retention, day, grant_rate, horizon=30):
    exposed = active_share(retention, day)
    return _result(f"contextual d{day}", exposed,
                   [(day, exposed * grant_rate)], retention, horizon)


def soft(retention, day, reask_day, soft_yes, grant_after_yes, horizon=30):
    """Soft pre-prompt on `day`; players who decline are re-asked on `reask_day`.

    soft_yes:        share accepting the in-game pre-prompt (each attempt)
    grant_after_yes: share granting the system prompt after saying yes
    """
    if reask_day <= day:
        raise ValueError("reask_day must be after day")
    first = active_share(retention, day)
    yes1 = first * soft_yes
    # "Not now" players still active on the re-ask day see the pre-prompt again.
    still = (first - yes1) * active_share(retention, reask_day) / first
    yes2 = still * soft_yes
    grants = [(day, yes1 * grant_after_yes), (reask_day, yes2 * grant_after_yes)]
    return _result(f"soft d{day}+d{reask_day}", yes1 + yes2, grants,
                   retention, horizon)


def compare(results):
    """Rank strategies by granted share of installs, then by lapsed reach."""
    return sorted(results, key=lambda r: (r.granted, r.lapsed_reach),
                  reverse=True)


if __name__ == "__main__":
    # Illustrative match-3 retention curve (share of installs active on day N).
    curve = {0: 1.0, 1: 0.40, 2: 0.32, 3: 0.27, 7: 0.17, 14: 0.11, 30: 0.06}
    rows = compare([
        launch(curve, grant_rate=0.45),                 # cold ask, illustrative
        contextual(curve, day=1, grant_rate=0.65),      # after first lives-out
        contextual(curve, day=3, grant_rate=0.75),      # after joining a team
        soft(curve, day=1, reask_day=3, soft_yes=0.6, grant_after_yes=0.9),
    ])
    print(f"{'strategy':<16}{'asked':>8}{'granted':>9}{'lapsed@D30':>12}")
    for r in rows:
        print(f"{r.name:<16}{r.asked:>8.1%}{r.granted:>9.1%}"
              f"{r.lapsed_reach:>12.1%}")
