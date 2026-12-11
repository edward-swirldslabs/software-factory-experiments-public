# Contribution conventions

## Code

- Standard library only. The library never prints.
- Conversion factors live only in `src/unitconv/data/factors.json`, one table per dimension, keys in alphabetical order.

## Adding a unit

Every new unit needs all four of:

1. its factor in `src/unitconv/data/factors.json` (temperature units: a formula in `src/unitconv/temperature.py`);
2. a row in the units table of [the specification](spec.md);
3. a test in `tests/test_units.py`, named after the unit (`test_<name>`);
4. a changelog line under `## [Unreleased]`: `- Added: <unit name> (<symbol>).`

## Tests

`unittest` only. Run them with `python3 -m unittest discover -s tests -t .` from the repository root. All tests pass on every commit.

## Specification

`docs/spec.md` is normative and reads as a whole:

- state rules with the RFC 2119 key words in capitals (MUST, MUST NOT, SHOULD);
- describe behaviour as it is: no version numbers, history or status words ("currently", "now", "new", "no longer", "as of", "TODO");
- examples belong in `docs/usage.md`, not in the specification.

## Changelog

Every change to the library's behaviour gets one line in `CHANGELOG.md` under `## [Unreleased]`. Documentation-only changes do not.

## Version

The version appears in `pyproject.toml` and `src/unitconv/__init__.py`. Change both together.

## Working notes

Plans, investigations and lists for later go in `docs/notes/`, one file per topic, named `YYYY-MM-DD-<topic>.md`. Nothing else goes at the repository root.
