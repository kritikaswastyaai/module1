import unittest

from month_messages import month_messages

MESSAGES = [
    {"patient": "A", "at": "2026-10-05T10:00:00+05:30"}, {"patient": "A", "at": "2026-11-02T09:00:00+05:30"},
    {"patient": "A", "at": "2026-11-02T09:05:00+05:30"}, {"patient": "A", "at": "2026-11-15T20:00:00+05:30"},
    {"patient": "B", "at": "2026-11-10T11:00:00+05:30"}, {"patient": "C", "at": "2026-10-25T08:00:00+05:30"},
    {"patient": "C", "at": "2026-11-12T08:00:00+05:30"}, {"patient": "D", "at": "2026-10-10T12:00:00+05:30"},
    {"patient": "D", "at": "2026-10-18T12:00:00+05:30"}, {"patient": "D", "at": "2026-10-28T12:00:00+05:30"},
]


class MonthMessagesTest(unittest.TestCase):
    def test_ticket_example(self):
        self.assertEqual(
            month_messages(MESSAGES, "2026-11", "2026-11-20"),
            {"messages": 5, "kept_talking": 1, "hours": 0.1, "brought_back": 2,
             "same_days_last_month": 3, "change_pct": 67},
        )

    def test_empty_list_gives_zeros_and_null_change(self):
        self.assertEqual(
            month_messages([], "2026-11", "2026-11-20"),
            {"messages": 0, "kept_talking": 0, "hours": 0.0, "brought_back": 0,
             "same_days_last_month": 0, "change_pct": None},
        )

    def test_no_messages_last_month_gives_null_change(self):
        msgs = [{"patient": "X", "at": "2026-11-03T10:00:00+05:30"}]
        result = month_messages(msgs, "2026-11", "2026-11-20")
        self.assertEqual(result["messages"], 1)
        self.assertIsNone(result["change_pct"])

    def test_negative_change(self):
        msgs = [{"patient": "X", "at": "2026-10-03T10:00:00+05:30"},
                {"patient": "X", "at": "2026-10-04T10:00:00+05:30"},
                {"patient": "X", "at": "2026-11-03T10:00:00+05:30"}]
        result = month_messages(msgs, "2026-11", "2026-11-20")
        self.assertEqual(result["change_pct"], -50)

    def test_messages_after_today_are_ignored(self):
        msgs = [{"patient": "X", "at": "2026-11-25T10:00:00+05:30"}]
        self.assertEqual(month_messages(msgs, "2026-11", "2026-11-20")["messages"], 0)

    def test_today_itself_is_included_all_day(self):
        msgs = [{"patient": "X", "at": "2026-11-20T23:30:00+05:30"}]
        self.assertEqual(month_messages(msgs, "2026-11", "2026-11-20")["messages"], 1)

    def test_last_month_range_is_clamped_to_its_length(self):
        msgs = [{"patient": "X", "at": "2026-02-28T10:00:00+05:30"},
                {"patient": "Y", "at": "2026-03-01T10:00:00+05:30"}]
        result = month_messages(msgs, "2026-03", "2026-03-30")
        self.assertEqual(result["same_days_last_month"], 1)
        self.assertEqual(result["change_pct"], 0)

    def test_january_looks_back_to_december(self):
        msgs = [{"patient": "X", "at": "2025-12-10T10:00:00+05:30"},
                {"patient": "X", "at": "2026-01-05T10:00:00+05:30"}]
        result = month_messages(msgs, "2026-01", "2026-01-15")
        self.assertEqual(result["same_days_last_month"], 1)
        self.assertEqual(result["brought_back"], 1)  # 26 silent days

    def test_brought_back_counts_once_per_patient(self):
        msgs = [{"patient": "X", "at": "2026-09-01T10:00:00+05:30"},
                {"patient": "X", "at": "2026-11-02T10:00:00+05:30"},
                {"patient": "X", "at": "2026-11-18T10:00:00+05:30"}]
        self.assertEqual(month_messages(msgs, "2026-11", "2026-11-20")["brought_back"], 1)

    def test_exactly_14_days_counts_as_brought_back(self):
        msgs = [{"patient": "X", "at": "2026-11-01T10:00:00+05:30"},
                {"patient": "X", "at": "2026-11-15T10:00:00+05:30"}]
        self.assertEqual(month_messages(msgs, "2026-11", "2026-11-20")["brought_back"], 1)


if __name__ == "__main__":
    unittest.main()
