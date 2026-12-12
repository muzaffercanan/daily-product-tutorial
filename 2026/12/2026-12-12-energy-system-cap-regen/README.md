# Energy Systems: Sizing the Cap and Regen Rate Around Real Sessions

## What
An **energy (stamina) system** gates play: each level costs energy, energy regenerates over time, and the bar has a **cap**. Three numbers define it — cap, regen time per point and cost per level — and together they decide how much a player can play per day, how often they are pulled back into the game, and how much demand exists for refills. The key, often-missed fact: regen **stops at the cap**. Any time a player is away longer than *cap × regen time*, the energy they would have earned is simply lost. That lost energy is the **waste rate**, and it, not the headline regen rate, determines real daily play.

## Why it matters
Picture a match-3 with lives/energy. A designer proposes "faster regen, 20 minutes per point, cap 10" to make the game feel more generous. On paper that is 72 points a day versus 48 at 30 minutes. But a typical casual player opens the game four times a day — commute, lunch, evening, bedtime — with gaps of 4–9 hours. A 10-point bar fills in 3.3 hours, so ~44% of the regen is wasted and the player gets 40 levels, while a slower but larger bar (20 × 30 min) gives 48 levels with zero waste. The "generous" change mostly changed nothing for the players it targeted, yet it did weaken refill demand for heavy players. Getting the shape right affects session count, progression speed through content (the content treadmill) and IAP/rewarded-ad refill revenue.

## How it works
```
time_to_full  = (cap − current) × regen_minutes
regen_per_day = 1440 / regen_minutes
energy gained in a gap g = min(g / regen_minutes, cap − energy_at_last_exit)
waste_rate    = (regen_per_day − energy_actually_banked) / regen_per_day
```

| Design | Full in | Regen/day | Levels/day (4 sessions) | Wasted |
|---|---|---|---|---|
| 5 × 30 min | 2.5 h | 48 | 20 | 58% |
| 10 × 20 min | 3.3 h | 72 | 40 | 44% |
| 20 × 30 min | 10 h | 48 | 48 | 0% |

Rules of thumb that fall out:
- **Cap sets per-session length; regen sets return frequency.** A cap shorter than the player's typical gap turns regen speed into a mostly cosmetic number.
- To protect the overnight gap, `cap ≥ gap / regen_minutes` (8 h at 20 min/pt → 24 points). Many games instead let the cap be small *on purpose* and use push notifications ("your lives are full!") to pull players back — a retention lever with a churn cost.
- **Refill pricing** is usually anchored to the time it skips: `price = hours_to_full × gems_per_hour`. Keep it consistent with other timer skips in the economy so players see one coherent exchange rate.

## Example
`energy_system.py` simulates a day for any `EnergyConfig(max_energy, regen_minutes, cost_per_level)` and a list of session start times. At each session the player spends energy until they cannot afford a level; between sessions energy regenerates continuously up to the cap, and overflow is counted as waste. It runs two days and reports the second, so the result is steady-state rather than biased by a full bar at midnight. Helpers give `minutes_to_full`, `cap_for_gap` (cap needed to cover a gap without waste) and `refill_gem_price` (skip-timer anchored price). Running it prints the table above; `test_energy_system.py` checks regen totals, the waste math, the invariant that spent energy never exceeds regenerated energy, and edge cases.

```
python3 energy_system.py
python3 -m unittest -v test_energy_system
```

## Pitfalls
- **Designing for the average gap.** Session gaps are skewed; use your real session-start distribution per segment (casual vs. engaged) — they need different caps, and waste differs wildly between them.
- **Ignoring fail rates.** If energy is only spent on *lost* attempts (lives), effective cost per level depends on difficulty; a hard-level spike silently tightens the gate.
- **Over-tight gates in FTUE.** Running out of energy in the first session is a classic D1 killer. Many games grant unlimited energy for the first hour or let the bar overflow from rewards.
- **Inflating the cap via rewards** (overflow above cap) without counting it as a currency source — it is one, and it feeds into sink/source balance.
- **Changing regen live** without a holdout: the effect on refill revenue and session count only shows in a controlled test.

## Takeaways
- Measure the **waste rate** per segment; regen beyond the cap is not generosity, it is lost energy.
- Size the cap to the player's real gaps, and use regen speed to tune how often they return.
- Price refills from the time they save, on the same exchange rate as other timer skips.

## Further reading
- *Game Balance* — Ian Schreiber & Brenda Romero (chapters on economies and time-gating)
- Deconstructor of Fun — articles on energy systems and match-3 monetization
- *Free-to-Play: Making Money From Games You Give Away* — Will Luton
