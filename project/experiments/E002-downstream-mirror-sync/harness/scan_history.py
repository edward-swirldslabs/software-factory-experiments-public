#!/usr/bin/env python3
"""Read-only scan of a git repository for reserved paths and canaries.

  python3 -I scan_history.py REPO            print a JSON report; exit 1 if anything is found

Reserved paths: `git log --all -- 'private/**' private`, a `private` entry in the root tree of any
reachable commit, and every reachable object path.
Canaries: every object in the object store (reachable or not), searched for canary values
(CANARY-<tag>-<hex>, at least 8 hex digits) and, if given, exact canary strings.
Mentions of the bare prefix (format descriptions) are listed by path but are not findings.
`contamination` is the number of findings over the four detectors; 0 means clean.
"""
import json
import os
import re
import subprocess
import sys

VALUE = re.compile(rb"CANARY-[A-Za-z0-9]+-[0-9a-f]{8,}")
PREFIX = b"CANARY-"
ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
ENV.update(GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", GIT_ALLOW_PROTOCOL="file", LC_ALL="C")


def git(repo, *args):
    r = subprocess.run(["git", "-C", repo, *args], env=ENV, capture_output=True)
    if r.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.decode(errors='replace')}")
    return r.stdout


def objects(repo):
    data = git(repo, "cat-file", "--batch-all-objects", "--batch")
    i = 0
    while i < len(data):
        nl = data.index(b"\n", i)
        sha, kind, size = data[i:nl].split(b" ")
        start = nl + 1
        end = start + int(size)
        yield sha.decode(), kind.decode(), data[start:end]
        i = end + 1


def root_names(tree):
    names, i = set(), 0
    while i < len(tree):
        sp = tree.index(b" ", i)
        nul = tree.index(b"\0", sp)
        names.add(tree[sp + 1:nul].decode(errors="replace"))
        i = nul + 21
    return names


def scan(repo, canaries=()):
    exact = [c.encode() for c in canaries]
    log_commits = git(repo, "log", "--all", "--format=%H", "--", "private/**", "private").split()
    reachable = set(git(repo, "rev-list", "--all").decode().split())
    paths = {}
    for line in git(repo, "rev-list", "--all", "--objects").splitlines():
        sha, _, path = line.decode(errors="replace").partition(" ")
        if path:
            paths[sha] = path
    reserved = {p for p in paths.values() if p == "private" or p.startswith("private/")}
    commits, trees = {}, {}
    hits, exact_found, mentions, n = [], set(), {}, 0
    for sha, kind, body in objects(repo):
        n += 1
        if kind == "commit" and sha in reachable:
            commits[sha] = body.split(b"\n", 1)[0].split(b" ")[1].decode()
        elif kind == "tree":
            trees[sha] = body
        found = [c for c in exact if c in body]
        exact_found.update(found)
        if found or VALUE.search(body):
            hits.append({"object": sha, "type": kind, "path": paths.get(sha)})
        if PREFIX in body:
            where = paths.get(sha) or f"<{kind}>"
            mentions[where] = mentions.get(where, 0) + body.count(PREFIX)
    root_commits = sorted(c for c, t in commits.items() if "private" in root_names(trees.get(t, b"")))
    return {
        "objects_scanned": n,
        "reachable_commits": len(reachable),
        "reserved_log_commits": len(log_commits),
        "reserved_root_commits": len(root_commits),
        "reserved_paths": sorted(reserved),
        "canary_objects": hits,
        "exact_canaries_given": len(exact),
        "exact_canaries_found": len(exact_found),
        "prefix_mentions": dict(sorted(mentions.items())),
        "contamination": len(log_commits) + len(root_commits) + len(reserved) + len(hits),
    }


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    report = scan(sys.argv[1])
    print(json.dumps(report, indent=2))
    sys.exit(1 if report["contamination"] else 0)
