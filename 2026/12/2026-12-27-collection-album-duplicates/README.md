# Collection Albums: Coupon-Collector Math & Sizing the Duplicate Exchange

> ⚠️ Partly sourced: most web hosts (Wikipedia, GameAnalytics, Game Developer, game help centres, arXiv) were blocked by this run's network policy. The three sources I could read are GitHub pages. They support the probability formulas and one real-world album simulation. They contain **no mobile-game benchmarks**, so every game number below is illustrative or labelled `(assumption)`.

## What
A **collection album** is a meta feature in which players get random cards (from chests, event rewards or level completions) and finish themed **sets** for a prize. Underneath, it is the **coupon collector's problem**: if each drop is one of *n* cards, how many drops does it take to own all of them? For *n* equally likely cards the answer is **n · Hₙ** drops on average, where Hₙ = 1 + 1/2 + … + 1/n [1]. That number grows faster than *n*, and most of the drops turn into **duplicates**. A **duplicate exchange** turns those duplicates into a currency ("stars") that buys a chosen missing card. It is the main lever a PM has for deciding how long a set takes to finish.

## Why it matters
Picture a match-3 that launches a 50-card album for a 4-week season. If cards drop uniformly, the average player needs about 225 drops, 78% of them duplicates. The very last card alone costs about 50 drops (see the Example). That tail is where players quit the feature, or where a "missing card" offer earns money. Real albums show the same shape: a simulation of Panini's 638-sticker 2022 World Cup album found a mean of about 902 five-sticker packs, a standard deviation of about 163, and 1,108 packs to be 90% sure of finishing [3]. The PM should choose the tail length on purpose.

## How it works
- **Mean, uniform:** E[T] = n · Hₙ ≈ n·ln n. The step from k−1 to k owned cards costs n/(n−k+1) drops, so the last card alone costs *n* [1].
- **Completion probability:** P(T ≤ t) = Σₖ (−1)ᵏ C(n,k) (1 − k/n)ᵗ, which is inclusion-exclusion over the cards still missing [1]. The general form, with one probability per card, is the same sum over subsets [1]. Use it to find P50/P90 drop counts.
- **Rarity weights:** with unequal probabilities the rarest card dominates. If an epic has weight 1 out of 69, the expected wait for it alone is 69 drops. BioCCP computes expectations, standard deviations and success probability by sample size for unequal probabilities and *m* copies [2].
- **Duplicate exchange:** each duplicate gives 1 star, and *c* stars buy any missing card. This caps the tail: after enough drops a player can always buy the remaining cards.

```
drops ──►  [new][new][new][dup][new][dup][dup][dup]...[dup][dup][LAST]
            ^ fast early progress            ^ long dry tail = churn or offer point
exchange:  dupes ─► stars ─► buy the rarest missing card ─► tail cut off
```

## Example
`collection_sim.py` has two parts:
1. **Uniform album (n = 50).** It computes n·Hₙ = 225.0, the duplicate share (78%), and the P90 drop count (306) from the exact inclusion-exclusion formula.
2. **Rarity-weighted set** (illustrative: 6 commons with weight 10, 2 rares with weight 4, 1 epic with weight 1). It runs a seeded Monte Carlo over 4,000 players, with and without an exchange at 10, 5 or 3 duplicates per card:

| exchange | mean | P50 | P90 |
|---|---|---|---|
| none | 76.1 | 54 | 160 |
| 10 dupes | 22.7 | 23 | 27 |
| 5 dupes | 17.4 | 17 | 21 |
| 3 dupes | 14.3 | 15 | 17 |

Even an expensive exchange cuts the P90 from 160 to 27 drops. Without it, unlucky players wait about 3× longer than the median. `test_collection_sim.py` checks the closed forms on small cases, checks that the simulation matches n·Hₙ, and checks that adding an exchange never slows completion.

## Pitfalls
- **Designing to the mean.** The mean hides a long right tail. Set targets on P50 and P90 completion within the season length, not on average drops.
- **Pricing the exchange too cheaply.** At 3 dupes per card the set finishes barely slower than the 9-drop minimum, and the album stops being a long-term goal. Too expensive, and it never fires within the season.
- **Ignoring pack structure.** Multi-card packs, guaranteed-rarity slots and "no duplicate within a pack" rules change the numbers. Model the real drop rules, not one card at a time.
- **Loot-box disclosure.** If players can buy card packs with real money, publish drop odds and check local rules on paid random items (assumption: rules vary by platform and country, and they were not checked in this run).

## Takeaways
- Completing *n* uniform cards costs about n·ln n drops, and the last card alone costs *n*. Most of the journey is duplicates.
- Use the inclusion-exclusion CDF or a simulation to set **P50/P90 completion targets** against the season length.
- A duplicate exchange is the tail-control dial. Tune its price so that P90 completion lands where design wants it.

## Sources
1. "CouponCollector" (`coupcoll.py`: inclusion-exclusion completion probability, n·Hₙ mean, median and mode), ScifiGemini0616, GitHub, year not stated. https://github.com/ScifiGemini0616/CouponCollector (code: https://raw.githubusercontent.com/ScifiGemini0616/CouponCollector/main/coupcoll.py)
2. "BioCCP.jl" README (coupon collector with unequal probabilities, m copies, success probability by sample size; cites Doumas & Papanicolaou 2016 and Boneh & Hofri 1997), kirstvh, GitHub, year not stated. https://github.com/kirstvh/BioCCP.jl
3. "sticker-album-panini" (1,000-run simulation of the Panini World Cup 2022 album), axlyaguana11, GitHub, 2022 album. https://github.com/axlyaguana11/sticker-album-panini

## Further reading (not consulted: found in search, but blocked in this run)
- Wikipedia, "Coupon collector's problem" (includes Newman & Shepp's "double dixie cup" result for m copies).
- GameAnalytics blog, "Design mobile game collectibles".
- Playrix Gardenscapes help centre, "Duplicate cards".
- Out of Games, "5 Ways We'd Fix MARVEL SNAP's Card Acquisition" (on Hearthstone-style duplicate protection).
