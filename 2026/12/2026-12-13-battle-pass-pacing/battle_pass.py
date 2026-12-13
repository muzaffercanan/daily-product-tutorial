"""Battle pass pacing: completion rate and tier-skip revenue for a season.

Given a pass definition (tiers, XP per tier, season length) and player
segments (share, active days per week, XP earned per active day), project
each segment's final tier, the share of premium-pass owners who complete
the pass, and the revenue from "tier skips" bought by players who end the
season just short of the final tier.

Standard library only. Run: python3 battle_pass.py
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class PassConfig:
    tiers: int              # number of tiers in the pass (e.g. 50)
    xp_per_tier: int        # flat XP needed per tier
    season_days: int        # length of the season in days
    skip_price: float       # net revenue per purchased tier skip ($)
    skip_window: int = 5    # players within this many tiers may buy skips
    skip_propensity: float = 0.35  # share of near-miss owners who buy skips

    @property
    def total_xp(self) -> int:
        return self.tiers * self.xp_per_tier


@dataclass(frozen=True)
class Segment:
    name: str
    share: float            # share of premium-pass owners in this segment
    days_per_week: float    # active days per week
    xp_per_day: float       # XP earned on an active day (dailies + play)


def season_xp(seg: Segment, cfg: PassConfig) -> float:
    """Total XP a segment earns over the whole season."""
    active_days = cfg.season_days * seg.days_per_week / 7.0
    return active_days * seg.xp_per_day


def final_tier(seg: Segment, cfg: PassConfig) -> int:
    """Tier reached at season end (capped at the last tier)."""
    return min(cfg.tiers, int(season_xp(seg, cfg) // cfg.xp_per_tier))


def days_to_complete(seg: Segment, cfg: PassConfig) -> float:
    """Calendar days needed to finish the pass at this segment's pace."""
    xp_per_calendar_day = seg.days_per_week * seg.xp_per_day / 7.0
    return cfg.total_xp / xp_per_calendar_day


def evaluate(cfg: PassConfig, segments: list) -> dict:
    """Completion rate and expected tier-skip revenue per premium owner."""
    if abs(sum(s.share for s in segments) - 1.0) > 1e-6:
        raise ValueError("segment shares must sum to 1")
    completion = 0.0
    skip_rev = 0.0
    rows = []
    for seg in segments:
        tier = final_tier(seg, cfg)
        missing = cfg.tiers - tier
        if missing == 0:
            completion += seg.share
        elif missing <= cfg.skip_window:
            # Near-miss players: some buy exactly the tiers they're missing.
            skip_rev += seg.share * cfg.skip_propensity * missing * cfg.skip_price
        rows.append((seg.name, tier, missing, days_to_complete(seg, cfg)))
    return {"completion_rate": completion,
            "skip_revenue_per_owner": skip_rev,
            "rows": rows}


def xp_per_tier_for_target(cfg: PassConfig, seg: Segment,
                           buffer_days: int = 7) -> int:
    """Largest flat XP/tier so `seg` finishes `buffer_days` before the end.

    Typical design rule: the *median engaged* payer should finish about a
    week early, so they feel rewarded and stay for the next season.
    """
    usable_days = cfg.season_days - buffer_days
    xp_available = usable_days * seg.days_per_week / 7.0 * seg.xp_per_day
    return int(xp_available // cfg.tiers)


SEGMENTS = [
    Segment("hardcore", 0.20, 6.5, 1400),
    Segment("core",     0.45, 5.0, 1100),
    Segment("casual",   0.35, 3.0,  900),
]


def main() -> None:
    for xp in (550, 700, 1000, 1200):
        cfg = PassConfig(tiers=50, xp_per_tier=xp, season_days=42,
                         skip_price=1.0)
        res = evaluate(cfg, SEGMENTS)
        print(f"XP/tier={xp}: completion={res['completion_rate']:.0%}  "
              f"skip $/owner={res['skip_revenue_per_owner']:.2f}")
        for name, tier, missing, days in res["rows"]:
            print(f"   {name:<9} tier {tier:>2}/50  missing {missing:>2}  "
                  f"needs {days:5.1f} days")
    base = PassConfig(tiers=50, xp_per_tier=1000, season_days=42,
                      skip_price=1.0)
    core = SEGMENTS[1]
    print(f"\nXP/tier so 'core' finishes 7 days early: "
          f"{xp_per_tier_for_target(base, core)}")


if __name__ == "__main__":
    main()
