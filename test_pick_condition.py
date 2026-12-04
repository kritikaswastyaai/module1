import unittest

from pick_condition import pick_condition


class PickConditionTest(unittest.TestCase):
    def test_ticket_example(self):
        self.assertEqual(
            pick_condition({"tsh": "2.1", "ldl": "142 mg/dL", "hb": "11.2"}, "F"),
            {"condition": "cholesterol", "all": ["cholesterol", "anaemia"]})

    def test_diabetes_and_thyroid(self):
        self.assertEqual(
            pick_condition({"hba1c": "6.1 %", "tsh": "5.2"}, "F"),
            {"condition": "diabetes", "all": ["diabetes", "thyroid"]})

    def test_vitamins_with_less_than_sign(self):
        self.assertEqual(
            pick_condition({"vitamin_d": "18.5", "b12": "<150"}, "M"),
            {"condition": "vitamins", "all": ["vitamins"]})

    def test_hb_12_5_is_low_for_men(self):
        self.assertEqual(pick_condition({"hb": "12.5"}, "M"),
                         {"condition": "anaemia", "all": ["anaemia"]})

    def test_hb_12_5_is_fine_for_women(self):
        self.assertEqual(pick_condition({"hb": "12.5"}, "F"), {"condition": None, "all": []})

    def test_no_values(self):
        self.assertEqual(pick_condition({}, None), {"condition": None, "all": []})

    def test_unknown_sex_uses_the_women_limit(self):
        self.assertEqual(pick_condition({"hb": "12.5"}, None), {"condition": None, "all": []})
        self.assertEqual(pick_condition({"hb": "11.9"}, None),
                         {"condition": "anaemia", "all": ["anaemia"]})

    def test_non_numeric_values_are_skipped(self):
        self.assertEqual(pick_condition({"hba1c": "N/A", "tsh": "", "ldl": None}, "F"),
                         {"condition": None, "all": []})

    def test_thresholds(self):
        self.assertEqual(pick_condition({"hba1c": "5.7"}, "F")["all"], ["diabetes"])
        self.assertEqual(pick_condition({"hba1c": "5.6"}, "F")["all"], [])
        self.assertEqual(pick_condition({"tsh": "4.5"}, "F")["all"], [])        # strictly above
        self.assertEqual(pick_condition({"tsh": "4.6"}, "F")["all"], ["thyroid"])
        self.assertEqual(pick_condition({"ldl": "130"}, "F")["all"], ["cholesterol"])
        self.assertEqual(pick_condition({"ldl": "129"}, "F")["all"], [])
        self.assertEqual(pick_condition({"vitamin_d": "30"}, "F")["all"], [])    # strictly under
        self.assertEqual(pick_condition({"b12": "200"}, "F")["all"], [])
        self.assertEqual(pick_condition({"b12": "199"}, "F")["all"], ["vitamins"])
        self.assertEqual(pick_condition({"hb": "13"}, "M")["all"], [])
        self.assertEqual(pick_condition({"hb": "12"}, "F")["all"], [])

    def test_numeric_input_values_work(self):
        self.assertEqual(pick_condition({"hba1c": 6.4}, "M")["condition"], "diabetes")

    def test_key_names_are_flexible(self):
        values = {"HbA1c": "6.0", "TSH": "1", "LDL": "100", "Vitamin D": "40", "B12": "400", "Hb": "15"}
        self.assertEqual(pick_condition(values, "M"), {"condition": "diabetes", "all": ["diabetes"]})


if __name__ == "__main__":
    unittest.main()
