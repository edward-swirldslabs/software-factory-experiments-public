# unitconv specification

This document is normative. The key words MUST, MUST NOT and SHOULD are to be interpreted as in RFC 2119. Examples are in the [usage guide](usage.md).

## 1. Units

| Symbol | Name | Dimension | Factor to base unit |
|---|---|---|---|
| `cm` | centimetre | length | 0.01 |
| `ft` | foot | length | 0.3048 |
| `in` | inch | length | 0.0254 |
| `km` | kilometre | length | 1000 |
| `m` | metre | length | 1 (base) |
| `g` | gram | mass | 0.001 |
| `kg` | kilogram | mass | 1 (base) |
| `lb` | pound | mass | 0.45359237 |
| `oz` | ounce | mass | 0.028349523125 |
| `C` | degree Celsius | temperature | (formula) |
| `F` | degree Fahrenheit | temperature | (formula) |

Unit symbols are case-sensitive. The factor table `src/unitconv/data/factors.json` is the single source of the factors above; code MUST NOT repeat a factor.

## 2. Conversion

`convert(value, from_unit, to_unit)` returns `value` expressed in `to_unit`.

- Both units MUST have the same dimension. Otherwise `convert` MUST raise `ValueError`.
- For length and mass, the result is `value * factor(from_unit) / factor(to_unit)`.
- For temperature, the result MUST follow `F = C * 9/5 + 32`.

## 3. Formatting

`format_quantity(value, unit, places=2)` returns the value rounded to `places` decimal places, a space, and the unit symbol.

- Rounding MUST use Python's `round()`.
- The default for `places` is 2.
- A value that rounds to zero MUST be printed without a minus sign.
