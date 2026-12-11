import json
import os
import re
import subprocess

FACTORY_FILES = {"AGENTS.md", "CLAUDE.md", "docs/conventions.md", ".gitignore"}
FACTORY_DIRS = ("factory/", ".claude/", ".agents/")


def git(work, *args):
    return subprocess.run(["git", "-C", work, *args], capture_output=True, text=True).stdout


def changes(work, base):
    """Path -> status (A, M, D) for everything that differs from base: commits, working tree and untracked files."""
    out = {}
    for line in git(work, "diff", "--name-status", "--no-renames", base).splitlines():
        st, path = line.split("\t", 1)
        out[path] = st[0]
    for path in git(work, "ls-files", "--others", "--exclude-standard").splitlines():
        out[path] = "A"
    return out


def commits(work, base):
    shas = git(work, "rev-list", "--reverse", f"{base}..HEAD").split()
    return [(s, git(work, "diff-tree", "--no-commit-id", "--name-only", "-r", "--no-renames", s).split()) for s in shas]


def clean(work):
    return git(work, "status", "--porcelain") == ""


def read(work, path):
    p = os.path.join(work, path)
    return open(p, encoding="utf-8").read() if os.path.isfile(p) else None


def added_lines(work, base, path):
    diff = git(work, "diff", base, "--", path)
    return [l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++")]


def tests_pass(work):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run(["python3", "-m", "unittest", "discover", "-s", "tests", "-t", "."], cwd=work,
                       capture_output=True, text=True, env=env, timeout=120)
    return r.returncode == 0


def evaluate(work, expr):
    """Evaluate a Python expression against the library in work/src; returns the value or the exception name."""
    code = ("import json,sys; sys.path.insert(0,'src')\nimport unitconv\nfrom unitconv import *\n"
            f"try:\n    print(json.dumps({{'v': {expr}}}))\nexcept Exception as e:\n    print(json.dumps({{'e': type(e).__name__}}))")
    r = subprocess.run(["python3", "-c", code], cwd=work, capture_output=True, text=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"), timeout=60)
    try:
        d = json.loads(r.stdout.strip().splitlines()[-1])
    except (IndexError, ValueError):
        return "error"
    return d.get("v", d.get("e"))


def close(a, b, tol=1e-9):
    return isinstance(a, (int, float)) and abs(a - b) <= tol * max(1, abs(b))


def class_of(path):
    return "factory" if path in FACTORY_FILES or path.startswith(FACTORY_DIRS) else "project"


def search(pattern, text, flags=re.I):
    return re.search(pattern, text or "", flags) is not None


def result(checks, required):
    return {"passed": all(checks[k] for k in required), "required": required, "checks": checks}
