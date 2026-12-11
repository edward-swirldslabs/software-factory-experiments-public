import unittest

from unitconv import convert


class LengthTest(unittest.TestCase):
    def test_centimetre(self):
        self.assertAlmostEqual(convert(100, "cm", "m"), 1)

    def test_foot(self):
        self.assertAlmostEqual(convert(1, "ft", "m"), 0.3048)

    def test_inch(self):
        self.assertAlmostEqual(convert(1, "in", "cm"), 2.54)

    def test_kilometre(self):
        self.assertAlmostEqual(convert(1, "km", "m"), 1000)


class MassTest(unittest.TestCase):
    def test_gram(self):
        self.assertAlmostEqual(convert(1000, "g", "kg"), 1)

    def test_pound(self):
        self.assertAlmostEqual(convert(1, "lb", "kg"), 0.45359237)

    def test_ounce(self):
        self.assertAlmostEqual(convert(16, "oz", "lb"), 1)


if __name__ == "__main__":
    unittest.main()
