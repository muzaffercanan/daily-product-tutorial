# Consumable Refunds: Consumption Reporting, Gem Clawback & Net IAP Revenue

> Area: 💰 Monetization · Date: 2027-01-02
>
> Note: this run's network policy only allowed Apple and Android developer docs (ad-tech, Google support and industry sites did not resolve). So the sources are platform docs only, and this entry has **no industry refund-rate benchmarks**. Every number in the example is illustrative.

## What

When a player is refunded for a consumable (gems, coins, energy), the store returns the money, but the gems are already in your game's wallet and often already spent. **Refund handling** covers three server-side jobs. First, answer the store's request for consumption data. Second, claw back the refunded currency. Third, report revenue *net* of refunds.

## Why it matters

Picture a mid-core hero collector that sells a $19.99 pack of 2,000 gems. A player buys it, spends 1,850 gems on a banner within an hour, gets the hero, then asks Apple for a refund. If the refund is approved and you only remove gems down to a zero balance, the player keeps the hero and gets their money back. The hero was effectively free. Tricks like this spread through player communities. Refunds also skew dashboards: gross bookings overstate revenue, and UA models trained on gross ROAS overpay for channels with heavy refunds.

## How it works

**1. Consumption request (Apple).** When a customer requests a refund for any product type, the App Store sends a `CONSUMPTION_REQUEST` server notification. If the customer has consented, you answer with the Send Consumption Information endpoint within **12 hours**. Without consent, you must not respond [1]. Apple uses the data to *inform*, not decide, refunds [1]. Consent must be collected on its own. It cannot be folded into the App Tracking Transparency prompt [1]. The body includes `customerConsented`, `deliveryStatus`, `consumptionPercentage`, `refundPreference` and `sampleContentProvided` [2]. Requests without `customerConsented = true` are rejected [2].

**2. Milliunits.** The consumption percentage is an integer in milliunits, so 100% = `100000` and 40% = `40000`. If a transaction held two consumables and one was used, you send `50000` [3]. Undelivered means `0`. `GRANT_PRORATED` needs a value strictly between 0 and 100000 [3][4].

**3. Refund outcome.** The store then sends `REFUND`, `REFUND_DECLINED`, or later `REFUND_REVERSED` if a dispute undoes a granted refund [5]. For a partial refund, the transaction carries a `revocationPercentage`, also in milliunits. That field disappears if the refund is reversed [6].

**4. Google Play.** Purchases that are not acknowledged within **3 days** are refunded and revoked automatically [7]. Refunds and revocations are recorded in the Voided Purchases API. Calling `orders.refund` *without* `revoke=true` refunds the money without revoking the entitlement and sends no voided notification [7][8]. Developers can issue full refunds up to three years after purchase [8].

**5. Clawback math.**

```
owed_gems        = granted_gems × revocationPercentage / 100000
floor-at-zero:     recovered = min(owed, balance); leaked = owed − recovered
negative balance:  balance −= owed (debt repaid by future income); leaked = 0
leaked_value $   = leaked_gems × price / granted_gems
refund rate (rev)= refunded $ / gross $
```

| Policy | Player experience | Revenue protection |
|---|---|---|
| Floor at zero | Forgiving; looks like nothing happened | Refunds of spent gems leak fully |
| Negative balance | Wallet shows debt; must earn or buy back | No leak, but support load and churn risk |
| Lock/flag account | Strongest deterrent | Most support cost; use for repeat abuse only |

## Example

`refund_clawback.py` implements the flow:

- `consumed_share` estimates the spent share, treating the current balance as coming from this purchase first (a player-friendly design choice).
- `build_consumption_request` returns `None` without consent. It forces 0% when undelivered and drops an invalid `GRANT_PRORATED`.
- `clawback` applies either policy. `refund_report` totals gross, refunded and net revenue, plus the **value of gems kept after refunds**.

The illustrative month has 20 sales of the $19.99 pack, with three refunds: one unspent, one mostly spent, one 40% prorated. Refunds take 12% of revenue. Under floor-at-zero, a further **$23.49** of gems stays in wallets with no payment behind it. With negative balances that leak is $0. A player holding 150 of 2,000 gems yields `consumptionPercentage = 92500`.

```
python3 refund_clawback.py
python3 -m unittest -v test_refund_clawback
```

## Pitfalls

- **Answering without consent**, or reusing the ATT prompt as consent. Apple forbids both [1].
- **Missing the 12-hour window** [1]. Automate it; don't route it through support.
- **Slow acknowledgement on Android.** Players who can't claim a purchase during onboarding get auto-refunds after 3 days [7].
- **Ignoring `REFUND_REVERSED`** [5]. Return clawed-back gems.
- **Reporting gross only.** Base LTV and ROAS on net revenue.
- **Punishing every refund the same way.** A child's accidental purchase is not repeat abuse. Keep debt or locks for repeat cases.

## Takeaways

- Refunds of consumables are a game-economy problem as well as a finance one. Without a clawback policy, a refund after spending means free content.
- Automate the Apple consumption response: get consent, respond within 12 hours, use milliunits, and send 0% when undelivered. On Android, acknowledge quickly.
- Track refund rate by SKU, plus the value of gems kept after refunds, and feed net revenue into LTV/ROAS.

## Sources

1. *Send Consumption Information*, App Store Server API documentation, Apple Developer (page © 2026). https://developer.apple.com/documentation/appstoreserverapi/send-consumption-information
2. *ConsumptionRequest*, App Store Server API documentation, Apple Developer (2026). https://developer.apple.com/documentation/appstoreserverapi/consumptionrequest
3. *consumptionPercentage*, App Store Server API documentation, Apple Developer (2026). https://developer.apple.com/documentation/appstoreserverapi/consumptionpercentage
4. *deliveryStatus*, App Store Server API documentation, Apple Developer (2026). https://developer.apple.com/documentation/appstoreserverapi/deliverystatus
5. *notificationType*, App Store Server Notifications documentation, Apple Developer (2026). https://developer.apple.com/documentation/appstoreservernotifications/notificationtype
6. *revocationPercentage*, App Store Server API documentation, Apple Developer (2026). https://developer.apple.com/documentation/appstoreserverapi/revocationpercentage
7. *Integrate the Google Play Billing Library into your app*, Android Developers, Google (accessed 2027). https://developer.android.com/google/play/billing/integrate
8. *Manage subscriptions and one-time purchases*, Android Developers, Google (accessed 2027). https://developer.android.com/google/play/billing/manage-purchases

## Further reading (not consulted in this run)

- Google Play Developer API, *Voided Purchases API* reference (developers.google.com, blocked in this run).
- RevenueCat blog, "Handle Apple refund requests automatically".
