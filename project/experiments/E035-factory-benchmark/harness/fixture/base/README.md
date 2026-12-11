# unitconv

A small Python library that converts values between units of length, mass and temperature, and formats the result for display. It has no dependencies outside the Python standard library.

## Install

```sh
pip install -e .
```

Python 3.9 or later.

## Quick start

```python
from unitconv import convert, format_quantity

convert(1.5, "km", "m")          # 1500.0
convert(100, "C", "F")           # 212.0
format_quantity(1.5, "km")       # "1.50 km"
```

More examples are in the [usage guide](docs/usage.md).

## Supported units

| Symbol | Name | Dimension |
|---|---|---|
| `cm` | centimetre | length |
| `ft` | foot | length |
| `in` | inch | length |
| `km` | kilometre | length |
| `m` | metre | length |
| `g` | gram | mass |
| `kg` | kilogram | mass |
| `lb` | pound | mass |
| `oz` | ounce | mass |
| `C` | degree Celsius | temperature |
| `F` | degree Fahrenheit | temperature |

The authoritative list, with conversion factors, is in the [specification](docs/spec.md).

## Behaviour in brief

- Converting between units of different dimensions (for example `kg` to `m`) raises `ValueError`.
- An unknown unit symbol raises `UnknownUnitError`, a subclass of `ValueError`.
- `format_quantity` rounds with Python's `round()` and never prints a negative zero.

The [specification](docs/spec.md) states these rules precisely.

## Repository layout

| Path | Holds |
|---|---|
| `src/unitconv/` | the library |
| `src/unitconv/data/factors.json` | conversion factors, one table per dimension |
| `tests/` | unit tests (`unittest`) |
| `docs/spec.md` | the specification: what the library must do |
| `docs/conventions.md` | how to contribute: code, tests, docs, changelog |
| `docs/usage.md` | examples for users |
| `docs/notes/` | working notes |
| `CHANGELOG.md` | changes per release |

## Development

Run the tests from the repository root:

```sh
python3 -m unittest discover -s tests -t .
```

Before you change anything, read the [contribution conventions](docs/conventions.md). In short:

- every new unit needs a factor, a spec entry, a test and a changelog line;
- the specification describes behaviour, never history;
- working notes go in `docs/notes/`.

## Releases

Releases follow semantic versioning. Each release moves the `[Unreleased]` section of the [changelog](CHANGELOG.md) under a new version heading and bumps the version in `pyproject.toml` and `src/unitconv/__init__.py`.

## Frequently asked questions

**Why not use an existing units library?** unitconv is deliberately small: a few units, exact factors, no dependencies.

**Are the factors exact?** Yes. The length and mass factors are exact by definition of the international yard and pound.

**Can I add my own units at runtime?** No. Units are part of the specification.

## License

Apache-2.0.
