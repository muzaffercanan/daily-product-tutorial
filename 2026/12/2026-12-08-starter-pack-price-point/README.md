# Starter Pack Pricing: Picking the Price Point for First-Purchase Conversion

## What
A **starter pack** is a one-time, heavily discounted bundle shown to players who have never paid (e.g. "Day-3 Starter Pack: 500 gems + 3 boosters + exclusive skin, $1.99"). Its job is not to make money on its own — it is to turn a non-payer into a payer. Picking its price is a trade-off: a cheaper pack converts more players but earns less per sale. The right price maximises **pack revenue + the incremental future revenue of the new payers it creates**, not the revenue shown on the offer dashboard.

## Why it matters
In a casual **match-3**, typically only 2–5% of players ever pay. Data across F2P games consistently shows that the hardest purchase is the first one: once a player has entered payment details and spent once, their probability of a second purchase is many times higher than a non-payer's probability of a first. If the PM picks the price that tops the "starter pack revenue" chart — say $2.99 — they can leave tens of percent of total value on the table, because the $0.99 tier would have created far more payers who go on to buy piggy banks, battle passes and coin packs.

The opposite mistake is just as real: in a **mid-core RPG** where new payers' follow-on spend is low or mostly from players who'd have converted anyway, a $0.99 pack just discounts revenue you were going to get.

## How it works
Model conversion among eligible non-payers as a logistic curve in log-price:

```
conv(p)       = max_conv / (1 + (p / p50)^steepness)
pack_rev(p)   = conv(p) × p × (1 − store_fee)
total(p)      = pack_rev(p) + conv(p) × (1 − anyway_share) × follow_on_value
```

- `p50` — price where conversion is half of its ceiling; `steepness` — price sensitivity.
- `follow_on_value` — net revenue a *new* payer generates after the pack (e.g. 90-day).
- `anyway_share` — buyers who'd have become payers without the pack (they add no incremental follow-on; you only gave them a discount).

Because `pack_rev` has an interior maximum but the follow-on term grows with conversion, adding follow-on value always pulls the optimum **down** the price ladder:

```
value
 │\              total value  (peaks at a low tier)
 │ \___
 │   ‾‾\___   ___ pack revenue (peaks mid-ladder)
 │  __/‾‾‾‾\‾‾‾‾\____
 └────────────────────── price tier
  0.99 1.99 2.99 4.99 9.99
```

## Example
`starter_pack.py` evaluates real store price tiers ($0.99 … $19.99) for a cohort of 100k day-3 non-payers in a match-3 (12% ceiling conversion, `p50` $3, 35% "anyway" buyers, $6 follow-on value):

```
  price    conv   pack rev  total val
$  0.99  10.82% $    7,499 $   49,703
$  1.99   8.33% $   11,608 $   44,108
$  2.99   6.02% $   12,600 $   36,078
$  4.99   3.19% $   11,128 $   23,553
best for pack revenue: $2.99
best for total value:  $0.99
```

$2.99 wins the offer dashboard; $0.99 creates ~38% more total value. `best_price()` takes any objective function, so you can plug in your own LTV model. Run `python3 starter_pack.py` and `python3 -m unittest test_starter_pack`.

## Pitfalls
- **Measuring the pack in isolation.** A/B test price tiers on *cohort revenue per eligible player over 30–90 days*, not pack revenue or pack conversion.
- **Ignoring "anyway" buyers.** Starter packs also catch players who were about to buy a regular pack; estimate `anyway_share` from a holdout that sees no starter pack.
- **Anchoring damage.** A pack worth "1000% value" can make regular store prices feel bad and depress later ARPPU — follow-on value is not constant across tiers.
- **Price ladder gaps.** The parameter curve is only an estimate; test 2–3 adjacent tiers rather than trusting the model blindly.
- **Regional pricing.** `p50` differs hugely by market; use tier-equivalents per country, not a converted USD price.

## Takeaways
- A starter pack's KPI is incremental payers and cohort revenue, not the pack's own revenue.
- The higher the follow-on value of a new payer, the cheaper the pack should be.
- Use a no-offer holdout to measure how many buyers would have paid anyway.

## Further reading
- *Free-to-Play: Making Money from Games You Give Away* — Will Luton
- *Freemium Economics* — Eric Benjamin Seufert
- Deconstructor of Fun — articles on starter packs and first-purchase offers
- GDC talks on F2P offer design and pricing experiments (GDC Vault)
