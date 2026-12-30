import unittest
from datetime import date, timedelta

from event_calendar import Event, dark_days, plan, validate

D = date(2027, 1, 1)


def ev(name, start, end, value, badge="Challenge", **kw):
    return Event(name, D + timedelta(start), D + timedelta(end), badge, value, **kw)


class ValidateTests(unittest.TestCase):
    def test_valid_event(self):
        self.assertEqual(validate(ev("Boss Rush", 5, 8, 1)), [])

    def test_too_long_and_bad_badge(self):
        problems = validate(ev("Season", 0, 32, 1, badge="Sale"))
        self.assertEqual(len(problems), 2)

    def test_exactly_31_days_ok(self):
        self.assertEqual(validate(ev("Season", 0, 31, 1, badge="New Season")), [])

    def test_name_length_and_new_content(self):
        e = ev("X" * 31, 0, 2, 1, new_content=False)
        self.assertEqual(len(validate(e)), 2)


class PlanTests(unittest.TestCase):
    def test_full_prepromo_when_room(self):
        acc, rej = plan([ev("A", 20, 25, 5)], today=D, cap=1)
        self.assertEqual(rej, [])
        self.assertEqual(acc[0].publish, D + timedelta(6))  # 14 days before start

    def test_prepromo_clipped_by_today(self):
        acc, _ = plan([ev("A", 3, 5, 5)], today=D, cap=1)
        self.assertEqual(acc[0].publish, D)

    def test_slides_publish_date_to_fit_cap(self):
        high = ev("High", 0, 10, 9)
        low = ev("Low", 12, 15, 1)       # wants to publish on day 0
        acc, rej = plan([low, high], today=D, cap=1)
        self.assertEqual(rej, [])
        self.assertEqual(low.publish, D + timedelta(10))
        self.assertIn("cut by 10", low.notes[0])

    def test_lower_value_event_dropped_when_overlapping(self):
        acc, rej = plan([ev("Low", 2, 6, 1), ev("High", 0, 10, 9)], today=D, cap=1)
        self.assertEqual([e.name for e in acc], ["High"])
        self.assertEqual(rej[0].name, "Low")

    def test_cap_never_exceeded(self):
        events = [ev(f"E{i}", i, i + 7, i) for i in range(12)]
        acc, _ = plan(events, today=D, cap=3)
        for k in range(40):
            day = D + timedelta(k)
            live = sum(e.publish <= day < e.end for e in acc)
            self.assertLessEqual(live, 3)

    def test_dark_days(self):
        acc, _ = plan([ev("A", 0, 3, 1)], today=D, cap=1)
        self.assertEqual(len(dark_days(acc, D, D + timedelta(5))), 2)


if __name__ == "__main__":
    unittest.main()
