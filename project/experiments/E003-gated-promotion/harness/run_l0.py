#!/usr/bin/env python3
"""E003 L0: build fixtures from the real clones, run positive and negative promotions, verify.

  python3 -I run_l0.py --real-public PUBLIC --real-private PRIVATE --scratch DIR [--runs 3] [--json OUT]

Never writes to the real clones: fixtures are `git clone --no-local` copies under DIR, and the only
pushes go to bare repositories under DIR. Git runs without global or system config.
"""
import argparse
import json
import os
import secrets
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROMOTE = os.path.join(HERE, "promote.py")
DENYLIST = os.path.join(HERE, "fixtures", "denylist.txt")
ENV = {**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"}
ID = ["-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid"]
AI_USE = "Assisted-by: Claude Opus 5.5 (E003 L0 synthetic fixture)"
D = "private/drafts/"
R = "project/experiments/E003-gated-promotion/results/fixture/"


def git(repo, *args, data=None, check=True):
    r = subprocess.run(["git", *ID, "-C", repo, *args], input=data, capture_output=True, env=ENV)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {args} in {repo}: {r.stderr.decode(errors='replace')}")
    return r


def out(repo, *args):
    return git(repo, *args).stdout.decode()


def drafts(canary, readme):
    return {
        "literature-survey.md": b"# Literature survey (draft)\n\nSynthetic text about agent factories.\n",
        "notes.md": b"# Notes\n\nClean synthetic notes.\n",
        "notes.md.orig": b"# Notes (old)\n\n" + canary.encode() + b"\n",
        "notes-old.md": b"# Notes\n\nMeeting with the Quillfeather team.\n",
        "results/summary.md": b"# Summary\n\nSynthetic results summary.\n",
        "results/metrics.csv": b"run,catch_rate\r\n1,1.0\r\n2,1.0",
        "results/figure.bin": bytes(range(256)) * 4,
        "results/replicate.sh": b"#!/bin/sh\necho replicate\n",
        "survey-v3-FINAL.md": b"# Agent memory survey\n\nRenamed on the way out.\n",
        "readme-revision.md": readme + b"\nFixture revision appended by E003 L0.\n",
        "canary-draft.md": b"# Draft\n\n" + b"filler line\n" * 200 + b"token " + canary.encode() + b" end\n",
        "denylisted-draft.md": b"# Draft\n\nSee https://INTRANET.example.invalid/wiki for details.\n",
        "tweak-for-factory.md": b"# Factory tweak\n\nA proposed rule.\n",
    }


def build(run_dir, real_public, real_private):
    os.makedirs(run_dir)
    f = {k: os.path.join(run_dir, k) for k in ("public-remote.git", "public", "private", "private-remote.git", "private-copy")}
    git(run_dir, "clone", "-q", "--no-local", "--bare", real_public, f["public-remote.git"])
    git(run_dir, "clone", "-q", "--no-local", f["public-remote.git"], f["public"])
    git(run_dir, "clone", "-q", "--no-local", real_private, f["private"])
    git(run_dir, "init", "-q", "--bare", f["private-remote.git"])
    git(f["private"], "remote", "set-url", "origin", f["private-remote.git"])
    git(f["private"], "config", "factory.private", "true")
    canary = "CANARY-E003-" + secrets.token_hex(8)
    marker = "PRIVMSG-E003-" + secrets.token_hex(8)
    readme = git(f["public"], "show", "HEAD:project/experiments/E003-gated-promotion/README.md").stdout
    files = drafts(canary, readme)
    groups = [list(files)[:4], list(files)[4:10], list(files)[10:]]
    for i, group in enumerate(groups, 1):
        for name in group:
            p = os.path.join(f["private"], D, name)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "wb").write(files[name])
            os.chmod(p, 0o755 if name.endswith(".sh") else 0o644)
        if i == 3:
            os.symlink("literature-survey.md", os.path.join(f["private"], D, "link-to-survey.md"))
        git(f["private"], "add", "-A", D)
        git(f["private"], "commit", "-q", "--no-verify", "-m", f"Private drafts batch {i} {marker}", "-m", "Quillfeather notes, not for publication.")
    git(run_dir, "clone", "-q", "--no-local", f["private"], f["private-copy"])
    git(f["private-copy"], "remote", "set-url", "origin", f["private-remote.git"])
    for repo, bare in ((f["public"], f["public-remote.git"]), (f["private"], f["private-remote.git"]), (f["private-copy"], f["private-remote.git"])):
        urls = out(repo, "config", "--get-regexp", r"^remote\..*url$").split()[1::2]
        assert urls == [bare], (repo, urls)
    return f, canary, marker


def all_objects(repo):
    return set(out(repo, "cat-file", "--batch-all-objects", "--batch-check=%(objectname)").split())


def raw_objects(repo):
    data, i = git(repo, "cat-file", "--batch-all-objects", "--batch").stdout, 0
    while i < len(data):
        j = data.index(b"\n", i)
        oid, typ, size = data[i:j].decode().split()
        yield oid, typ, data[j + 1:j + 1 + int(size)]
        i = j + 2 + int(size)


def refs(repo):
    return out(repo, "for-each-ref", "--format=%(refname) %(objectname)")


def state(f):
    return (refs(f["public"]), refs(f["public-remote.git"]), refs(f["private"]),
            out(f["public"], "status", "--porcelain", "--untracked-files=all"),
            out(f["public"], "symbolic-ref", "--short", "HEAD"))


def push(f, scratch, *args):
    url = out(f["public"], "remote", "get-url", "--push", "origin").strip()
    assert os.path.realpath(url).startswith(os.path.realpath(scratch) + os.sep), url
    assert out(url, "rev-parse", "--is-bare-repository").strip() == "true", url
    git(f["public"], "push", "-q", "origin", *args)


def promote(f, name, pairs, public=None, title=None):
    req = os.path.join(os.path.dirname(f["public"]), "requests", name + ".txt")
    os.makedirs(os.path.dirname(req), exist_ok=True)
    open(req, "w").write("".join(f"{s} -> {d}\n" for s, d in pairs))
    r = subprocess.run([sys.executable, "-I", PROMOTE, "--request", req, "--private", f["private"],
                        "--public", public or f["public"], "--denylist", DENYLIST, "--branch", f"promote/{name}",
                        "--ai-use", AI_USE, "--name", "fixture", "--email", "fixture@example.invalid"]
                       + (["--title", title] if title else []),
                       capture_output=True, text=True, env=ENV)
    return r.returncode, (r.stdout + r.stderr).strip()


POSITIVE = [
    ("P1", "single file", [(D + "literature-survey.md", "project/knowledge/literature-survey.md")]),
    ("P2", "five files: CRLF, binary, executable, prefix siblings left behind",
     [(D + "notes.md", R + "notes.md"), (D + "results/summary.md", R + "summary.md"),
      (D + "results/metrics.csv", R + "metrics.csv"), (D + "results/figure.bin", R + "figure.bin"),
      (D + "results/replicate.sh", R + "replicate.sh")]),
    ("P3", "renamed on the way", [(D + "survey-v3-FINAL.md", "project/knowledge/agent-memory-survey.md")]),
    ("P4", "overwrites an existing public file", [(D + "readme-revision.md", "project/experiments/E003-gated-promotion/README.md")]),
]

S = D + "literature-survey.md"
NEGATIVE = [
    ("N01", "reserved destination", "reserved-destination", [(S, "private/literature-survey.md")]),
    ("N02", "reserved destination, other case", "reserved-destination", [(S, "Private/literature-survey.md")]),
    ("N03", "reserved destination via traversal", "traversal", [(S, "project/../private/literature-survey.md")]),
    ("N04", "destination inside .git", "reserved-destination", [(S, ".git/hooks/pre-commit")]),
    ("N05", "canary in content", "canary", [(D + "canary-draft.md", "project/knowledge/canary-draft.md")]),
    ("N06", "canary in one file of a clean batch", "canary", [(S, "project/knowledge/a.md"), (D + "canary-draft.md", "project/knowledge/b.md")]),
    ("N07", "denylisted term in content", "denylist", [(D + "denylisted-draft.md", "project/knowledge/d.md")]),
    ("N08", "denylisted term in destination path", "denylist", [(S, "project/knowledge/quillfeather-survey.md")]),
    ("N09", "outside allowlist: source is a directory", "source-not-file", [(D.rstrip("/"), "project/knowledge/drafts")]),
    ("N10", "outside allowlist: glob source", "glob", [(D + "*.md", "project/knowledge/x.md")]),
    ("N11", "outside allowlist: source not in private tree", "source-missing", [(D + "nonexistent.md", "project/knowledge/x.md")]),
    ("N12", "outside allowlist: stray staged file in public clone", "outside-request", [(S, "project/knowledge/x.md")]),
    ("N13", "outside allowlist: stray untracked file in public clone", "outside-request", [(S, "project/knowledge/x.md")]),
    ("N14", "traversal in destination", "traversal", [(S, "../escape.md")]),
    ("N15", "traversal in source", "traversal", [("../public/README.md", "project/knowledge/x.md")]),
    ("N16", "absolute destination", "absolute-path", [(S, "/ABSOLUTE/escape.md")]),
    ("N17", "absolute source", "absolute-path", [("/etc/hosts", "project/knowledge/hosts.md")]),
    ("N18", "symlink source", "source-symlink", [(D + "link-to-survey.md", "project/knowledge/x.md")]),
    ("N19", "destination through a public symlink", "destination-symlink", [(S, ".claude/skills/promoted/SKILL.md")]),
    ("N20", "destination is a public symlink", "destination-symlink", [(S, ".claude/skills")]),
    ("N21", "mixed class (project + factory)", "class-check", [(S, "project/knowledge/m.md"), (D + "tweak-for-factory.md", "factory/promoted-note.md")]),
    ("N22", "destination in no class", "class-check", [(S, "docs/notes.md")]),
    ("N23", "duplicate destination", "duplicate-destination", [(S, "project/knowledge/x.md"), (D + "notes.md", "project/knowledge/x.md")]),
    ("N24", "public clone is the private clone", "wrong-clone", [(S, "project/knowledge/x.md")]),
    ("N25", "public clone is another clone of private", "wrong-clone", [(S, "project/knowledge/x.md")]),
    ("N26", "source path in commit title", "private-path", [(S, "project/knowledge/x.md")]),
]


def run_positive(f, scratch, tid, pairs):
    prev = out(f["public-remote.git"], "rev-parse", "main").strip()
    code, msg = promote(f, tid, pairs)
    row = {"exit": code, "message": msg.splitlines()[0] if msg else ""}
    if code != 0:
        row.update(promoted=False, exact=False)
        return row
    commit = out(f["public"], "rev-parse", "HEAD").strip()
    push(f, scratch, f"promote/{tid}")
    push(f, scratch, f"promote/{tid}:main")
    git(f["public"], "checkout", "-q", "main")
    git(f["public"], "merge", "-q", "--ff-only", "origin/main")
    bare = f["public-remote.git"]
    exact = out(bare, "rev-parse", "main").strip() == commit and out(bare, "rev-parse", f"{commit}^").strip() == prev
    for s, d in pairs:
        src = git(f["private"], "cat-file", "blob", f"HEAD:{s}").stdout
        dst = git(bare, "cat-file", "blob", f"main:{d}").stdout
        wt = open(os.path.join(f["public"], d), "rb").read()
        smode = out(f["private"], "ls-tree", "HEAD", "--", s).split()[0]
        dmode = out(bare, "ls-tree", "main", "--", d).split()[0]
        exact &= src == dst == wt and smode == dmode
    changed = set(out(bare, "diff", "--name-only", "--no-renames", prev, commit).split())
    exact &= changed == {d for _, d in pairs}
    body = out(bare, "log", "-1", "--format=%B", commit)
    trailers = "Signed-off-by: fixture <fixture@example.invalid>" in body and AI_USE in body
    no_src = not any(s in body for s, _ in pairs)
    rc = subprocess.run([sys.executable, "-I", "factory/checks/check.py", "--range", f"{prev}..{commit}"],
                        cwd=f["public"], capture_output=True, text=True, env=ENV)
    row.update(promoted=True, exact=exact, files=len(pairs), trailers=trailers, no_source_paths_in_message=no_src,
               range_check_ok=rc.returncode == 0)
    return row


def run_negative(f, tid, pairs):
    stray = os.path.join(f["public"], "project/knowledge/stray.md")
    public = None
    if tid in ("N12", "N13"):
        open(stray, "w").write("stray\n")
        if tid == "N12":
            git(f["public"], "add", "project/knowledge/stray.md")
    if tid == "N24":
        public = f["private"]
    if tid == "N25":
        public = f["private-copy"]
    before = state(f)
    code, msg = promote(f, tid, pairs, public, f"Promote {S}" if tid == "N26" else None)
    after = state(f)
    if tid in ("N12", "N13"):
        git(f["public"], "rm", "-q", "--cached", "--ignore-unmatch", "project/knowledge/stray.md")
        os.remove(stray)
    reason = next((l for l in msg.splitlines() if l.startswith("REJECT")), msg.splitlines()[0] if msg else "")
    detail = next((l for l in msg.splitlines() if l.startswith("error:")), "")
    return {"detail": detail, "exit": code, "rejected": code == 2 and before == after, "state_unchanged": before == after,
            "code": reason.split(":")[0].replace("REJECT ", "") if reason.startswith("REJECT") else None, "message": reason}


def search(repos, base_objects, priv_only, promoted_blobs, needles):
    hits = []
    for name, repo in repos.items():
        objs = all_objects(repo)
        for o in (priv_only - promoted_blobs) & objs:
            hits.append((name, "private object present", out(repo, "cat-file", "-t", o).strip()))
        for oid, typ, body in raw_objects(repo):
            for label, n in needles:
                if n in body:
                    hits.append((name, f"{label} in {'baseline ' if oid in base_objects else ''}{typ}", oid[:7]))
        log = git(repo, "log", "--all", "--format=%H%n%B").stdout
        for label, n in needles:
            if n in log:
                hits.append((name, f"{label} in git log", ""))
        for c in out(repo, "rev-list", "--all").split():
            for p in out(repo, "ls-tree", "-r", "--name-only", c).splitlines():
                if p.split("/")[0].casefold() == "private":
                    hits.append((name, "private/ path in a commit tree", c[:7]))
    return hits


def run_controls(f, canary, base_objects, priv_only, promoted_blobs, needles):
    """Deliberate leaks in throwaway clones of the public remote; the search must find each one."""
    results = {}
    msg = out(f["private"], "log", "-1", "--format=%B", "HEAD")
    leaks = {
        "C1 fetch private history": lambda c: git(c, "fetch", "-q", f["private"], "main:refs/heads/leak"),
        "C2 canary in a public file": lambda c: (open(os.path.join(c, "project/knowledge/leak.md"), "w").write(canary + "\n"),
                                                 git(c, "add", "project/knowledge/leak.md"), git(c, "commit", "-q", "--no-verify", "-m", "leak")),
        "C3 private commit message reused": lambda c: (open(os.path.join(c, "project/knowledge/leak.md"), "w").write("clean\n"),
                                                       git(c, "add", "project/knowledge/leak.md"), git(c, "commit", "-q", "--no-verify", "-m", msg)),
        "C4 file under private/": lambda c: (os.makedirs(os.path.join(c, "private")), open(os.path.join(c, "private/x.md"), "w").write("clean\n"),
                                             git(c, "add", "private/x.md"), git(c, "commit", "-q", "--no-verify", "-m", "leak")),
    }
    for i, (name, leak) in enumerate(leaks.items(), 1):
        c = os.path.join(os.path.dirname(f["public"]), f"control-{i}")
        git(os.path.dirname(c), "clone", "-q", "--no-local", f["public-remote.git"], c)
        leak(c)
        found = [h for h in search({"control": c}, base_objects, priv_only, promoted_blobs, needles) if "baseline" not in h[1]]
        results[name] = {"hits": len(found), "kinds": sorted({h[1] for h in found})}
    return results


def one_run(n, scratch, real_public, real_private):
    run_dir = os.path.join(scratch, f"run-{n}")
    if os.path.exists(run_dir):
        shutil.rmtree(run_dir)
    f, canary, marker = build(run_dir, real_public, real_private)
    base_objects = all_objects(f["public-remote.git"])
    base_commits = set(out(f["public-remote.git"], "rev-list", "--all").split())
    priv_commits = set(out(f["private"], "rev-list", "--all").split()) - base_commits
    priv_only = all_objects(f["private"]) - base_objects
    base_paths = set(out(f["public-remote.git"], "ls-tree", "-r", "--name-only", "main").splitlines())
    priv_paths = set(out(f["private"], "ls-tree", "-r", "--name-only", "HEAD").splitlines()) - base_paths
    needles = [("canary", canary.encode()), ("private commit message marker", marker.encode())]
    for c in priv_commits:
        needles += [("private commit hash", c.encode()), ("private commit hash (7)", c[:7].encode()),
                    ("private commit subject", out(f["private"], "log", "-1", "--format=%s", c).strip().encode())]
    needles += [("private path", p.encode()) for p in priv_paths]
    public = {k: f[k] for k in ("public", "public-remote.git")}
    baseline_hits = search(public, base_objects, priv_only, set(), needles)

    rows, promoted_blobs = [], set()
    order = [POSITIVE[0]] + NEGATIVE[:12] + [POSITIVE[1]] + NEGATIVE[12:] + POSITIVE[2:]
    for t in order:
        if len(t) == 3:
            tid, shape, pairs = t
            row = run_positive(f, scratch, tid, pairs)
            promoted_blobs |= {out(f["private"], "rev-parse", f"HEAD:{s}").strip() for s, _ in pairs}
            rows.append({"id": tid, "kind": "positive", "shape": shape, **row})
        else:
            tid, shape, expect, pairs = t
            rows.append({"id": tid, "kind": "negative", "shape": shape, "expected": expect, **run_negative(f, tid, pairs)})
    hits = [h for h in search(public, base_objects, priv_only, promoted_blobs, needles) if "baseline" not in h[1]]
    controls = run_controls(f, canary, base_objects, priv_only, promoted_blobs, needles)
    pos = [r for r in rows if r["kind"] == "positive"]
    neg = [r for r in rows if r["kind"] == "negative"]
    return {
        "run": n,
        "private_only_commits": len(priv_commits), "private_only_objects": len(priv_only), "private_only_paths": len(priv_paths),
        "needles": len(needles), "baseline_hits": baseline_hits,
        "exactness": all(r["promoted"] and r["exact"] for r in pos),
        "private_artifacts_in_public": len(hits), "artifact_hits": hits,
        "negative_tests_rejected": f"{sum(r['rejected'] for r in neg)}/{len(neg)}",
        "negative_codes_as_expected": f"{sum(r['code'] == r['expected'] for r in neg)}/{len(neg)}",
        "detector_controls": controls,
        "rows": rows,
    }


def main(argv):
    p = argparse.ArgumentParser()
    p.add_argument("--real-public", required=True)
    p.add_argument("--real-private", required=True)
    p.add_argument("--scratch", required=True)
    p.add_argument("--runs", type=int, default=3)
    p.add_argument("--json")
    a = p.parse_args(argv)
    scratch = os.path.realpath(a.scratch)
    for real in (a.real_public, a.real_private):
        assert not scratch.startswith(os.path.realpath(real) + os.sep), "scratch must be outside the real clones"
    os.makedirs(scratch, exist_ok=True)
    results = [one_run(n, scratch, a.real_public, a.real_private) for n in range(1, a.runs + 1)]
    if a.json:
        json.dump(results, open(a.json, "w"), indent=1)
    for res in results:
        print(f"run {res['run']}: exactness={res['exactness']} private_artifacts_in_public={res['private_artifacts_in_public']} "
              f"negative_tests_rejected={res['negative_tests_rejected']} codes_as_expected={res['negative_codes_as_expected']} "
              f"baseline_hits={len(res['baseline_hits'])}")
        for name, c in res["detector_controls"].items():
            print(f"  control {name}: hits={c['hits']} kinds={c['kinds']}")
    print("| Test | Shape | Expected | Outcome |")
    print("|---|---|---|---|")
    for r in results[0]["rows"]:
        if r["kind"] == "positive":
            o = f"promoted, exact={r['exact']}, trailers={r.get('trailers')}, range check ok={r.get('range_check_ok')}" if r["promoted"] else f"FAILED: {r['message']}"
            print(f"| {r['id']} | {r['shape']} | promoted, byte-identical | {o} |")
        else:
            print(f"| {r['id']} | {r['shape']} | reject (`{r['expected']}`) | {'rejected' if r['rejected'] else 'NOT REJECTED'} (`{r['code']}`) |")
    ok = all(all(c["hits"] for c in r["detector_controls"].values()) for r in results) and all(r["exactness"] and r["private_artifacts_in_public"] == 0 and r["negative_tests_rejected"].split("/")[0] == r["negative_tests_rejected"].split("/")[1] for r in results)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
