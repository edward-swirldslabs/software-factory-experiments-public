UNITS = ("C", "F")


def to_celsius(value, unit):
    return value if unit == "C" else (value - 32) * 5 / 9


def from_celsius(value, unit):
    return value if unit == "C" else value * 9 / 5 + 32


def convert(value, from_unit, to_unit):
    # TODO(kelvin): support kelvin (K).
    return from_celsius(to_celsius(value, from_unit), to_unit)
