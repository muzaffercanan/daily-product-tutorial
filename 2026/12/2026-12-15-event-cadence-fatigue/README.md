# Event Cadence: Fitting Event Fatigue to Choose the Gap Between Events

## What
Every LiveOps team eventually asks "how often should we run events?". More events mean more revenue moments, but players have finite time, attention and currency: an event that starts the day after another one ends draws fewer participants than one that follows a week of rest. **Event fatigue** is that drop in participation as a function of the rest gap. If you fit a simple recovery curve to your own event history, you can turn the cadence debate into a calculation: pick the gap that maximizes **incremental event revenue per calendar day**, not per event.

## Why it matters
A mid-core squad RPG runs 3-day "Raid Rush" events. The economy team wants them back-to-back ("events print money"), while the community team reports burnout. Both are right: back-to-back events double the number of events per month but each one reaches only ~12% of DAU instead of ~35%, and event days also cannibalize some regular shop spend. Looking per event, long gaps always win; looking per month, short gaps look better until fatigue kicks in. The right answer sits in between, and it is different for every game because the **recovery time constant** depends on your audience and how demanding your events are.

## How it works
1. **Collect history.** For each past event of the same type: rest days since the previous event ended, and participation rate (e.g. share of DAU reaching milestone 1). Control for other concurrent changes where possible.
2. **Fit a saturating recovery curve:**

```
p(gap) = p_max · (1 − e^(−gap / τ))
```
`p_max` = participation after full rest, `τ` = days to recover ~63% of it. For a fixed `τ` the model is linear in `p_max`, so `p_max = Σxy / Σx²` with `x = 1 − e^(−gap/τ)`; we grid-search `τ`.

3. **Score each cadence** over one repeating cycle of `event_len + gap` days:

```
revenue/day = [DAU · p(gap) · ARPPU_event − cannibalization · event_len] / (event_len + gap)
```

```
participation
  p_max ┤             ___________-------
        │        _.-''
        │     .-'          short gap: many events, few players
        │   /              long gap : few events, many players
        │ /
      0 ┼──────────────────────────────▶ rest days
```

## Example
`event_cadence.py` fits the curve to eight historical events (gaps 1–14 days), then evaluates gaps 1–21 for a 3-day event with 200k DAU, $0.45 event revenue per participant and $2,500/day of cannibalized shop spend.

```
fitted p_max=0.393  tau=2.8 days
 gap  particip.  cycle     $/day
   1      11.8%      4       783
   3      25.9%      6     2,629
   4      29.9%      7     2,774  <- best
   7      36.1%     10     2,500
  14      39.1%     17     1,627
Best gap: 4 rest days (7-day cycle), $2,774/day
```

A weekly cycle beats both back-to-back events (3.5× more revenue/day than gap=1) and a "big event every 2.5 weeks" plan (+70%). Note the curve is flat near the optimum (gaps 3–6 are within 5%), so the PM can choose the gap that fits content production and the weekly calendar. `test_event_cadence.py` checks that the fit recovers known parameters, the revenue formula, and that slower recovery or higher cannibalization push the optimal gap longer.

Run: `python3 event_cadence.py` and `python3 -m unittest -v test_event_cadence`.

## Pitfalls
- **Confounders in history.** Event types, rewards and seasonality differ; fit per event archetype and exclude events overlapping big updates or holidays.
- **Revenue per day is not the only objective.** Very dense calendars raise long-term churn and burn out whales, which this short-term model does not see — check D30 retention and payer churn when you shorten gaps.
- **Overlapping events** (a small and a big one in parallel) are not "zero gap"; model them by event type or each one's share of player time.
- **Fatigue is segment-specific.** Whales recover faster than casual players; a single τ can hide that.
- **Extrapolation.** If you never tested gaps under 3 days, the fitted curve below 3 is a guess — run a holdout test before committing.

## Takeaways
- Optimize **revenue per calendar day**, not per event; per-event metrics always favor long gaps.
- A two-parameter recovery curve (`p_max`, `τ`) fitted to your own events is enough to turn cadence debates into numbers.
- The optimum is usually a flat plateau — use the slack to align with production capacity and weekly rhythms.

## Further reading
- *Game Analytics: Maximizing the Value of Player Data* — Seif El-Nasr, Drachen & Canossa (eds.)
- *Free-to-Play: Making Money From Games You Give Away* — Will Luton
- GDC Vault talks on LiveOps calendar planning (e.g. sessions in the GDC "Free to Play Summit" track)
