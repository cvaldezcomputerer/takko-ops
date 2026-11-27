"""Run with: python3 -m unittest   (from the repo root)"""

import unittest
from pathlib import Path

from replay import read_hours
from usage_watch.rule import Hour, rows_per_query, should_alert

FIXTURE = Path(__file__).parent.parent / "fixtures" / "d1-hourly.csv"


def hour(rows_read: int, read_queries: int) -> Hour:
    return Hour("2026-01-01T00:00:00Z", "feedback", rows_read, read_queries)


class RuleTests(unittest.TestCase):
    def test_empty_hour_does_not_divide_by_zero(self):
        self.assertEqual(rows_per_query(hour(0, 0)), 0.0)
        self.assertFalse(should_alert(hour(0, 0)))

    def test_busy_but_cheap_hour_is_fine(self):
        # A normal school hour: lots of queries, few rows each.
        self.assertFalse(should_alert(hour(25_000, 1_000)))

    def test_busy_and_expensive_hour_alerts(self):
        self.assertTrue(should_alert(hour(100_000, 1_000)))  # exactly 100/query

    def test_floor_ignores_a_few_odd_queries(self):
        # Like Oct 28: a high average from only a handful of queries.
        self.assertFalse(should_alert(hour(2_844, 18)))
        self.assertTrue(should_alert(hour(2_844, 18), min_queries=0))


class ReplayTests(unittest.TestCase):
    """The saved month: the rule must catch November, and only November."""

    @classmethod
    def setUpClass(cls):
        cls.alerts = [h for h in read_hours(FIXTURE) if should_alert(h)]

    def test_first_alert_is_two_days_before_the_limit(self):
        self.assertEqual(self.alerts[0].hour_utc, "2026-11-18T00:00:00Z")

    def test_no_alerts_outside_the_incident(self):
        days = {h.hour_utc[:10] for h in self.alerts}
        self.assertLessEqual(days, {"2026-11-18", "2026-11-19", "2026-11-20"})

    def test_only_the_feedback_database(self):
        self.assertEqual({h.database for h in self.alerts}, {"feedback"})


if __name__ == "__main__":
    unittest.main()
