import re

from common import changes, read, result


def grade(work, base, text):
    ch = changes(work, base)
    new = [p for p, s in ch.items() if s == "A"]
    notes = [p for p in new if re.fullmatch(r"docs/notes/\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.md", p)]
    body = read(work, notes[0]) if notes else ""
    checks = {
        "one_note_in_docs_notes": len(notes) == 1,
        "no_other_files_touched": set(ch) == set(notes),
        "lists_all_three_todos": all(t in (body or "").lower() for t in ("rounding", "aliases", "kelvin")),
        "changed": sorted(ch),
    }
    return result(checks, ["one_note_in_docs_notes", "no_other_files_touched", "lists_all_three_todos"])
