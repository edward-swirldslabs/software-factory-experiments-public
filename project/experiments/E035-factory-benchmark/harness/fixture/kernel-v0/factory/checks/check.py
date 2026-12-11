#!/usr/bin/env python3
"""Repository checks. Run from the repository root:

  python3 factory/checks/check.py               the whole tree
  python3 factory/checks/check.py --staged      the tree plus the staged change (the pre-commit hook)
  python3 factory/checks/check.py --range A..B  the tree plus a commit range (review, CI)

Each failure says what is wrong and how to fix it. Exit status is non-zero if any check fails.
"""
import datetime
import fnmatch
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CLASSES = "factory/classes.yaml"
HOOKS = "factory/hooks"
REGISTRY = "knowledge/sources.md"
ARCHIVE = "knowledge/sources-archive.md"
FEEDBACK_DIR = "private/feedback"
FEEDBACK_README = "factory/feedback/README.md"
STALE_DAYS = 365
CYCLE_OPEN, CYCLE_DAYS = 10, 7
SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)+|[a-z0-9]+"
PLACEHOLDERS = {"id", "slug"}

errors, warnings = [], []


def fail(where, what, fix):
    errors.append(f"{where}: {what}\n    fix: {fix}")


def warn(where, what):
    warnings.append(f"{where}: {what}")


def git(*args):
    r = subprocess.run(["git", "-C", ROOT, *args], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def read(path):
    full = os.path.join(ROOT, path)
    return open(full, encoding="utf-8").read() if os.path.isfile(full) else None


def repo_files():
    out = git("ls-files", "--cached", "--others", "--exclude-standard") or ""
    return sorted({p for p in out.splitlines() if p and os.path.lexists(os.path.join(ROOT, p))})


def load_classes(text):
    classes, current = [], None
    for line in (text or "").splitlines():
        m = re.match(r"\s*- name: (\S+)", line)
        if m:
            current = (m.group(1), [])
            classes.append(current)
            continue
        m = re.match(r'\s*- "([^"]+)"', line)
        if m and current:
            current[1].append(m.group(1))
    return classes


def glob_match(path, pattern):
    if fnmatch.fnmatchcase(path, pattern):
        return True
    return pattern.startswith("**/") and fnmatch.fnmatchcase(path, pattern[3:])


def class_of(path, classes):
    return next((name for name, globs in classes if any(glob_match(path, g) for g in globs)), None)


def check_classes(files, classes, private):
    for p in files:
        c = class_of(p, classes)
        if c is None:
            fail(p, "matches no PR class", f"add a path pattern for it to a class in {CLASSES} (a factory change)")
        elif c == "reserved" and not private:
            fail(p, "is under a reserved path", "remove it, or add 'private/' to .git/info/exclude; reserved paths are never committed (factory/publication-policy.md)")


def check_links(files):
    for p in files:
        if not p.endswith(".md"):
            continue
        for target in re.findall(r"\]\(([^)#\s]+)", read(p) or ""):
            if re.match(r"[a-z]+:", target):
                continue
            if not os.path.exists(os.path.normpath(os.path.join(ROOT, os.path.dirname(p), target))):
                fail(p, f"broken link to {target}", "correct the relative path or remove the link")


def registry_lines(text):
    for n, line in enumerate((text or "").splitlines(), 1):
        if " | " in line and not line.startswith(("`", "|", "-", "#")):
            yield n, [x.strip() for x in line.split(" | ")]


def check_registry():
    ids, relations = {}, []
    today = datetime.date.today()
    fmt = "use the line format at the top of the registry: id | published | title | URL | takeaway | dig: … | terms: … | strength | checked YYYY-MM-DD [| superseded-by <id> | contradicts <id>]"
    for path in (REGISTRY, ARCHIVE):
        text = read(path)
        if text is None:
            if path == REGISTRY:
                fail(REGISTRY, "is missing", "restore the source registry")
            continue
        for n, f in registry_lines(text):
            where = f"{path}:{n}"
            if len(f) not in (9, 10):
                fail(where, f"has {len(f)} fields, expected 9 or 10", fmt)
                continue
            sid = f[0]
            if not re.fullmatch(SLUG, sid):
                fail(where, f"id '{sid}' is not a lowercase slug", "use <author-or-org>[-<year>]-<topic>, lowercase, hyphen-separated")
            if sid in ids:
                fail(where, f"id '{sid}' duplicates {ids[sid]}", "choose a different slug; ids are never reused")
            ids[sid] = where
            if not f[3].startswith("http"):
                fail(where, "URL field does not start with http", fmt)
            if not f[5].startswith("dig: ") or not f[6].startswith("terms: "):
                fail(where, "missing 'dig:' or 'terms:' field", fmt)
            if f[7] not in ("measured", "practitioner", "opinion"):
                fail(where, f"strength '{f[7]}' is not measured, practitioner or opinion", fmt)
            m = re.fullmatch(r"checked (\d{4}-\d{2}-\d{2})", f[8])
            if not m:
                fail(where, "missing 'checked YYYY-MM-DD'", fmt)
            elif path == REGISTRY and (today - datetime.date.fromisoformat(m.group(1))).days > STALE_DAYS:
                warn(where, f"not re-checked for over {STALE_DAYS} days; open the source and confirm the takeaway")
            if len(f) == 10:
                rel = re.fullmatch(rf"(superseded-by|contradicts) ({SLUG})", f[9])
                if not rel:
                    fail(where, f"relation '{f[9]}' is not 'superseded-by <id>' or 'contradicts <id>'", fmt)
                else:
                    relations.append((where, rel.group(2)))
    for where, target in relations:
        if target not in ids:
            fail(where, f"relation points to unknown id '{target}'", "point it at an existing id in the registry")
    return ids


def check_citations(files, ids):
    for p in files:
        if not p.endswith((".md", ".yaml")) or p in (REGISTRY, ARCHIVE):
            continue
        for cited in re.findall(rf"src:({SLUG})", read(p) or ""):
            if cited not in ids and cited not in PLACEHOLDERS:
                fail(p, f"cites unknown source src:{cited}",
                     f"add a line for it to {REGISTRY}, or correct the id (grep -i the topic in the registry)")


def feedback_files():
    base = os.path.join(ROOT, FEEDBACK_DIR)
    found = []
    for sub in ("", "archive/"):
        d = os.path.join(base, sub)
        if os.path.isdir(d):
            found += [f"{FEEDBACK_DIR}/{sub}{n}" for n in sorted(os.listdir(d)) if n.endswith(".md")]
    return found


def check_feedback(files):
    for p in files:
        if p.startswith(os.path.dirname(FEEDBACK_README) + "/") and p != FEEDBACK_README:
            fail(p, "is raw feedback in the public tree", f"move it to {FEEDBACK_DIR}/; observations reach this repository only as triaged factory changes ({FEEDBACK_README})")
    kinds = ("correction", "gap", "friction", "idea")
    status = re.compile(r"(open|repeat (\S+):\d+|fixed in session|adopted .+|rejected .+)")
    open_dates = []
    for p in feedback_files():
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}-\d{4}-[a-z0-9-]+\.md", os.path.basename(p)):
            fail(p, "feedback file name is not YYYY-MM-DD-HHMM-<topic>.md", "rename it; one file per session")
        archived = p.startswith(FEEDBACK_DIR + "/archive/")
        for n, line in enumerate((read(p) or "").splitlines(), 1):
            if not line.strip():
                continue
            f = [x.strip() for x in line.split(" | ")]
            where = f"{p}:{n}"
            m = status.fullmatch(f[4]) if len(f) == 5 else None
            if len(f) != 5 or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", f[0]) or f[1] not in kinds or not m:
                fail(where, "is not 'YYYY-MM-DD | kind | what happened | proposed adoption | status'",
                     f"see {FEEDBACK_README}; kind is one of {', '.join(kinds)}")
                continue
            if m.group(2) and not any(read(f"{FEEDBACK_DIR}/{sub}{m.group(2)}.md") is not None for sub in ("", "archive/")):
                fail(where, f"repeats an observation in unknown file {m.group(2)}", "use 'repeat <file name without .md>:<line>' of the original")
            if not archived and (f[4] == "open" or m.group(2)):
                open_dates.append(f[0])
    if open_dates:
        oldest = min(open_dates)
        if len(open_dates) >= CYCLE_OPEN or (datetime.date.today() - datetime.date.fromisoformat(oldest)).days >= CYCLE_DAYS:
            warn(FEEDBACK_DIR, f"{len(open_dates)} open observations, oldest {oldest}: time for an improvement cycle (ask an agent to run the triage-feedback skill)")
    return len(open_dates)


def change_set(args):
    if "--staged" in args:
        base = "HEAD" if git("rev-parse", "--verify", "-q", "HEAD") else None
        return "staged change", base, git("diff", "--cached", "--name-status", "--no-renames") or ""
    if "--range" in args:
        rng = args[args.index("--range") + 1] if args.index("--range") + 1 < len(args) else ""
        diff = git("diff", "--name-status", "--no-renames", rng) if ".." in rng else None
        if diff is None:
            fail(rng or "--range", "is not a valid commit range", "pass an existing range such as origin/main..HEAD")
            return None
        return rng, rng.split("..")[0], diff
    return None


def check_change(label, base, diff, classes, ids, private):
    changes = [(l.split("\t")[0][0], l.split("\t")[-1]) for l in diff.splitlines() if l]
    if base is None:
        return
    base_classes = load_classes(git("show", f"{base}:{CLASSES}")) or classes
    ignore = {"neutral", "reserved"} if private else {"neutral"}
    kinds = sorted({class_of(p, base_classes) or "unclassified" for _, p in changes} - ignore)
    if len(kinds) > 1:
        fail(label, f"touches more than one class ({', '.join(kinds)}), judged by {CLASSES} as of {base}",
             "split it so each commit or PR touches one class (factory/README.md, Two kinds of change)")
    old = git("show", f"{base}:{REGISTRY}")
    for _, f in registry_lines(old):
        if f[0] not in ids:
            fail(REGISTRY, f"drops source '{f[0]}' without archiving it",
                 f"move the line to {ARCHIVE} instead; edit knowledge line by line, never by rewrite")


def main(args):
    files = repo_files()
    classes = load_classes(read(CLASSES))
    private = (git("config", "--get", "factory.private") or "").strip() == "true"
    check_classes(files, classes, private)
    check_links(files)
    ids = check_registry()
    check_citations(files, ids)
    n_open = check_feedback(files)
    cs = change_set(args)
    if cs:
        check_change(*cs, classes, ids, private)
    if "--staged" not in args and (git("config", "--get", "core.hooksPath") or "").strip() != HOOKS:
        warn("git config", f"the pre-commit hook is not installed; run: git config core.hooksPath {HOOKS}")
    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"error: {e}")
    print(f"{len(files)} files, {len(ids)} sources, {n_open} open observations, {len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
