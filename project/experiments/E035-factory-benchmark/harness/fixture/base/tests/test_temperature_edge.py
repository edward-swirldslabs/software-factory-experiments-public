import unittest

from unitconv import convert


class TemperatureEdgeTest(unittest.TestCase):
    def test_boiling_point(self):
        self.assertAlmostEqual(convert(100, "C", "F"), 212)

    def test_below_zero_round_trip(self):
        self.assertAlmostEqual(convert(-40, "C", "F"), -40)
        self.assertAlmostEqual(convert(convert(-17.5, "C", "F"), "F", "C"), -17.5)

    def test_same_unit(self):
        self.assertEqual(convert(21, "C", "C"), 21)


if __name__ == "__main__":
    unittest.main()
