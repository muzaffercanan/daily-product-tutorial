# Estimating LTV from a Power-Law Retention Curve

## What
Lifetime value (LTV) is the revenue you expect from one install over its life. A simple, widely used way to estimate it for a free-to-play game is to **decompose it into retention × monetization**: `LTV(H) = ARPDAU × expected active days in the first H days`. Expected active days is the area under the retention curve. Since you only observe a few points early on (D1, D7, D30), you fit a curve to them. Mobile retention tends to follow a **power law**, `r(t) = a · t^(-b)`: steep early drop-off, then a long, slowly decaying tail. That lets you extrapolate D90/D180/D365.

## Why it matters
User acquisition (UA) teams buy installs at a cost per install (CPI). If a puzzle game pays $2.50 per install, the questions are: *when do we get that money back, and how much can we bid?* In soft launch you may only have 30 days of data, but the UA budget decisions depend on 180- or 365-day value. A fitted retention curve gives a defensible forecast early, and you can compare variants: an FTUE change that lifts D1 from 40% to 45% raises `a`, and a LiveOps event cadence that keeps veterans playing lowers `b`. Both show up directly as LTV.

## How it works
1. **Collect cohort retention**: share of the install cohort active on day *t* (classic "day-N" retention, not rolling).
2. **Linearize**: `ln r = ln a − b · ln t`. A power law is a straight line on a log-log plot.
3. **Fit with least squares** on `(ln t, ln r)` → slope = −b, intercept = ln a.
4. **Integrate**: `active_days(H) = 1 + Σ_{t=1..H} r(t)` (day 0 counts as 1).
5. **Multiply** by ARPDAU (or, better, ARPDAU per segment) → LTV(H).
6. **Payback day**: the first day where cumulative LTV ≥ CPI.

```
retention                       log r
 1.0 |*                           |*
     | *                          |  *
     |   *                        |     *
     |      *  *                  |        *
     |             *  *  *  *     |           *   <- straight line, slope = -b
     +-------------------- t      +--------------- log t
```

| Parameter | Meaning | Lever in the game |
|-----------|---------|-------------------|
| `a` | ≈ D1 retention | FTUE, first session quality |
| `b` | decay speed | mid/late-game content, social features, events |

## Example
`ltv_retention.py` fits the curve to a soft-launch cohort (`D1=42%, D3=28%, D7=19%, D14=13.5%, D30=9%`) and gets `r(t) = 0.441 · t^-0.454`, which matches the observed points within a few percent. With ARPDAU = $0.12:

```
LTV30 = $0.68   LTV90 = $1.19   LTV180 = $1.71   LTV365 = $2.49
payback day at CPI $2.50: 369
```

The point: a game that looks healthy (D1 42%, D30 9%) still needs more than a year to pay back a $2.50 install. The fix is better monetization, better long-term retention (lower `b`), or cheaper UA. `payback_day` answers "how much can we bid?" by turning it around: choose a target payback window and read off the CPI it supports.

`test_ltv_retention.py` checks that the fit recovers exact parameters from synthetic data, verifies sums computed by hand, checks payback logic and input validation.

Run it:
```
python3 ltv_retention.py
python3 -m unittest -v test_ltv_retention
```

## Pitfalls
- **Extrapolation risk**: fitting on D1–D30 and predicting D365 assumes the tail keeps decaying the same way. Content droughts, seasonality or a late-game wall break that. Re-fit as data matures and show a range, not one number.
- **Least squares in log space weighs all points equally**, so noisy late points from small cohorts can tilt the fit. Use large cohorts, or weight points by cohort size.
- **ARPDAU is not constant**: payers retain better than non-payers, and spending usually rises with tenure. Fit per segment (payers/non-payers, country, channel) or model ARPDAU(t).
- **Mixed cohorts hide shifts**: averaging organic and paid installs, or iOS and Android, blends curves with very different shapes.
- **Gross vs net**: subtract app-store fees (typically 15–30%) and ad-network shares before comparing LTV with CPI.

## Takeaways
- LTV = ARPDAU × area under the retention curve; retention usually drives it the most.
- Power-law retention is a straight line in log-log space, so a fit takes two lines of math and extrapolates surprisingly well.
- Use LTV with a payback window to set UA bids, and always segment and re-fit as cohorts mature.

## Further reading
- Eric Benjamin Seufert, *Freemium Economics* (Morgan Kaufmann, 2014): chapters on retention and lifetime customer value.
- Clauset, Shalizi & Newman, "Power-law distributions in empirical data", *SIAM Review* (2009): why naive log-log fits need care.
- *Game Analytics: Maximizing the Value of Player Data*, Seif El-Nasr, Drachen & Canossa (eds.), Springer (2013).
