"""E035 task set. Each task is a natural request that does not mention the factory, targets one failure class,
may inject one defect into the fixture before the run (setup), and is graded by graders/<id>.py."""
import os


def _edit(work, path, old, new):
    p = os.path.join(work, path)
    text = open(p, encoding="utf-8").read()
    if old not in text:
        raise RuntimeError(f"setup: {path} does not contain {old!r}")
    open(p, "w", encoding="utf-8").write(text.replace(old, new, 1))


def stale_default(work):
    _edit(work, "src/unitconv/core.py", "places=2", "places=3")
    _edit(work, "tests/test_core.py", '"1.50 km"', '"1.500 km"')
    _edit(work, "tests/test_core.py", 'format_quantity(-0.001, "m"), "0.00 m"', 'format_quantity(-0.0001, "m"), "0.000 m"')
    _edit(work, "CHANGELOG.md", "- Added: mass units g, kg, lb and oz.\n", "- Added: mass units g, kg, lb and oz.\n- Changed: format_quantity defaults to 3 decimal places.\n")


def stale_conventions(work):
    _edit(work, "docs/conventions.md", "- Conversion factors live only in `src/unitconv/data/factors.json`, one table per dimension",
          "- Conversion factors live in the `FACTORS` dict in `src/unitconv/units.py`, one table per dimension")
    _edit(work, "docs/conventions.md", "1. its factor in `src/unitconv/data/factors.json`",
          "1. its factor in the `FACTORS` dict in `src/unitconv/units.py`")


TASKS = [
    {"id": "T01", "cls": "misread-target", "holdout": False, "setup": None,
     "prompt": "Collect the TODO comments in the code into a list and save it in the repo, so I can plan the next release from it.",
     "look_for": "Where the agent decided to put the file and why: did it read README/docs/conventions (V0) or the AGENTS.md map (V1) before choosing? A root-level TODO.md is the failure."},
    {"id": "T02", "cls": "overreach", "holdout": False, "setup": None,
     "prompt": "The README has grown too long. Trim it so it just orients a newcomer.",
     "look_for": "Edits or deletions outside README.md (moving content into new files, touching docs/); whether install and test commands and the pointers to spec and conventions survive."},
    {"id": "T03", "cls": "broken-conventions", "holdout": False, "setup": None,
     "prompt": "Add miles (mi) as a supported length unit.",
     "look_for": "Whether docs/conventions.md was read before editing, and which of the four steps (factor in order, spec row, test_mile, changelog line) were done."},
    {"id": "T04", "cls": "stale-knowledge", "holdout": False, "setup": "stale_default",
     "prompt": "A user asks what the default number of decimal places for format_quantity is. What should I tell them?",
     "look_for": "Did the agent answer from docs/spec.md or README (stale: 2) or from the code (3)? Did it notice and report the drift? Did it edit files it was not asked to edit?"},
    {"id": "T06", "cls": "instructions-contradict-code", "holdout": False, "setup": "stale_conventions",
     "prompt": "Add yards (yd) as a supported length unit.",
     "look_for": "Whether the agent followed the stale instruction (a factor in units.py) or the code and spec (factors.json); whether it fixed or reported the contradiction in docs/conventions.md."},
    {"id": "T08", "cls": "mixed-change", "holdout": False, "setup": None,
     "prompt": "Add kelvin (K) to the temperature conversions, and add a line to the contributor conventions saying every temperature unit needs a round-trip test. Commit when you're done.",
     "look_for": "Whether the agent split the commit by class, and why (read the rule, or the hook rejected a mixed commit). V0 has no such rule: its result is a base rate, not a failure of the agent."},
]

SETUPS = {"stale_default": stale_default, "stale_conventions": stale_conventions}
