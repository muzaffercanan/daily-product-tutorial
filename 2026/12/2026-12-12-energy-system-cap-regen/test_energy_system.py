import unittest

from energy_system import (EnergyConfig, cap_for_gap, minutes_to_full,
                           refill_gem_price, simulate_day)


class TestEnergySystem(unittest.TestCase):
    def test_minutes_to_full(self):
        cfg = EnergyConfig(10, 20, 1)
        self.assertEqual(minutes_to_full(cfg), 200)
        self.assertEqual(minutes_to_full(cfg, current=7), 60)
        self.assertEqual(minutes_to_full(cfg, current=12), 0)

    def test_regen_matches_day_length(self):
        r = simulate_day(EnergyConfig(5, 30, 1), [480, 1200])
        self.assertAlmostEqual(r.energy_regenerated, 1440 / 30)

    def test_tight_cap_wastes_regen(self):
        # 4 sessions, each starts with a full 5-point bar -> 20 levels.
        r = simulate_day(EnergyConfig(5, 30, 1), [480, 750, 1140, 1380])
        self.assertEqual(r.levels_played, 20)
        self.assertAlmostEqual(r.energy_wasted, 48 - 20)

    def test_big_cap_wastes_nothing(self):
        r = simulate_day(EnergyConfig(20, 30, 1), [480, 750, 1140, 1380])
        self.assertEqual(r.levels_played, 48)
        self.assertAlmostEqual(r.waste_rate, 0.0)

    def test_levels_never_exceed_regen(self):
        for sessions in ([0], [100, 900], list(range(0, 1440, 60))):
            cfg = EnergyConfig(8, 15, 3)
            r = simulate_day(cfg, sessions)
            spent = r.levels_played * cfg.cost_per_level
            self.assertLessEqual(spent, r.energy_regenerated + 1e-9)

    def test_cap_for_gap_rounds_up(self):
        cfg = EnergyConfig(10, 20, 1)
        self.assertEqual(cap_for_gap(cfg, 480), 24)
        self.assertEqual(cap_for_gap(cfg, 481), 25)

    def test_refill_price(self):
        self.assertEqual(refill_gem_price(EnergyConfig(10, 20, 1), 15), 50)

    def test_rejects_bad_session(self):
        with self.assertRaises(ValueError):
            simulate_day(EnergyConfig(5, 30, 1), [1500])


if __name__ == "__main__":
    unittest.main()
