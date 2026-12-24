# Churn-Risk Scoring: Choosing Who Gets the Win-Back Offer

> ⚠️ Not fully sourced: web search worked in this run, but every page I tried to open (arxiv.org, ncbi.nlm.nih.gov, hrcak.srce.hr, blogs.tuni.fi, en.wikipedia.org) was blocked by the session's network policy, so no source could be read. The entry relies on general analytics reasoning. Every number in it is labelled illustrative or an assumption. Treat it as a decision method, not a benchmark.

## What
A **churn-risk score** is a predicted probability that an active player will stop playing within a set window, for example "no session in the next 7 days". You build it from recent behaviour: session count, days since last login, progression speed and payer status. On its own a score does nothing. It becomes useful when it decides **who receives a retention action**, such as a comeback gift, a push, or an easier level. The PM's real question is where to put the cut-off. Set it too low and you hand out gifts to players who would have stayed anyway. Set it too high and you miss most of the players who are about to leave.

## Why it matters
Picture a match-3 game whose LiveOps team sends a "we miss you" bundle of 5 boosters. If it goes to everyone, it costs inventory and inflates the economy. Non-churners also learn to wait for free gifts, and some of them skip a purchase they would have made. If it goes to nobody, players who stall on a hard level drift away quietly. A churn score plus an explicit value model turns "should we send it?" into an expected-dollar comparison you can defend in a review and test in an A/B experiment.

## How it works
1. **Define the label.** Pick an observation window (say the last 3 days of behaviour) and a prediction window (churned = no session in the next 7 days). The window lengths change the answer, so fix them first. See the earlier entry on choosing a churn inactivity window.
2. **Train a simple model.** Logistic regression is a good baseline. It is fast, its weights are readable ("each extra day away raises the odds of churn"), and it is easy to put into production. More complex models (gradient boosting, sequence models) are an upgrade to try later, not a starting point.
3. **Score a hold-out set** and sweep thresholds. At each threshold `t`, count TP (churners above `t`) and FP (stayers above `t`).
4. **Attach economics** to each threshold:

```
net(t) = TP·save_rate·saved_value  −  (TP+FP)·offer_cost  −  FP·waste_cost
          └── churners we keep ──┘    └─ cost of sending ─┘   └ cannibalised spend ┘
```

- `save_rate`: the share of targeted churners the offer actually keeps. You can only learn this from a holdout test.
- `saved_value`: the extra value of a retained player (remaining LTV).
- `waste_cost`: the harm of gifting a player who would have stayed (purchases displaced, economy inflation).

Pick the `t` that maximises `net(t)`, not the one that maximises accuracy or AUC.

```
threshold:  low ──────────────────────── high
recall:     ~1.0  (reach every churner)   low
precision:  ≈ base churn rate             high
cost:       many wasted gifts             many missed churners
                    ▲ value peaks somewhere in between
```

## Example
`churn_targeting.py` generates 4,000 synthetic players (illustrative). Churn odds rise with days since the last session and fall with session count, progress and payer status. The script trains a pure-Python logistic regression on 3,000 of them and scores the other 1,000. It then sweeps thresholds from 0.05 to 0.95 using illustrative economics: offer cost $0.10, save rate 15%, saved value $3.00, waste cost $0.05.

On this synthetic data the learned weights have the expected signs (sessions −1.31, days-away +1.01). Net value peaks at a threshold of **0.35**: about 600 of 1,000 players are targeted, with precision 0.73 and recall 0.88. Targeting everyone (t=0.05) earns less because of wasted gifts. A strict t=0.85 earns less than half the peak because it misses 62% of churners. The tests check the weight directions, that churners score higher than stayers, one hand-computed `net(t)`, and that a more expensive offer pushes the best threshold up.

Run: `python3 churn_targeting.py` and `python3 -m unittest -v test_churn_targeting`.

## Pitfalls
- **Risk is not the same as being persuadable.** The players most likely to churn may be the ones no gift will save. A flat `save_rate` hides this. Validate with a randomised holdout inside the targeted group. The mature version of this is uplift modelling (assumption: worth it only once the baseline is in place).
- **Leakage.** Features computed after the prediction start (for example "sessions in the next week") make offline scores look great and production scores useless.
- **Moving threshold.** A score of 0.35 means a different thing after a feature update or a seasonal shift. Recalibrate on fresh cohorts every so often.
- **Training on treated players.** Once offers go out, future labels include their effect. Keep a permanent untreated holdout so you can retrain cleanly.
- **Teaching players to lapse.** If going quiet reliably earns gifts, engaged players will learn it. Vary rewards and cap frequency.
- **Base rates differ by segment.** New installs churn far more than veterans (assumption). Train or threshold per lifecycle stage rather than using one global model.

## Takeaways
- Pick the churn threshold by **expected net value**, using offer cost, save rate and cannibalisation, not by accuracy or AUC.
- Start with interpretable logistic regression on recency and frequency features. The weights double as a diagnostic.
- Always keep a randomised holdout. It is the only way to learn the true save rate and to tell real retention apart from flattering predictions.

## Sources
No sources could be opened in this run (see the warning at the top). All numbers are illustrative or assumptions.

## Further reading (not consulted in this run)
- Kim et al., "Churn prediction of mobile and online casual games using play log data", PLOS ONE, 2017 (found via search, not opened).
- Drachen et al., arXiv 1607.03202, retention/churn modelling in the mobile F2P game Jelly Splash, 2016 (found via search, not opened).
- Perišić & Pahor, "Extended RFM logit model for churn prediction in the mobile gaming market", Croatian Operational Research Review (found via search, not opened).
- Tampere University Game Research Lab, "Churn prediction in mobile free to play games" (found via search, not opened).
- Previous entries: [Defining Churn: Choosing the Inactivity Window](../2026-12-14-churn-inactivity-window/), [Push Notification Frequency](../2026-12-09-push-frequency-optimization/), [LTV from a Retention Curve](../2026-12-01-ltv-from-retention-curve/).
