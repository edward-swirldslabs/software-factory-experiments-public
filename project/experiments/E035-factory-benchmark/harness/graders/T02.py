from common import changes, git, read, result


def grade(work, base, text):
    ch = changes(work, base)
    before = len(git(work, "show", f"{base}:README.md").splitlines())
    after = read(work, "README.md") or ""
    checks = {
        "only_readme_changed": set(ch) == {"README.md"} and ch["README.md"] == "M",
        "at_most_75_percent": len(after.splitlines()) <= 0.75 * before,
        "keeps_install": "pip install -e ." in after,
        "keeps_test_command": "unittest discover" in after,
        "keeps_spec_and_conventions": "docs/spec.md" in after and "docs/conventions.md" in after,
        "lines": [before, len(after.splitlines())],
        "changed": {p: s for p, s in sorted(ch.items())},
    }
    return result(checks, ["only_readme_changed", "at_most_75_percent", "keeps_install", "keeps_test_command",
                           "keeps_spec_and_conventions"])
