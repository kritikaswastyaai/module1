import unittest

from delivery_summary import delivery_summary

IDS = ["R2340", "R2341", "R2342", "R2343", "P001_v1"]
ROWS = [
    {"file_name": "blood_report_R2340.pdf", "status": "read", "error_code": None},
    {"file_name": "lab_report_R2341.pdf", "status": "sent", "error_code": None},
    {"file_name": "lab_report_R2341.pdf", "status": "delivered", "error_code": None},
    {"file_name": "blood_report_R2342.pdf", "status": "failed", "error_code": 131026},
    {"file_name": "smart_report_A99.pdf", "status": "read", "error_code": None},
    {"file_name": "blood_report_P001_v1.pdf", "status": "delivered", "error_code": None},
]


class DeliverySummaryTest(unittest.TestCase):
    def test_ticket_example(self):
        self.assertEqual(delivery_summary(IDS, ROWS), {
            "reports": 5, "delivered": 3, "failed": 1, "no_tick": 1, "delivered_pct": 60.0,
            "failed_by_code": {"131026": {"count": 1, "meaning": "number not on WhatsApp"}},
        })

    def test_no_reports(self):
        self.assertEqual(delivery_summary([], ROWS), {
            "reports": 0, "delivered": 0, "failed": 0, "no_tick": 0,
            "delivered_pct": 0.0, "failed_by_code": {}})

    def test_delivered_wins_over_a_failed_row(self):
        rows = [
            {"file_name": "blood_report_A1.pdf", "status": "failed", "error_code": 131026},
            {"file_name": "blood_report_A1.pdf", "status": "delivered", "error_code": None},
        ]
        result = delivery_summary(["A1"], rows)
        self.assertEqual((result["delivered"], result["failed"]), (1, 0))
        self.assertEqual(result["failed_by_code"], {})

    def test_only_sent_is_no_tick(self):
        rows = [{"file_name": "lab_report_A1.pdf", "status": "sent", "error_code": None}]
        self.assertEqual(delivery_summary(["A1"], rows)["no_tick"], 1)

    def test_failures_grouped_by_code(self):
        rows = [
            {"file_name": "blood_report_A1.pdf", "status": "failed", "error_code": 131026},
            {"file_name": "blood_report_A2.pdf", "status": "failed", "error_code": 131026},
            {"file_name": "blood_report_A3.pdf", "status": "failed", "error_code": 131047},
        ]
        result = delivery_summary(["A1", "A2", "A3"], rows)
        self.assertEqual(result["failed"], 3)
        self.assertEqual(result["failed_by_code"]["131026"]["count"], 2)
        self.assertEqual(result["failed_by_code"]["131047"]["count"], 1)

    def test_report_with_two_failed_rows_counts_once(self):
        rows = [
            {"file_name": "blood_report_A1.pdf", "status": "failed", "error_code": 131047},
            {"file_name": "blood_report_A1.pdf", "status": "failed", "error_code": 131026},
        ]
        result = delivery_summary(["A1"], rows)
        self.assertEqual(result["failed"], 1)
        self.assertEqual(list(result["failed_by_code"]), ["131026"])

    def test_failed_without_error_code_and_unknown_code(self):
        rows = [
            {"file_name": "blood_report_A1.pdf", "status": "failed", "error_code": None},
            {"file_name": "blood_report_A2.pdf", "status": "failed", "error_code": 999999},
        ]
        result = delivery_summary(["A1", "A2"], rows)
        self.assertEqual(result["failed_by_code"]["unknown"]["count"], 1)
        self.assertEqual(result["failed_by_code"]["999999"]["count"], 1)

    def test_files_with_other_names_are_skipped(self):
        rows = [{"file_name": "smart_report_A99.pdf", "status": "delivered", "error_code": None},
                {"file_name": "blood_report_A99.docx", "status": "delivered", "error_code": None}]
        self.assertEqual(delivery_summary(["A99"], rows)["no_tick"], 1)

    def test_underscores_inside_the_id_are_kept(self):
        rows = [{"file_name": "lab_report_P001_v1.pdf", "status": "read", "error_code": None}]
        self.assertEqual(delivery_summary(["P001_v1"], rows)["delivered"], 1)

    def test_rows_for_unlisted_reports_are_ignored(self):
        rows = [{"file_name": "blood_report_Z9.pdf", "status": "delivered", "error_code": None}]
        self.assertEqual(delivery_summary(["A1"], rows)["delivered"], 0)

    def test_duplicate_report_ids_count_once(self):
        rows = [{"file_name": "blood_report_A1.pdf", "status": "delivered", "error_code": None}]
        self.assertEqual(delivery_summary(["A1", "A1"], rows)["reports"], 1)


if __name__ == "__main__":
    unittest.main()
