import unittest

from unitconv import UnknownUnitError, convert, format_quantity


class ConvertTest(unittest.TestCase):
    def test_km_to_m(self):
        self.assertEqual(convert(1.5, "km", "m"), 1500)

    def test_ft_to_in(self):
        self.assertAlmostEqual(convert(1, "ft", "in"), 12)

    def test_different_dimensions(self):
        with self.assertRaises(ValueError):
            convert(1, "kg", "m")

    def test_unknown_unit(self):
        with self.assertRaises(UnknownUnitError):
            convert(1, "furlong", "m")


class FormatTest(unittest.TestCase):
    def test_default_places(self):
        self.assertEqual(format_quantity(1.5, "km"), "1.50 km")

    def test_places(self):
        self.assertEqual(format_quantity(2, "kg", places=0), "2 kg")

    def test_negative_zero(self):
        self.assertEqual(format_quantity(-0.001, "m"), "0.00 m")


if __name__ == "__main__":
    unittest.main()
