# FTUE Funnel: Prioritizing Tutorial Fixes by D1 Lift, Not Drop-off

## What
The **FTUE (first-time user experience) funnel** tracks how many new installs reach each onboarding step — app open, loading done, first level start, first win, first booster tutorial, and so on — until the tutorial is complete. Most teams then fix the step with the **biggest drop-off**. That's a weak rule. A better question is: *if we win back some of the players who quit at this step, how many more of them come back tomorrow?* This entry ranks FTUE steps by **expected D1 retention lift** by combining step conversion with the D1 retention of players who stopped at each step.

## Why it matters
Take a match-3 game with 20k installs from one UA cohort. The booster tutorial loses the most players (1,800), so it lands at the top of the backlog. But players who quit there had already won a level, and 22% of them come back on D1 anyway. Getting them past the booster step is worth less than it looks. The 1,600 players lost at `level_1_start`, a black screen or tap-to-play confusion, have only 10% D1, and every later step is still ahead of them. In the example, fixing the earlier and smaller leak is worth **more** D1. Because D1 drives D7, LTV and ROAS payback, choosing the wrong FTUE fix costs a sprint and a UA budget's worth of retention.

## How it works
For each step *i* we have `reached_i` and `d1_stop_i`, the D1 of players whose last FTUE event was step *i*. Completers have `d1_complete`.

```
p_pass_i      = reached_{i+1} / reached_i
V_pass_last   = d1_complete
V_pass_i      = p_pass_{i+1} · V_pass_{i+1} + (1 − p_pass_{i+1}) · d1_stop_{i+1}
                 (computed backwards from the end of the funnel)

lift_i (pp)   = recovery × lost_i × (V_pass_i − d1_stop_i) / installs
```

`V_pass_i` is the expected D1 of a player who gets *past* step *i*, after the drop-off still waiting further down the funnel. The gap `V_pass_i − d1_stop_i` is what each rescued player is worth. Multiply by the number lost and an assumed recovery rate (here 25%, a realistic win for a UX fix) to get the size of the opportunity.

```
installs 20000 ─▶ load 18600 ─▶ L1 start 18100 ─▶ L1 win 16500 ─▶ booster 15900 ─▶ name 14100 ─▶ L3 win 13700 ─▶ done 12900
```

Each step also gets a **Wilson 95% interval** on its conversion, so a "drop" measured on a few hundred players isn't mistaken for a real problem.

## Example
`ftue_funnel.py` defines a `Step(name, reached, d1_if_stop)` and `analyse(steps, completed, d1_completed, recovery)`. The function checks that the funnel never increases, walks backwards to compute `V_pass` for every step, and returns the modeled baseline D1 plus rows sorted by D1 lift. Run `python3 ftue_funnel.py`:

```
step                 conv         95% CI   lost  V(pass)  D1 lift
level_1_start       91.2%  [90.7%,91.6%]   1600    41.2%    0.62pp
app_open            93.0%  [92.6%,93.3%]   1400    37.6%    0.59pp
booster_tutorial    88.7%  [88.2%,89.2%]   1800    44.7%    0.51pp
```

The step with the most players lost ranks only third. The tests (`python3 -m unittest test_ftue_funnel`) check that the modeled baseline D1 matches a direct weighted count, check the backward `V_pass` recursion by hand, and check that recovering every lost player can never push D1 above the completers' D1.

## Pitfalls
- **Correlation, not causation.** Players who quit early are often low-intent (bad UA traffic, wrong genre). A rescued player may retain worse than `V_pass` suggests, so treat lift as an upper bound and confirm it with an A/B test.
- **Event hygiene.** Missing or duplicate events (an SDK firing before consent, a step skipped on re-install) can produce fake drops. Make sure counts never increase down the funnel before reading anything into them.
- **Mixed cohorts.** Blending iOS and Android, or organic and paid traffic, hides step problems that only affect one segment, such as a slow asset download on low-end Android. Segment the funnel.
- **Time-to-step matters.** A step can convert well but take 90 seconds. Look at the median duration per step alongside conversion.
- **Don't over-shorten.** Cutting tutorial steps raises completion but can hurt D7 if players never learn the meta. Watch D7 as a guardrail.

## Takeaways
- Rank FTUE fixes by **lost players × D1 value gap**, not by raw drop-off percentage.
- Early, technical drops (loading, first tap) often matter most because every later step is still ahead of those players.
- Use confidence intervals and segmentation before acting, and validate the predicted lift with an A/B test.

## Further reading
- *The Gamer's Brain* — Celia Hodent (CRC Press, 2017), chapters on onboarding and usability.
- *Game Analytics: Maximizing the Value of Player Data* — Seif El-Nasr, Drachen & Canossa (Springer, 2013).
- Deconstructor of Fun — blog and podcast, many FTUE teardowns of top mobile games.
- Wilson, E. B. (1927). "Probable Inference, the Law of Succession, and Statistical Inference." *JASA*.
