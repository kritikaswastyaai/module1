import unittest

from after_hours import after_hours

HOURS = {
    "mon": ["07:00", "22:00"], "tue": ["07:00", "22:00"], "wed": ["07:00", "22:00"],
    "thu": ["07:00", "22:00"], "fri": ["07:00", "22:00"], "sat": ["07:00", "22:00"],
    "sun": ["07:00", "17:00"],
}


class AfterHoursTest(unittest.TestCase):
    def check(self, time, expected, hours=HOURS):
        self.assertEqual(after_hours(time, hours), {"after_hours": expected}, time)

    def test_sunday_after_5pm(self):
        self.check("2026-11-29T18:10:00+05:30", True)

    def test_tuesday_9_30_pm_is_open(self):
        self.check("2026-12-01T21:30:00+05:30", False)

    def test_monday_6_59_am(self):
        self.check("2026-11-30T06:59:00+05:30", True)

    def test_monday_exactly_closing_time(self):
        self.check("2026-11-30T22:00:00+05:30", True)

    def test_utc_time_is_converted_to_india(self):
        # 16:45 UTC is 22:15 IST on Monday
        self.check("2026-11-30T16:45:00Z", True)

    def test_exactly_opening_time_is_open(self):
        self.check("2026-11-30T07:00:00+05:30", False)

    def test_sunday_just_before_close(self):
        self.check("2026-11-29T16:59:00+05:30", False)
        self.check("2026-11-29T17:00:00+05:30", True)

    def test_missing_day_is_closed_all_day(self):
        hours = {k: v for k, v in HOURS.items() if k != "sun"}
        self.check("2026-11-29T12:00:00+05:30", True, hours)

    def test_utc_crossing_into_next_india_day(self):
        # 2026-11-29 20:00 UTC is Monday 01:30 IST -> closed
        self.check("2026-11-29T20:00:00Z", True)


if __name__ == "__main__":
    unittest.main()
