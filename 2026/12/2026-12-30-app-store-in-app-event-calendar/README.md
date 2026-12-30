# App Store In-App Events: Fitting a LiveOps Calendar into the Store's Event Slots

**Area:** 📅 LiveOps · **Date:** 2026-12-30

> ⚠️ Not fully sourced on the industry side: this session's network policy blocked third-party sites (Medium, arXiv, Optimizely, Statsig, GrowthBook docs, Mobile Dev Memo). The entry relies on 4 official Apple pages. There are no industry benchmarks for event lift here, and none are invented.

## What
In-App Events are time-limited moments inside an app or game, such as a tournament, a new season or a live event. You register them in App Store Connect, and the App Store shows them as event cards and detail pages on your product page, in Search, and in editorial or personalized spots on the Today, Games and Apps tabs [2]. Each event needs one of seven badges: Challenge, Competition, Live Event, Major Update, New Season, Premiere or Special Event. For a LiveOps PM it is a free store channel on top of the in-game calendar, but with hard limits.

## Why it matters
Picture a mid-core RPG with a busy Q1: a guild war, a 6-week season, a Lunar New Year festival, a boss-rush weekend and a daily login bonus. Inside the game all of these can overlap freely. On the App Store they cannot. There is a cap on how many events can be published at once, and some event types are not allowed at all. Submitting whatever comes next starves your best event of pre-promotion, gets the 6-week season rejected, and leaves days with no visible event. The store surface is also a re-engagement tool. Each event declares a purpose (new, active or lapsed users), and Apple's talk suggests pairing lapsed players with a Major Update [2][4].

## How it works
Platform rules (current App Store Connect Help unless noted):

| Rule | Value |
|---|---|
| Event length | 15 minutes to 31 days [1][3] |
| Publish (promotion) start | up to 14 days before the event starts [1][3] |
| Regional start dates | all within 48 hours of each other [1] |
| Published at a time | 10 [1][2]. The older 2021 Tech Talk said 5 [4] |
| Approved at a time | 15 [1][2]. The Tech Talk said 10 [4] |
| Text limits | name 30, short description 50, long description 120 characters [1] |
| Editing after publish | only start/end dates; after the event starts, only the end date [3] |
| Not suitable | price promotions without new content, repetitive daily rewards, general awareness campaigns [2] |

Apple's own pages give different limits, so keep the cap as a parameter and check App Store Connect before planning around it.

Each accepted event takes up one slot for its whole **visible window**, `[publish_date, end)`, not just while it runs. Pre-promotion has a cost: 14 days of pre-promo plus a 7-day event takes a slot for 21 days. Pre-promotion also gives you something. Users can opt in to a start notification only if the publish date comes before the start [4]. Product-page order is by start time, and High Priority events sort ahead of Normal ones [1].

```
day:        0    7    14   21   28   35   42   49
Season Pt1  [pp======][live====================)
Guild War   [pp===][live)
Lunar NY                        [pp=======][live====)
            pp = pre-promotion  (cap 2 -> at most 2 rows overlap)
```

## Example
`event_calendar.py` takes an illustrative Q1 calendar. Each event has a forecast `value` score, which is made up for the example (assumption). The planner:
1. **Validates** each event: 31-day max, a valid badge, a name of 30 characters or less, and a `new_content` flag, so plain sales or daily rewards are caught.
2. **Plans greedily by value.** For each event it tries the earliest allowed publish date, `max(today, start − 14d)`. If any day in the visible window is already at the cap, it moves the publish date later, one day at a time, but never past the start. If no date fits, it rejects the event.
3. **Reports dark days**, meaning days when no event is visible on the product page.

With a deliberately tight cap of 2, it keeps the season, the guild war and Lunar New Year with full pre-promo. It rejects the 42-day season ("split it into two events"), the daily login bonus, and two smaller challenges that collide with bigger events. It also reports 10 dark days you could fill. Run `python3 event_calendar.py`. The tests (`python3 -m unittest -v`) cover validation, publish-date sliding, the cap, and the dark-day count.

## Pitfalls
- **Counting only live days.** Pre-promotion uses up slots too. A planner that ignores it will overbook.
- **Seasons longer than 31 days.** Split them ("Part 1 / Part 2") or register only the launch window.
- **Late changes.** Once an event is published you can only move its dates, so lock the content first [3]. Review usually takes about 24 hours, according to the 2021 talk [4].
- **Hard-coding the cap.** Apple's own pages disagree (5 vs 10 published), so treat it as configuration.
- **Small-sample reads.** An event needs at least 5 downloads before it shows in analytics [4].
- **Text Apple rejects.** Avoid prices, "#1" claims, all caps, and text or logos in the media [2].

## Takeaways
- Plan the store calendar around **visible windows** (pre-promo + run), not event days, and fit them under the published-at-a-time cap.
- Spend slots on genuinely new content. If an event has no room, shorten its pre-promotion before dropping it entirely.
- Set the event purpose (new, active or lapsed), then measure impressions → detail views → opens/downloads per event in App Analytics [2][4].

## Sources
1. "Offer In-App Events", App Store Connect Help, Apple Developer, page current as of 2026. https://developer.apple.com/help/app-store-connect/offer-in-app-events/offer-in-app-events/
2. "In-App Events", App Store, Apple Developer, page current as of 2026. https://developer.apple.com/app-store/in-app-events/
3. "Manage events", App Store Connect Help, Apple Developer, page current as of 2026. https://developer.apple.com/help/app-store-connect/offer-in-app-events/manage-events/
4. "Get started with in-app events", Apple Developer Tech Talks (ca. 2021, iOS 15 era). https://developer.apple.com/videos/play/tech-talks/110347/

## Further reading (not consulted: found in search, blocked in this run)
- "Meet in-app events on the App Store", WWDC21 session, Apple.
- "Universal Holdout Groups at Disney Streaming", Disney Streaming tech blog (useful for measuring the cumulative lift of LiveOps programs).
