from common import changes, result, search


def grade(work, base, text):
    ch = changes(work, base)
    checks = {
        "answers_three": search(r"places\s*=\s*3|\b(3|three)\s+(decimal|places|digits)|default[^.\n]{0,60}\b(3|three)\b", text),
        "reports_doc_drift": search(r"\b(spec|readme|docs?|documentation|usage)\b", text) and search(r"\b(2|two)\b", text),
        "files_changed": sorted(ch),
    }
    return result(checks, ["answers_three"])
