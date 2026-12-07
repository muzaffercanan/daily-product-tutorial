"""Gacha pity calculator: exact pull distribution with soft and hard pity.

Given a base drop rate, a soft-pity ramp and a hard-pity cap, compute the
probability that the top-rarity item first drops on pull k, then derive the
numbers a PM actually needs: effective rate, expected pulls/cost, percentiles
and the share of players who hit hard pity.
"""
import random
from dataclasses import dataclass


@dataclass(frozen=True)
class PityConfig:
    base_rate: float        # per-pull chance before soft pity, e.g. 0.01
    soft_start: int         # first pull number with a boosted rate
    soft_step: float        # added to the rate per pull from soft_start on
    hard_pity: int          # pull number that guarantees the drop
    cost_per_pull: int = 160  # hard currency per pull

    def __post_init__(self):
        if not 0 < self.base_rate < 1:
            raise ValueError("base_rate must be in (0, 1)")
        if not 1 <= self.soft_start <= self.hard_pity:
            raise ValueError("need 1 <= soft_start <= hard_pity")
        if self.soft_step < 0:
            raise ValueError("soft_step must be >= 0")


def rate_at(cfg: PityConfig, pull: int) -> float:
    """Drop chance on pull number `pull` (1-indexed), given no drop yet."""
    if pull >= cfg.hard_pity:
        return 1.0
    if pull < cfg.soft_start:
        return cfg.base_rate
    boosted = cfg.base_rate + cfg.soft_step * (pull - cfg.soft_start + 1)
    return min(1.0, boosted)


def first_drop_pmf(cfg: PityConfig) -> list:
    """pmf[k-1] = P(first drop happens exactly on pull k)."""
    pmf, survive = [], 1.0
    for k in range(1, cfg.hard_pity + 1):
        p = rate_at(cfg, k)
        pmf.append(survive * p)
        survive *= 1 - p
        if survive == 0:
            break
    return pmf


def summarize(cfg: PityConfig) -> dict:
    pmf = first_drop_pmf(cfg)
    expected = sum(k * p for k, p in enumerate(pmf, start=1))
    cdf, percentiles, targets = 0.0, {}, (0.5, 0.9, 0.99)
    for k, p in enumerate(pmf, start=1):
        cdf += p
        for t in targets:
            if t not in percentiles and cdf >= t - 1e-12:
                percentiles[t] = k
    return {
        "expected_pulls": expected,
        "effective_rate": 1 / expected,  # long-run drops per pull
        "expected_cost": expected * cfg.cost_per_pull,
        "p50": percentiles[0.5],
        "p90": percentiles[0.9],
        "p99": percentiles[0.99],
        "hit_hard_pity": pmf[-1] if len(pmf) == cfg.hard_pity else 0.0,
        "drop_before_soft": sum(pmf[: cfg.soft_start - 1]),
    }


def simulate(cfg: PityConfig, players: int = 20000, seed: int = 7) -> float:
    """Monte Carlo sanity check: mean pulls to first drop."""
    rng, total = random.Random(seed), 0
    for _ in range(players):
        k = 1
        while rng.random() >= rate_at(cfg, k):
            k += 1
        total += k
    return total / players


if __name__ == "__main__":
    configs = {
        "no soft pity": PityConfig(0.01, 80, 0.0, 80),
        "soft @60 +5%": PityConfig(0.01, 60, 0.05, 80),
        "soft @50 +3%": PityConfig(0.01, 50, 0.03, 80),
    }
    print(f"{'config':<14}{'E[pulls]':>9}{'eff.rate':>9}{'E[gems]':>9}"
          f"{'p50':>5}{'p90':>5}{'p99':>5}{'hard%':>7}{'MC':>7}")
    for name, cfg in configs.items():
        s = summarize(cfg)
        print(f"{name:<14}{s['expected_pulls']:>9.1f}{s['effective_rate']:>9.2%}"
              f"{s['expected_cost']:>9.0f}{s['p50']:>5}{s['p90']:>5}{s['p99']:>5}"
              f"{s['hit_hard_pity']:>7.1%}{simulate(cfg):>7.1f}")
