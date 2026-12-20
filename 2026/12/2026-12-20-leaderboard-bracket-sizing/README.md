# Leaderboard Tournaments: Bracket Size & Matched vs. Random Groups

## What
Most mobile tournament events don't rank everyone on one global leaderboard. They split participants into **brackets** (groups of 20–100) and pay prizes to the top `k` of each bracket. Two levers decide who wins and what it costs: **bracket size** (with `k` prizes per bracket, prizes paid per participant = `k / size`) and **grouping rule** — throw players into random groups, or **match** them with others of similar estimated strength (last event's score, level, spend tier). This entry simulates both levers so you can see, before launch, how many players ever have a realistic shot at a prize.

## Why it matters
Picture a mid-core RPG running a weekly "Arena Rush" with 50-player brackets and prizes for the top 3. In random brackets, the top 10% of players collect ~74% of all prizes and **more than half of participants never place once in 200 weeks**. They learn the event isn't for them and participation decays. Matching changes the *distribution* of prizes without changing the *cost*: the same 0.06 prizes per participant are spread so even the weakest quartile wins occasionally. Shrinking brackets, on the other hand, changes the cost — a lever you must clear with the economy owner.

## How it works
Each player has a hidden strength (log-normal: many casuals, a few grinders). Each week:

```
score_i       = strength_i × LogNormal(0, noise)        # weekly luck
estimate_i    = strength_i × LogNormal(0, est_noise)    # what matching sees
random:   shuffle all → chunk into brackets
matched:  sort by estimate → chunk into brackets
prize if rank in bracket ≤ k
```

```
 random brackets             matched brackets
 [whale, casual, casual..]   [casual, casual, casual..]  ← casual can win here
 [grinder, casual, ...]      [mid, mid, mid, ...]
                             [whale, grinder, whale..]   ← whales fight whales
```

Key output (2,000 players, 200 weeks):

| size | k | mode | prizes/player | P(win) ≥ 10% | never win | top-10% prize share | win % Q1 → Q4 |
|---|---|---|---|---|---|---|---|
| 50 | 3 | random | 0.060 | 15.2% | 53.0% | 74.2% | 0.0 / 0.1 / 1.1 / 22.8 |
| 50 | 3 | matched | 0.060 | 19.7% | 14.9% | 45.0% | 3.0 / 4.5 / 7.0 / 9.5 |
| 20 | 3 | matched | 0.150 | 51.4% | 3.6% | 32.8% | 8.7 / 12.7 / 17.1 / 21.5 |
| 50 | 5 | matched | 0.100 | 34.7% | 7.3% | 38.7% | 5.3 / 8.0 / 11.6 / 15.2 |

Note that matching never fully equalizes odds: the estimate is noisy, so stronger players still drift to the top of their bracket. With a perfect estimate (`est_noise=0`), every quartile wins exactly `k/size`.

## Example
`brackets.py` (standard library only):
- `make_players` draws log-normal strengths with a fixed seed.
- `form_brackets` groups indices randomly or by sorted estimate.
- `simulate` runs `weeks` events and returns each player's probability of a top-`k` finish (trailing partial brackets pay proportionally fewer prizes).
- `summarize` reports cost per participant, share with a "real shot" (≥ 10% weekly win rate), share who never win, top-10% prize concentration, and win rate by strength quartile.

Run `python3 brackets.py` for the table; `python3 -m unittest -v test_brackets` runs the tests.

## Pitfalls
- **Smaller brackets are a stealth faucet.** Going from 50 to 20 players with the same top-3 prizes multiplies prize payouts 2.5×. Budget it like any currency source.
- **Over-matching punishes your best players.** Q4 win rate drops from 22.8% to 9.5%; payers who bought power feel cheated. Common fix: tiered leagues with bigger prizes in higher tiers, so strong players win less *often* but win *more*.
- **Sandbagging.** If the estimate is last event's score, players tank one event to land in an easier bracket. Use a smoothed, multi-event estimate or level/power floors.
- **Matching on spend** is ethically and legally sensitive in some markets; prefer skill/activity signals.

## Takeaways
- Bracket size sets the **cost** (`k / size` prizes per participant); grouping rule sets the **distribution**.
- Track "share of players with a real shot" and "never-win share", not just average reward.
- Combine matching with tiered prize pools so hope reaches casuals without demotivating grinders and payers.

## Further reading
- Deconstructor of Fun — articles on LiveOps events and leaderboards in titles like Clash Royale and Coin Master.
- *Game Balance* — Ian Schreiber & Brenda Romero (CRC Press, 2021), chapters on progression and competitive balance.
- GDC talks on tournament/league design for mobile games (e.g. Supercell and Playrix LiveOps talks, GDC Vault).
