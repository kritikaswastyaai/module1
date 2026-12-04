import unittest

from retest_due import classify, retest_due

INTERVALS = {"hba1c": 90, "lipid": 90, "tsh": 90, "vitamin_d": 90, "b12": 90, "cbc": 60}

REPORTS = [
    {"patient": "A", "report_at": "2026-09-10T11:00:00+05:30",
     "tests": ["Glycosylated Haemoglobin (HbA1c)", "Haemoglobin (Hb%)", "Serum Creatinine"]},
    {"patient": "B", "report_at": "2026-10-20T09:00:00+05:30", "tests": ["TSH", "LDL Cholesterol"]},
    {"patient": "C", "report_at": "2026-11-01T10:00:00+05:30", "tests": ["Hemoglobin", "Vitamin D (25-OH)"]},
    {"patient": "D", "report_at": "2026-09-25T10:00:00+05:30", "tests": ["HBA1C"]},
]


class RetestDueTest(unittest.TestCase):
    def test_ticket_example(self):
        self.assertEqual(retest_due(REPORTS, INTERVALS, "2026-11-30"), {
            "due_dates": {
                "A": {"hba1c": "2026-11-24", "cbc": "2026-10-25"},
                "B": {"tsh": "2027-01-03", "lipid": "2027-01-03"},
                "C": {"cbc": "2026-12-16", "vitamin_d": "2027-01-15"},
                "D": {"hba1c": "2026-12-09"},
            },
            "patients_due_by_month": {"2026-10": 1, "2026-11": 1, "2026-12": 2, "2027-01": 2},
            "next_4_weeks": [0, 1, 1, 0],
        })

    def test_classification(self):
        cases = {
            "Glycosylated Haemoglobin": "hba1c",
            "HbA1c": "hba1c",
            "A1C": "hba1c",
            "Haemoglobin": "cbc",
            "HEMOGLOBIN": "cbc",
            "Hb%": "cbc",
            "LDL": "lipid", "HDL Cholesterol": "lipid", "Triglycerides": "lipid",
            "TSH": "tsh",
            "Vitamin D": "vitamin_d", "25 OH Vitamin": "vitamin_d", "Vitamin D (25-OH)": "vitamin_d",
            "Vitamin B12": "b12", "Cobalamin": "b12",
            "Serum Creatinine": None,
        }
        for name, group in cases.items():
            self.assertEqual(classify(name), group, name)

    def test_empty(self):
        self.assertEqual(retest_due([], INTERVALS, "2026-11-30"), {
            "due_dates": {}, "patients_due_by_month": {}, "next_4_weeks": [0, 0, 0, 0]})

    def test_patient_with_only_unknown_tests_is_left_out(self):
        reports = [{"patient": "Z", "report_at": "2026-11-01T10:00:00+05:30",
                    "tests": ["Serum Creatinine"]}]
        self.assertEqual(retest_due(reports, INTERVALS, "2026-11-30")["due_dates"], {})

    def test_due_today_counts_in_week_1_and_day_28_is_outside(self):
        # report 2026-09-30, hba1c: +90 -15 = 2026-12-14
        reports = [{"patient": "A", "report_at": "2026-09-30T10:00:00+05:30", "tests": ["HbA1c"]}]
        self.assertEqual(retest_due(reports, INTERVALS, "2026-12-14")["next_4_weeks"], [1, 0, 0, 0])
        self.assertEqual(retest_due(reports, INTERVALS, "2026-12-13")["next_4_weeks"], [1, 0, 0, 0])
        self.assertEqual(retest_due(reports, INTERVALS, "2026-12-07")["next_4_weeks"], [0, 1, 0, 0])
        self.assertEqual(retest_due(reports, INTERVALS, "2026-11-17")["next_4_weeks"], [0, 0, 0, 1])
        self.assertEqual(retest_due(reports, INTERVALS, "2026-11-16")["next_4_weeks"], [0, 0, 0, 0])
        self.assertEqual(retest_due(reports, INTERVALS, "2026-12-15")["next_4_weeks"], [0, 0, 0, 0])

    def test_patient_counted_once_per_month_and_week(self):
        # B has two tests due the same day -> still one patient
        result = retest_due([REPORTS[1]], INTERVALS, "2026-12-30")
        self.assertEqual(result["patients_due_by_month"], {"2027-01": 1})
        self.assertEqual(result["next_4_weeks"], [1, 0, 0, 0])

    def test_latest_report_for_same_test_wins(self):
        reports = [
            {"patient": "A", "report_at": "2026-01-01T10:00:00+05:30", "tests": ["TSH"]},
            {"patient": "A", "report_at": "2026-06-01T10:00:00+05:30", "tests": ["TSH"]},
        ]
        self.assertEqual(retest_due(reports, INTERVALS, "2026-11-30")["due_dates"],
                         {"A": {"tsh": "2026-08-15"}})

    def test_group_missing_from_intervals_is_ignored(self):
        reports = [{"patient": "A", "report_at": "2026-11-01T10:00:00+05:30", "tests": ["TSH"]}]
        self.assertEqual(retest_due(reports, {"cbc": 60}, "2026-11-30")["due_dates"], {})


if __name__ == "__main__":
    unittest.main()
