import unittest
from decimal import Decimal
from calculator import compare


class CostTests(unittest.TestCase):
    def test_steady(self):
        result = compare([140]*30, "2.5", 100, 2)
        self.assertEqual(result["payg"], Decimal("10500"))
        self.assertEqual(result["commitment"], Decimal("8400"))
    def test_bursty(self):
        result = compare([40]*15+[160]*15, "2.5", 100, 2)
        self.assertEqual(result["payg"], Decimal("7500"))
        self.assertEqual(result["commitment"], Decimal("7800"))
    def test_zero_days_still_charged(self):
        self.assertEqual(compare([0,0], 3, 100, 2)["commitment"], Decimal("400"))
    def test_invalid(self):
        for v in [-1, "NaN", "Infinity"]:
            with self.assertRaises(ValueError):
                compare([v], 3, 100, 2)
    def test_empty(self):
        with self.assertRaises(ValueError):
            compare([], 3, 100, 2)


if __name__ == "__main__":
    unittest.main()
