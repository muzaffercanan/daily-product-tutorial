"""Energy (stamina) system simulator for a session-based mobile game.

Given an energy cap, a regen rate and a player's session schedule, compute
how many levels the player can play per day, how much regenerated energy is
wasted because the bar was already full, and when the bar fills up.
Standard library only.
"""
from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class EnergyConfig:
    max_energy: int          # cap of the energy bar
    regen_minutes: float     # minutes to regenerate 1 point
    cost_per_level: int      # energy spent per level attempt


@dataclass
class DayResult:
    levels_played: int
    energy_regenerated: float
    energy_wasted: float     # regen lost while the bar was full

    @property
    def waste_rate(self) -> float:
        total = self.energy_regenerated
        return self.energy_wasted / total if total else 0.0


def minutes_to_full(cfg: EnergyConfig, current: float = 0.0) -> float:
    """Time for the bar to refill from `current` to the cap."""
    return max(0.0, cfg.max_energy - current) * cfg.regen_minutes


def simulate_day(cfg: EnergyConfig, session_starts: List[float],
                 start_energy: float = None, day_minutes: float = 1440.0) -> DayResult:
    """Simulate one day. At each session start (minutes since 00:00) the player
    spends energy on levels until they can't afford another one.

    Regen is continuous and stops at the cap (the standard "full bar" rule).
    The day wraps: we warm up on one day so the result is the steady state.
    """
    starts = sorted(session_starts)
    if any(not 0 <= s < day_minutes for s in starts):
        raise ValueError("session start outside the day")
    rate = 1.0 / cfg.regen_minutes  # points per minute
    energy = cfg.max_energy if start_energy is None else start_energy

    result = None
    for _ in range(2):  # day 1 = warm-up, day 2 = steady state
        levels, regen, waste, t = 0, 0.0, 0.0, 0.0
        for s in starts + [day_minutes]:
            gained = (s - t) * rate
            room = cfg.max_energy - energy
            regen += gained
            waste += max(0.0, gained - room)
            energy = min(cfg.max_energy, energy + gained)
            t = s
            if s < day_minutes:  # a real session: play until broke
                n = int(energy // cfg.cost_per_level)
                levels += n
                energy -= n * cfg.cost_per_level
        result = DayResult(levels, regen, waste)
    return result


def cap_for_gap(cfg: EnergyConfig, gap_minutes: float) -> int:
    """Smallest cap so a player away for `gap_minutes` loses no regen."""
    return int(-(-gap_minutes // cfg.regen_minutes))  # ceil division


def refill_gem_price(cfg: EnergyConfig, gems_per_hour_skipped: float) -> int:
    """Anchor a full-refill price to the time it saves (skip-timer pricing)."""
    return round(minutes_to_full(cfg) / 60.0 * gems_per_hour_skipped)


if __name__ == "__main__":
    # Casual puzzle player: morning commute, lunch, evening, before bed.
    sessions = [8 * 60, 12.5 * 60, 19 * 60, 23 * 60]
    designs = {
        "Tight cap (5 x 30m)":  EnergyConfig(5, 30, 1),
        "Medium cap (10 x 20m)": EnergyConfig(10, 20, 1),
        "Big cap (20 x 30m)":   EnergyConfig(20, 30, 1),
    }
    print(f"{'design':24}{'full in':>9}{'levels/day':>12}{'wasted':>9}")
    for name, cfg in designs.items():
        r = simulate_day(cfg, sessions)
        print(f"{name:24}{minutes_to_full(cfg) / 60:>8.1f}h"
              f"{r.levels_played:>12}{r.waste_rate:>9.0%}")

    cfg = designs["Medium cap (10 x 20m)"]
    print(f"\nCap needed to cover an 8h night at 20m/pt: "
          f"{cap_for_gap(cfg, 8 * 60)} points")
    print(f"Full refill at 15 gems per hour skipped: "
          f"{refill_gem_price(cfg, 15)} gems")
