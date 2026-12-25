# Offer Price Ladders: Step Up After a Purchase, Step Down After a Decline

> ⚠️ Not fully sourced: this run's network policy blocked every source page (GameAnalytics, Game Developer, the Android Developers Blog and Wikipedia all returned a proxy 403 or failed to resolve), so no source could be opened and read. The entry relies on a simulation and general practice. All numbers below come from the illustrative model or are labelled `(assumption)`.

## What
An **offer price ladder** is a simple, rules-based way to personalize LiveOps offers without a machine-learning model. You pick a fixed set of store price points (the "rungs", e.g. $0.99 → $99.99). Each player has a current rung, and every offer slot (an event, a daily shop refresh, a level-up popup) shows them one pack at that rung. If they **buy**, the next offer steps **up** one rung. If they **decline** `d` times in a row, it steps **down** one rung. Each player soon settles near the highest price they will pay. This entry compares it with a single fixed price, tuning the start rung and the step-down speed (`d`).

## Why it matters
Take a match-3 game that runs a "Holiday Bundle" in every weekly event. With a single $4.99 bundle, the $0.99 buyers never convert and the $50 spenders are under-served. A $0.99 bundle converts more but caps revenue per buyer. A ladder prices each group separately, using only purchase history. It is also a good baseline for A/B testing model-based "next best offer" systems.

## How it works
The purchase model in `ladder.py` (all illustrative):

```
WTP_i ~ LogNormal(median=$3, σ=1.1) for the 8% of players who are payers; 0 for the rest   (assumption)
P(buy | price) = 1 / (1 + exp((ln price − ln WTP_i) / 0.35))   # 50% when price = WTP
```

The ladder rule:

```
          buy → rung+1                 d declines → rung−1
 $0.99 ─ $1.99 ─ [$4.99] ─ $9.99 ─ $19.99 ─ $49.99 ─ $99.99
                    ▲ current rung
```

Results (20,000 players, 20 offer slots each, seeded):

| policy | rev / player | payer conv. | buys / buyer | avg price |
|---|---|---|---|---|
| fixed $0.99 | 1.31 | 7.9% | 16.82 | 0.99 |
| fixed $4.99 | 2.79 | 6.0% | 9.34 | 4.99 |
| fixed $9.99 | 2.73 | 4.2% | 6.46 | 9.99 |
| ladder start $0.99, d=2 | 2.88 | 7.9% | 7.01 | 5.21 |
| ladder start $1.99, d=2 | 2.98 | 7.9% | 6.40 | 5.90 |
| **ladder start $1.99, d=1** | **3.34** | **7.9%** | 9.39 | 4.52 |
| ladder start $4.99, d=3 | 2.68 | 7.8% | 4.43 | 7.71 |

In this model the best ladder earns about 20% more per player than the best fixed price ($3.34 vs. $2.79). It keeps the conversion of the $0.99 offer, because repeated declines lead down to $0.99. Two choices matter:
- **Step-down speed.** With `d=1` a player who declines at a price above their WTP gets a cheaper offer straight away. With `d=2` or `d=3`, scarce slots are wasted on offers they won't buy.
- **Start rung.** Starting high ($4.99) gives the highest average price but the lowest revenue, because many slots are spent working down to the price players can afford.

## Example
`ladder.py` uses the standard library only.
- `buy_probability` is the logistic purchase curve in log-price space.
- `make_players` draws a seeded population that is mostly non-payers, with log-normal WTP for the payers.
- `run_player` plays one player through `slots` offers under the `fixed` or `ladder` policy.
- `simulate` adds up revenue per player, payer conversion, purchases per buyer and average transaction price.

Run `python3 ladder.py` for the table and `python3 -m unittest -v test_ladder` for the tests (curve midpoint, non-payers, whale climb, ladder vs. fixed $4.99, KPI consistency).

## Pitfalls
- **The model has no memory of prices.** Players remember prices. If a decline leads to a cheaper offer within a day, players learn to wait for it. Add cooldowns, or step down only in the next event.
- **Fairness and perception.** Two friends who compare shops and see different prices for the "same" bundle may complain. Vary the pack contents across rungs rather than showing the same pack at different prices, and check local consumer-protection law on personalized pricing.
- **Avoid a ratchet with no exit.** Stepping up after every purchase can push a mid-spender to $49.99 offers they will never accept. Cap the climb per event.
- **Economy side effects.** Higher rungs usually carry more hard currency. A ladder that works well also adds more currency to the economy, so budget it with the economy owner.
- **Measure the right thing.** Test against a fixed-offer holdout and compare revenue per player, not average price. The $4.99-start row has the highest average price but the lowest revenue.

## Takeaways
- A step-up/step-down ladder personalizes prices using only purchase history, and in this model it beat the best single price by about 20%.
- Step down quickly (`d=1`) and start low: wasted offer slots cost more than slightly low prices.
- Judge a ladder on revenue per player and conversion against a fixed-offer holdout, and add cooldowns so players can't game the step-down.

## Sources
None could be opened in this run (see the warning at the top).

## Further reading (not consulted: found in search results, but could not be opened in this run)
- "Personalizing offers for in-app monetization" (Crazy Panda case study), GameAnalytics blog.
- "Dynamic pricing, personalized offers and modern gaming", Game Developer (written by a pricing vendor).
- "5 tips to help you improve game-as-a-service monetization", Android Developers Blog, 2016.
- "Improving LTV with personalized LiveOps offers: Hill Climb Racing 2 case study", Jakub Marek (conference slides).
