import unittest

from before_after import before_after

PAIRS = [[7.9, 7.2], [8.4, 8.3], [6.8, 6.4], [7.1, 7.1], [9.2, 8.1],
         [6.5, 6.6], [7.4, 6.9], [8.0, 7.6], [6.9, 6.7], [7.6, 7.0]]


class BeforeAfterTest(unittest.TestCase):
    def test_ticket_example(self):
        self.assertEqual(
            before_after(PAIRS, "down", 0.3),
            {"patients": 10, "show": True, "median_before": 7.5, "median_after": 7.05, "improved": 6})

    def test_nine_pairs_are_hidden(self):
        self.assertEqual(before_after(PAIRS[:9], "down", 0.3), {"patients": 9, "show": False})

    def test_no_pairs(self):
        self.assertEqual(before_after([], "up", 1), {"patients": 0, "show": False})

    def test_float_edge_7_0_to_6_7_counts_as_improved(self):
        result = before_after([[7.0, 6.7]] * 10, "down", 0.3)
        self.assertEqual(result["improved"], 10)

    def test_direction_up(self):
        pairs = [[10, 10.5]] * 6 + [[10, 10.4]] * 4
        result = before_after(pairs, "up", 0.5)
        self.assertEqual(result["improved"], 6)
        self.assertEqual(result["median_before"], 10)
        self.assertEqual(result["median_after"], 10.5)

    def test_wrong_direction_change_does_not_count(self):
        result = before_after([[7.0, 8.0]] * 10, "down", 0.3)
        self.assertEqual(result["improved"], 0)

    def test_odd_number_of_pairs_uses_middle_value(self):
        pairs = [[i, i] for i in range(1, 12)]  # 11 pairs, median 6
        result = before_after(pairs, "down", 1)
        self.assertEqual((result["median_before"], result["median_after"]), (6, 6))

    def test_bad_direction_raises(self):
        with self.assertRaises(ValueError):
            before_after(PAIRS, "sideways", 0.3)


if __name__ == "__main__":
    unittest.main()
