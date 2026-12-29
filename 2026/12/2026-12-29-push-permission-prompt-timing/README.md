# Push-Permission Prompt Timing: Launch Ask vs. Contextual Ask vs. Soft Pre-Prompt

> ⚠️ Partly sourced: the network policy blocked industry hosts (arXiv, Pocket Gamer.biz, Game Developer, devtodev). The three sources are official Apple and Android docs. They cover the **platform rules** but give **no opt-in benchmarks**, so every grant rate and retention value below is illustrative.

## What
Every re-engagement push depends on an earlier decision: **when the game asks for notification permission**. On iOS the system dialog appears only the first time you request it. Later requests return the stored answer without asking again [3]. On Android 13+ notifications are **off by default** for new installs, and an app targeting API 33+ decides when the dialog appears [1]. If a player taps *Deny* more than once, Android treats it as permanent and stops showing the dialog [2]. So timing is a one-shot decision. Ask early and reach everyone at a lower grant rate, or ask later at a higher rate but reach only players still around.

## Why it matters
In a match-3 game, say 60% of installs are gone by D1 (illustrative). Ask at first launch and every install sees the dialog with no reason to say yes. Ask when the player first runs out of lives ("Notify me when lives refill?") and the request makes sense, but D0 churners never see it. Both platforms advise against asking on first launch. Apple says asking in context beats asking on first launch [3]. Android suggests tying the prompt to a user action or to the 3rd–4th launch [1].

## How it works
Let `R(d)` be the share of installs active on day `d`, and `g` the share who grant when asked.

```
granted share of installs  =  R(ask_day) × g
contextual beats launch    ⇔  g_ctx > g_launch / R(k)
```

| Strategy | Who sees the system dialog | Platform rule it relies on |
|---|---|---|
| Launch ask | All installs on D0 | One-shot on iOS [3]. Two denials are final on Android [2] |
| Contextual ask on day k | Only players active on day k | Ask in context of a feature [1][2][3] |
| Soft pre-prompt | Only players who said "yes" to an in-game screen | The system dialog is spent only on likely granters. Android shows a rationale screen when `shouldShowRequestPermissionRationale()` returns true [1][2] |
| iOS provisional | Nobody at first. Notifications arrive quietly in Notification Center with Keep / Turn Off buttons [3] | Can be requested at first launch without a prompt [3] |

```
D0 ──ask?──► D1 (40% left) ──ask?──► D3 (27% left) ──► D30 (6% left)
 cold, all       warm, survivors        warmer, fewer
```

With `R(1)=0.40` and a 45% launch grant rate, a D1 ask would need a 112% grant rate to match. So **raw reach almost always favours asking early**. The case for asking later rests on:
1. **Value per reachable player.** D0 churners rarely come back for a push (assumption).
2. **Preserving the shot.** A soft "not now" can be asked again later. A system denial can't.
3. **Platform guidance and user trust** [1][2].

## Example
`prompt_timing.py` takes an illustrative retention curve and compares four strategies: launch (g=45%), contextual on D1 (65%), contextual on D3 (75%), and a soft pre-prompt on D1 with a re-ask on D3 (60% say yes each time, 90% of those grant). It reports the share shown the system dialog, the share of installs who granted, and **lapsed reach**: granted players gone by D30, the audience for win-back pushes.

```
strategy           asked  granted  lapsed@D30
launch            100.0%    45.0%       42.3%
soft d1+d3         30.5%    27.4%       22.9%
contextual d1      40.0%    26.0%       22.1%
contextual d3      27.0%    20.2%       15.8%
```

On reach, launch wins. Among later asks, the soft pre-prompt wins because of its second chance. Reactivation rates are not modelled and must be measured. Run with `python3 prompt_timing.py`. Run the tests with `python3 -m unittest test_prompt_timing`.

## Pitfalls
- **Counting opt-ins, not value.** A big pool of D0 churners can return fewer sessions than a small engaged one. Compare on incremental sessions or revenue from a holdout test.
- **Assuming independence.** The model treats granting as unrelated to retention. Granters probably retain better, so check your data.
- **Burning the system dialog.** On iOS, a denial means the player has to change it in Settings. On Android, a second denial is permanent [2][3]. Never fire the system dialog straight after a soft "not now".
- **Stale targeting.** Players change settings any time. Check `areNotificationsEnabled()` [1] or iOS authorization status [3] before counting someone reachable.
- **Old target SDK.** Targeting 12L or lower, Android shows the dialog when a notification channel is first created, usually at launch, so you lose control of timing [1].
- **Nagging after a denial.** Android guidance says to accept the choice and not pressure users to reconsider [2].

## Takeaways
- A later ask wins on reach only if `g_ctx > g_launch / R(k)`, rare with steep early churn. Justify it by player value and by keeping the one-shot dialog.
- Use a soft pre-prompt so the system dialog only reaches players who said yes. Re-ask "not now" players later.
- On iOS, consider provisional authorization from launch (quiet delivery to everyone) and a full prompt at a contextual moment [3]. Measure the result with a holdout A/B test.

## Sources
1. "Notification runtime permission", Android Developers (Google), page current as of 2026. https://developer.android.com/develop/ui/views/notifications/notification-permission
2. "Request runtime permissions", Android Developers (Google), page current as of 2026. https://developer.android.com/training/permissions/requesting
3. "Asking permission to use notifications", Apple Developer Documentation (User Notifications), page current as of 2026. Read via the documentation JSON endpoint: https://developer.apple.com/tutorials/data/documentation/usernotifications/asking-permission-to-use-notifications.json (human-readable page: https://developer.apple.com/documentation/usernotifications/asking-permission-to-use-notifications)

## Further reading (not consulted: found in search, blocked in this run)
- "Difficulty Modelling in Mobile Puzzle Games" and related arXiv papers on level churn (relevant to the D1 churn that drives this trade-off).
- "Personalized games", Ascarza, Netzer & Runge, Columbia Business School working paper.
