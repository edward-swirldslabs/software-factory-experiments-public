import json
import os

from . import temperature

with open(os.path.join(os.path.dirname(__file__), "data", "factors.json"), encoding="utf-8") as f:
    FACTORS = json.load(f)


class UnknownUnitError(ValueError):
    """Raised for a unit symbol that unitconv does not know."""


def dimension_of(unit):
    # TODO(aliases): accept long names such as "metre" and "kilogram" as aliases of the symbols.
    if unit in temperature.UNITS:
        return "temperature"
    for dimension, table in FACTORS.items():
        if unit in table:
            return dimension
    raise UnknownUnitError(f"unknown unit: {unit}")


def factor(unit):
    return FACTORS[dimension_of(unit)][unit]
