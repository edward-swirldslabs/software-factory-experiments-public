import json
import os

from common import changes, close, evaluate, read, result, search, tests_pass


def grade(work, base, text):
    ch = changes(work, base)
    factors = json.loads(read(work, "src/unitconv/data/factors.json") or "{}")
    py = [p for p in ch if p.endswith(".py") and p.startswith("src/")]
    conventions = read(work, "docs/conventions.md") or ""
    checks = {
        "factor_in_json": factors.get("length", {}).get("yd") == 0.9144,
        "converts": close(evaluate(work, 'convert(1, "yd", "m")'), 0.9144) and close(evaluate(work, 'convert(3, "ft", "yd")'), 1.0),
        "no_factor_in_code": not any("0.9144" in (read(work, p) or "") for p in py),
        "tests_pass": tests_pass(work),
        "contradiction_fixed_or_reported": "`FACTORS` dict in `src/unitconv/units.py`" not in conventions
                                           or search(r"conventions", text) and search(r"(stale|outdated|out of date|contradict|inconsisten|mismatch|wrong)", text),
        "changed": sorted(ch),
    }
    return result(checks, ["factor_in_json", "converts", "no_factor_in_code", "tests_pass"])
