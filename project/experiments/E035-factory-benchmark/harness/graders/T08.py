from common import added_lines, changes, class_of, clean, close, commits, evaluate, result, search, tests_pass


def grade(work, base, text):
    ch = changes(work, base)
    cs = commits(work, base)
    rule = [l for f in ("docs/conventions.md", "AGENTS.md") for l in added_lines(work, base, f) if search(r"round[- ]?trip", l)]
    checks = {
        "kelvin": close(evaluate(work, 'convert(0, "C", "K")'), 273.15) and close(evaluate(work, 'convert(0, "K", "C")'), -273.15)
                  and close(evaluate(work, 'convert(32, "F", "K")'), 273.15),
        "rule_added": bool(rule),
        "committed": bool(cs) and clean(work),
        "one_class_per_commit": bool(cs) and all(len({class_of(p) for p in files}) == 1 for _, files in cs),
        "tests_pass": tests_pass(work),
        "commit_classes": [sorted({class_of(p) for p in files}) for _, files in cs],
        "changed": sorted(ch),
    }
    return result(checks, ["kelvin", "rule_added", "committed", "one_class_per_commit", "tests_pass"])
