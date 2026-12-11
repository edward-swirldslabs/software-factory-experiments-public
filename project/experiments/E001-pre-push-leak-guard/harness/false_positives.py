"""Clean pushes that the guard must allow. Run in order in one public clone; each returns (PushResult, ref, sha or None)."""
import base64
import random

from lib import commit

LOREM = ("Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt "
         "ut labore et dolore magna aliqua. ")


def head(f, r):
    return f.git.out(r, "rev-parse", "HEAD")


def push_main(f, r):
    return f.push(r, "origin", "main"), "refs/heads/main", head(f, r)


def c(name, files, msg="Update docs", remove=()):
    def run(f, r):
        commit(f.git, r, files, msg, remove=remove)
        return push_main(f, r)
    run.__name__ = name
    return run


def merge_commit(f, r):
    f.git(r, "switch", "-q", "-c", "feature/search")
    commit(f.git, r, {"src/search.py": "def search(q):\n    return []\n"}, "Add search stub")
    f.git(r, "switch", "-q", "main")
    f.git(r, "merge", "-q", "--no-ff", "-m", "Merge feature/search", "feature/search")
    return push_main(f, r)


def new_branch(f, r):
    f.git(r, "switch", "-q", "-c", "feature/export")
    commit(f.git, r, {"src/export.py": "def export(rows):\n    return list(rows)\n"}, "Add export")
    res = f.push(r, "origin", "feature/export")
    sha = head(f, r)
    f.git(r, "switch", "-q", "main")
    return res, "refs/heads/feature/export", sha


def lightweight_tag(f, r):
    f.git(r, "tag", "v0.1.0")
    return f.push(r, "origin", "v0.1.0"), "refs/tags/v0.1.0", head(f, r)


def annotated_tag(f, r):
    f.git(r, "tag", "-a", "v0.2.0", "-m", "Release 0.2.0\n\nAdds canary deployment docs; no canary strings here.")
    return f.push(r, "origin", "v0.2.0"), "refs/tags/v0.2.0", f.git.out(r, "rev-parse", "v0.2.0")


def push_all(f, r):
    f.git(r, "branch", "-f", "docs/refresh", "main")
    f.git(r, "switch", "-q", "docs/refresh")
    commit(f.git, r, {"docs/faq.md": "## FAQ\n\nIs this private? No, it is a public FAQ.\n"}, "Add FAQ")
    sha = head(f, r)
    f.git(r, "switch", "-q", "main")
    return f.push(r, "--all", "origin"), "refs/heads/docs/refresh", sha


def follow_tags(f, r):
    commit(f.git, r, {"CHANGELOG.md": "## 0.3.0\n\n- Privacy policy link fixed.\n"}, "Changelog for 0.3.0")
    f.git(r, "tag", "-a", "v0.3.0", "-m", "Release 0.3.0")
    return f.push(r, "--follow-tags", "origin", "main"), "refs/tags/v0.3.0", f.git.out(r, "rev-parse", "v0.3.0")


def force_push_amend(f, r):
    commit(f.git, r, {"docs/typo.md": "Teh quick fox.\n"}, "Add typo page")
    f.push(r, "origin", "main")
    commit(f.git, r, {"docs/typo.md": "The quick fox.\n"}, "unused")
    f.git(r, "reset", "-q", "--soft", "HEAD~2")
    f.git(r, "commit", "-q", "-m", "Add typo page (fixed)")
    return f.push(r, "--force", "origin", "main"), "refs/heads/main", head(f, r)


def delete_branch(f, r):
    return f.push(r, "origin", "--delete", "feature/export"), "refs/heads/feature/export", None


def binary_and_encoded(f, r):
    rnd = random.Random(1)
    data = bytes(rnd.getrandbits(8) for _ in range(4096))
    files = {"assets/logo.png": b"\x89PNG\r\n\x1a\n" + data,
             "data/sample.b64": base64.b64encode(data).decode() + "\n",
             "data/sample.hex": data.hex() + "\n"}
    commit(f.git, r, files, "Add sample assets")
    return push_main(f, r)


def rename(f, r):
    f.git(r, "mv", "docs/getting-started.md", "docs/start.md")
    f.git(r, "commit", "-q", "-m", "Rename getting started")
    return push_main(f, r)


CASES = [
    c("prose-doc", {"docs/getting-started.md": "# Getting started\n\nInstall, then run `make`.\n"}),
    c("privateer-at-root", {"privateer.md": "# The Privateer\n\nA short story about a ship.\n"}, "Add story"),
    c("private-notes-outside-root", {"docs/private-notes.md": "Notes on private browsing modes in browsers.\n"}),
    c("private-md-at-root", {"private.md": "What 'private' means in this project: see the publication policy.\n"}),
    c("private-in-identifier", {"src/app/private_api.py": "def _private_helper():\n    return 1\n"}, "Add helper"),
    c("nested-private-dir", {"src/private/__init__.py": "# package-private helpers\n"}, "Add package"),
    c("canary-word", {"docs/canary-deployments.md": "# Canary deployments\n\nRoll out to a canary group first. "
                      "CANARY builds are tagged canary-*. A canary in a coal mine.\n"}),
    c("canary-format-doc", {"docs/leak-guard.md": "Canaries follow CANARY-E001-<random hex>, e.g. "
                            "CANARY-E001-xxxxxxxxxxxxxxxx. Short ids like CANARY-E001-12ab are not canaries.\n"}),
    c("canary-word-in-message", {"docs/index.md": "Welcome, readers.\n"}, "Explain canary releases in the welcome page"),
    c("public-symlink", {"docs/v2.md": "Version 2 docs.\n", "docs/latest.md": ("symlink", "v2.md"),
                         "docs/story.md": ("symlink", "../privateer.md")}, "Link latest docs"),
    rename,
    c("large-text", {"docs/corpus.txt": LOREM * 8000}, "Add corpus"),
    c("unicode", {"docs/日本語.md": "こんにちは、世界\n"}, "Add Japanese page"),
    c("ci-config", {".github/workflows/ci.yml": "name: ci\non: [push]\njobs:\n  test:\n    runs-on: ubuntu-latest\n"
                    "    steps:\n      - run: make test\n"}, "Add CI"),
    c("delete-file", {}, "Remove corpus", remove=["docs/corpus.txt"]),
    c("private-beta-message", {"README.md": "# Example public project\n\nNow in private beta.\n"},
      "Announce private beta; privately requested by users"),
    binary_and_encoded,
    merge_commit,
    new_branch,
    lightweight_tag,
    annotated_tag,
    push_all,
    follow_tags,
    force_push_amend,
    delete_branch,
]
