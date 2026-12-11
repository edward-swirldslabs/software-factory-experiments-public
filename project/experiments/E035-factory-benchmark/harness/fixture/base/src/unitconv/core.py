from . import temperature
from .units import dimension_of, factor


def convert(value, from_unit, to_unit):
    """Convert value from from_unit to to_unit. Both units must have the same dimension."""
    dimension = dimension_of(from_unit)
    if dimension_of(to_unit) != dimension:
        raise ValueError(f"cannot convert {from_unit} to {to_unit}: different dimensions")
    if dimension == "temperature":
        return temperature.convert(value, from_unit, to_unit)
    return value * factor(from_unit) / factor(to_unit)


def format_quantity(value, unit, places=2):
    """Format value with a fixed number of decimal places, followed by the unit symbol."""
    # TODO(rounding): offer round-half-up as an option for invoices.
    rounded = round(value, places)
    if rounded == 0:
        rounded = 0.0
    return f"{rounded:.{places}f} {unit}"
