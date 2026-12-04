import unittest

from journey_table import journey_table

TODAY = "2026-11-30T12:00:00+05:30"

PATIENTS = [
    {"patient": "P1", "first_report": "2026-10-05T10:00:00+05:30",
     "messages": ["2026-10-06T11:00:00+05:30", "2026-10-20T09:00:00+05:30", "2026-11-25T19:00:00+05:30"]},
    {"patient": "P2", "first_report": "2026-10-20T15:00:00+05:30",
     "messages": ["2026-10-21T10:00:00+05:30"]},
    {"patient": "P3", "first_report": "2026-11-26T09:00:00+05:30", "messages": []},
]


class JourneyTableTest(unittest.TestCase):
    def test_ticket_example(self):
        self.assertEqual(journey_table(PATIENTS, TODAY), {"rows": [
            {"month": "2026-10", "started": 2,
             "weeks": [100, 0, 50, 0, 0, 0, 0, 100, 0, None, None, None], "running": [6, 9]},
            {"month": "2026-11", "started": 1,
             "weeks": [0, None, None, None, None, None, None, None, None, None, None, None],
             "running": [1]},
        ]})

    def test_no_patients(self):
        self.assertEqual(journey_table([], TODAY), {"rows": []})

    def test_week_boundary_start_inclusive_end_exclusive(self):
        p = [{"patient": "X", "first_report": "2026-11-01T10:00:00+05:30",
              "messages": ["2026-11-08T10:00:00+05:30"]}]  # exactly start of week 2
        weeks = journey_table(p, TODAY)["rows"][0]["weeks"]
        self.assertEqual(weeks[0], 0)
        self.assertEqual(weeks[1], 100)

    def test_percent_is_rounded_to_whole_number(self):
        p = [{"patient": str(i), "first_report": "2026-11-01T10:00:00+05:30",
              "messages": ["2026-11-02T10:00:00+05:30"] if i == 0 else []} for i in range(3)]
        self.assertEqual(journey_table(p, TODAY)["rows"][0]["weeks"][0], 33)

    def test_messages_before_first_report_are_ignored(self):
        p = [{"patient": "X", "first_report": "2026-11-10T10:00:00+05:30",
              "messages": ["2026-11-09T10:00:00+05:30"]}]
        self.assertEqual(journey_table(p, TODAY)["rows"][0]["weeks"][0], 0)

    def test_utc_inputs_group_by_india_month(self):
        # 2026-10-31 20:00 UTC is 2026-11-01 01:30 IST -> November
        p = [{"patient": "X", "first_report": "2026-10-31T20:00:00Z", "messages": []}]
        self.assertEqual(journey_table(p, TODAY)["rows"][0]["month"], "2026-11")


if __name__ == "__main__":
    unittest.main()
