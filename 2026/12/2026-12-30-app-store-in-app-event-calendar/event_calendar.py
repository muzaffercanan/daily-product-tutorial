"""Plan which LiveOps events to surface as App Store In-App Events.

An in-game LiveOps calendar usually has more events than the App Store lets
you show at once. This script validates each event against the platform
rules and greedily picks the most valuable set that fits the "published at a
time" cap, shortening the 14-day pre-promotion window before dropping an event.

Limits follow Apple's App Store Connect Help (2026): max 31-day events,
min 15 minutes, publish up to 14 days early, 10 published at a time.
An older Apple Tech Talk (2021) said 5 published, so the cap is a parameter.
Day granularity is used for planning; all inputs below are illustrative.
"""
from dataclasses import dataclass, field
from datetime import date, timedelta

MAX_DURATION = timedelta(days=31)
MAX_PREPROMO = timedelta(days=14)
BADGES = {"Challenge", "Competition", "Live Event", "Major Update",
          "New Season", "Premiere", "Special Event"}


@dataclass
class Event:
    name: str
    start: date
    end: date            # exclusive: the event is live on days start..end-1
    badge: str
    value: float         # expected score, e.g. forecast installs + reactivations
    new_content: bool = True  # False for plain sales or routine daily rewards
    publish: date = None  # chosen App Store publish date (filled by planner)
    notes: list = field(default_factory=list)


def validate(ev):
    """Return a list of rule violations (empty list = submittable)."""
    problems = []
    if ev.end <= ev.start:
        problems.append("ends before it starts (min length is 15 minutes)")
    if ev.end - ev.start > MAX_DURATION:
        problems.append("longer than 31 days: split it into two events")
    if ev.badge not in BADGES:
        problems.append(f"unknown badge '{ev.badge}'")
    if not ev.new_content:
        problems.append("no new content: sales/daily rewards are not valid events")
    if len(ev.name) > 30:
        problems.append("event name over 30 characters")
    return problems


def days(a, b):
    """Every day in the half-open range [a, b)."""
    return [a + timedelta(d) for d in range((b - a).days)]


def plan(events, today, cap=10):
    """Greedy by value. Visibility window = [publish, end).

    For each event, try the earliest allowed publish date (max pre-promotion,
    which also enables start notifications); if the cap is hit on some day,
    slide the publish date later, but never past the start date.
    Returns (accepted, rejected) lists.
    """
    load = {}                       # day -> number of published events
    accepted, rejected = [], []
    for ev in sorted(events, key=lambda e: e.value, reverse=True):
        problems = validate(ev)
        if problems:
            ev.notes = problems
            rejected.append(ev)
            continue
        earliest = max(today, ev.start - MAX_PREPROMO)
        for pub in days(earliest, ev.start + timedelta(1)):
            if all(load.get(d, 0) < cap for d in days(pub, ev.end)):
                ev.publish = pub
                break
        if ev.publish is None:
            ev.notes = ["no room under the published-at-a-time cap"]
            rejected.append(ev)
            continue
        lost = (pub - earliest).days
        if lost:
            ev.notes = [f"pre-promotion cut by {lost} day(s)"]
        for d in days(ev.publish, ev.end):
            load[d] = load.get(d, 0) + 1
        accepted.append(ev)
    accepted.sort(key=lambda e: e.publish)
    return accepted, rejected


def dark_days(accepted, first, last):
    """Days in [first, last) with no event visible on the product page."""
    covered = {d for ev in accepted for d in days(ev.publish, ev.end)}
    return [d for d in days(first, last) if d not in covered]


def demo():
    d = date(2027, 1, 1)
    calendar = [  # illustrative mid-core game Q1 calendar
        Event("Winter Guild War", d + timedelta(9), d + timedelta(16), "Competition", 90),
        Event("Season 7: Frostfall", d + timedelta(14), d + timedelta(56), "New Season", 120),
        Event("Lunar New Year Festival", d + timedelta(36), d + timedelta(50), "Special Event", 80),
        Event("Boss Rush Weekend", d + timedelta(20), d + timedelta(23), "Challenge", 40),
        Event("Daily Login Bonus", d + timedelta(1), d + timedelta(29), "Special Event", 10,
              new_content=False),
        Event("Hero Dash Challenge", d + timedelta(24), d + timedelta(31), "Challenge", 55),
        Event("Season 7: Frostfall Pt 1", d + timedelta(14), d + timedelta(44), "New Season", 110),
    ]
    accepted, rejected = plan(calendar, today=d, cap=2)  # tight cap to show trade-offs
    print("ACCEPTED")
    for ev in accepted:
        print(f"  {ev.name:<26} publish {ev.publish}  live {ev.start}..{ev.end}  {'; '.join(ev.notes)}")
    print("REJECTED")
    for ev in rejected:
        print(f"  {ev.name:<26} {'; '.join(ev.notes)}")
    gaps = dark_days(accepted, d, d + timedelta(60))
    print(f"Days with no visible event in the next 60: {len(gaps)}")


if __name__ == "__main__":
    demo()
