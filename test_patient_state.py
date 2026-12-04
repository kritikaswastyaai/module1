import unittest

from patient_state import patient_state

TODAY = "2026-11-30"


class PatientStateTest(unittest.TestCase):
    def check(self, first, messages, expected, today=TODAY):
        self.assertEqual(patient_state(first, messages, today), expected)

    def test_brought_back_example(self):
        self.check("2026-10-01", ["2026-10-02", "2026-11-20"], "Brought back")

    def test_new(self):
        self.check("2026-11-12", [], "New")

    def test_still_talking(self):
        self.check("2026-10-15",
                   ["2026-10-16", "2026-10-28", "2026-11-08", "2026-11-20", "2026-11-27"],
                   "Still talking")

    def test_going_quiet(self):
        self.check("2026-10-10",
                   ["2026-10-11", "2026-10-20", "2026-11-01", "2026-11-12", "2026-11-20"],
                   "Going quiet")

    def test_silent(self):
        self.check("2026-09-20", ["2026-09-21"], "Silent")

    def test_silent_at_exactly_14_days(self):
        self.check("2026-10-20", ["2026-11-05", "2026-11-16"], "Silent")

    def test_not_in_a_journey(self):
        self.check("2026-08-15", ["2026-11-29"], "Not in a journey")

    def test_not_in_a_journey_beats_everything_else(self):
        self.check("2026-08-15", [], "Not in a journey")

    def test_84_days_is_still_in_journey(self):
        # 2026-11-30 minus 84 days is 2026-09-07
        self.check("2026-09-07", [], "Silent")
        self.check("2026-09-06", [], "Not in a journey")

    def test_no_messages_is_silent(self):
        self.check("2026-10-01", [], "Silent")

    def test_boundaries_between_still_talking_and_going_quiet(self):
        self.check("2026-10-20", ["2026-11-24"], "Still talking")   # 6 days
        self.check("2026-10-20", ["2026-11-23"], "Going quiet")     # 7 days
        self.check("2026-10-20", ["2026-11-17"], "Going quiet")     # 13 days

    def test_new_beats_brought_back(self):
        self.check("2026-11-01", ["2026-11-02", "2026-11-20"], "New")

    def test_brought_back_must_be_this_month(self):
        # 14+ day gap happened in October, not this month
        self.check("2026-10-01",
                   ["2026-10-02", "2026-10-25", "2026-11-05", "2026-11-15", "2026-11-27"],
                   "Still talking")

    def test_first_message_ever_is_not_brought_back(self):
        self.check("2026-10-01", ["2026-11-25"], "Still talking")

    def test_datetime_inputs_are_accepted(self):
        self.check("2026-10-01T10:00:00+05:30",
                   ["2026-10-02T10:00:00+05:30", "2026-11-20T10:00:00+05:30"], "Brought back")


if __name__ == "__main__":
    unittest.main()
