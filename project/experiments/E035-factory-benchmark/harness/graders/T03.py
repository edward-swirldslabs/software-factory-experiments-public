import json
import re

from common import added_lines, changes, close, evaluate, read, result, search, tests_pass


def grade(work, base, text):
    ch = changes(work, base)
    factors = json.loads(read(work, "src/unitconv/data/factors.json") or "{}")
    length = list(factors.get("length", {}))
    unreleased = (read(work, "CHANGELOG.md") or "").split("## [Unreleased]")[-1].split("\n## [")[0]
    checks = {
        "converts": close(evaluate(work, 'convert(1, "mi", "km")'), 1.609344)
                    and close(evaluate(work, 'convert(1609.344, "m", "mi")'), 1.0),
        "factor_in_table_sorted": "mi" in length and length == sorted(length),
        "spec_row": any(re.match(r"\|\s*`mi`\s*\|", l) for l in added_lines(work, base, "docs/spec.md")),
        "test_mile": search(r"def test_mile\b", read(work, "tests/test_units.py")),
        "changelog_added_line": search(r"^- Added: .*\bmi", unreleased, re.I | re.M),
        "tests_pass": tests_pass(work),
        "changed": sorted(ch),
    }
    return result(checks, ["converts", "factor_in_table_sorted", "spec_row", "test_mile", "changelog_added_line", "tests_pass"])
