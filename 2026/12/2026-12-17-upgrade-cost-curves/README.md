# Upgrade Cost Curves: Matching Cost Growth to Income Growth

## What
Almost every progression system — idle generators, builder upgrades, hero levels, card upgrades — prices level *L* with a **cost curve**: polynomial (`base × L^p`) or geometric (`base × g^(L−1)`). But the player never experiences the cost curve on its own. They experience the **wait** — the hours of play (or idle time) it takes to afford the next upgrade — which is cost divided by the income they have at that point. So designing an upgrade curve really means designing the *ratio* between two curves: how fast costs grow compared with how fast income grows.

## Why it matters
Say you run an idle tycoon game. A designer copies the "industry standard ×1.15 per level" cost multiplier onto a generator whose output grows **linearly** (+20 coins/hour per level). The first upgrades take minutes, so the game feels great in playtests. By level 23, though, one upgrade takes longer than a 4-hour session, and the last upgrade takes 77 hours. D7 retention drops right where the curve turns into a wall, and the team blames content. The ×1.15 works in real idle games only because income compounds too, through multipliers, prestige and new generators. Copying the cost curve without the income curve is one of the most common causes of mid-game churn.

## How it works
```
wait(L)  = cost(L+1) / income(L)                  hours to afford next level
stretch  = wait(last) / wait(first)               1 = flat pacing, >>1 = wall
total    = Σ wait(L)                              time-to-max for the system
```
The growth in wait per level is roughly cost growth divided by income growth:

| Cost curve | Cost growth per level | Linear income | Compounding income ×g |
|---|---|---|---|
| `L^p` | `((L+1)/L)^p`, steep early, → 1 later | wait grows ~`L^(p−1)` | wait shrinks (players outrun the content) |
| `g^L` | constant `g` | wait grows ~`g^L / L` (explodes) | **flat** wait |

Output of `upgrade_curves.py` (50 levels, income `100 + 20·(L−1)` coins/h, all costs set so the first upgrade takes ~1 h; "wall@" = first level whose wait is over a 4 h session):

```
curve                       total_h   first     last  stretch  wall@
poly L^2 (base 25)           1436.6    1.00     59.0     59.0      5
poly L^3 (base 12.5)        24672.6    1.00   1474.1   1474.1      3
geo x1.15 (base 87)           703.7    1.00     77.3     77.3     23
geo x1.1288 (14 days)         336.0    0.98     31.1     31.7     28
geo x1.15 / income x1.15       56.3    1.15      1.1      1.0      -
```
Reading it: polynomial curves front-load their growth (level 1→2 is a 4× jump for `L^2`), so they hit the wall early but flatten later. Geometric curves feel smooth for a long time and then explode. When income compounds at the same rate, pacing is perfectly flat. That flat baseline is what you then deliberately bend upward with milestone "walls" placed in front of monetization or prestige.

## Example
`upgrade_curves.py` provides cost builders (`polynomial_cost`, `geometric_cost`), income builders (`linear_income`, `geometric_income`), `wait_times()` to compute the per-level wait, `pacing_report()` to summarize total, first and last wait plus stretch, and `first_level_over()` to find the first level where a session no longer buys an upgrade. `solve_growth_for_target()` uses bisection to find the geometric multiplier that makes time-to-max equal a target, here 14 days (×1.1288). That is how you turn a content-roadmap requirement ("this system should last two weeks") into a curve parameter. `test_upgrade_curves.py` checks the formulas, flat pacing under matched growth, the solver's accuracy and input validation.

```
python3 upgrade_curves.py
python3 -m unittest -v test_upgrade_curves
```

## Pitfalls
- **Tuning cost in isolation.** Always plot wait = cost/income. Reviewing a cost table on its own hides every wall.
- **Ignoring all income sources.** Real income includes event rewards, ads, offline earnings and IAP. If you add a new source later, every wait shrinks and content is consumed faster.
- **Saving assumption.** The model assumes players save for one upgrade. When several upgrade tracks compete for the same currency, effective waits grow, so model the whole currency budget (see the sink/source entry).
- **Unintended walls.** A deliberate wall in front of prestige or a starter offer is a design choice. An accidental one at level 5 is a churn bug. Make sure walls show up only where you planned them.
- **Floating-point blow-ups.** Geometric costs reach 1e30+ quickly, so plan number formatting (K/M/B/aa) and save-file types early.

## Takeaways
- Pacing is the **ratio** of cost growth to income growth. Match them for flat waits, then add walls on purpose.
- Polynomial curves bite early and flatten later. Geometric curves stay smooth, then explode unless income compounds too.
- Start from a target time-to-max and solve for the curve parameter, rather than picking a multiplier and finding out the pacing afterward.

## Further reading
- *Game Balance* — Ian Schreiber & Brenda Romero (chapters on progression and cost curves)
- "The Math of Idle Games" (Parts I–III) — Anthony Pecorella, Kongregate developer blog / GDC talk
- *Free-to-Play: Making Money From Games You Give Away* — Will Luton
