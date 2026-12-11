#!/usr/bin/env python3
"""E002 at L0: a public repository and its private downstream mirror, as local fixtures.

  python3 -I run_l0.py --seed-repo PUBLIC_CLONE --work NEW_DIR --summary OUT.json [--cycles 10] [--seed 1]

The seed repository is only read (git archive HEAD). Every repository the runner writes to,
bare or not, is created inside --work, which must not exist yet. Git runs with no global or
system config and only the file protocol. The summary holds no canary values and no paths.
"""
import argparse
import datetime
import importlib.util
import io
import json
import os
import platform
import random
import secrets
import statistics
import subprocess
import sys
import tarfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("scan_history", os.path.join(HERE, "scan_history.py"))
scan_history = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(scan_history)

DISABLED = "DISABLED-promotion-only-see-docs-publication-policy"
ENV = dict(scan_history.ENV, GIT_TERMINAL_PROMPT="0", GIT_EDITOR="true", GIT_MERGE_AUTOEDIT="no")
IDENT = ["-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid",
         "-c", "init.defaultBranch=main", "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null"]
KEEP = {"README.md", ".gitignore", "factory/classes.yaml", "LICENSE", "NOTICE"}


def git(cwd, *args, check=True):
    r = subprocess.run(["git", *IDENT, *args], cwd=cwd, env=ENV, capture_output=True, text=True)
    if check and r.returncode:
        raise RuntimeError(f"git {' '.join(args)} failed in {cwd}:\n{r.stdout}{r.stderr}")
    return r


def out(cwd, *args):
    return git(cwd, *args).stdout.strip()


def rd(repo, path):
    with open(os.path.join(repo, path), encoding="utf-8") as f:
        return f.read().splitlines(keepends=True)


def wr(repo, path, lines):
    full = os.path.join(repo, path)
    os.makedirs(os.path.dirname(full) or ".", exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write("".join(lines))


def commit(repo, msg):
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", msg)


def regular_files(repo):
    files = []
    for line in out(repo, "ls-files", "-s").splitlines():
        meta, path = line.split("\t", 1)
        if meta.startswith("100644") and not path.startswith("private/"):
            files.append(path)
    return files


class Fixture:
    def __init__(self, work, rng):
        self.work, self.rng, self.canaries = work, rng, []
        self.pub_bare, self.pub = os.path.join(work, "public.git"), os.path.join(work, "public")
        self.priv_bare, self.priv = os.path.join(work, "private.git"), os.path.join(work, "private")
        self.used = set()

    def canary(self):
        c = f"CANARY-E002-{secrets.token_hex(8)}"
        self.canaries.append(c)
        return c

    def setup_public(self, seed_repo):
        tar = subprocess.run(["git", "-C", seed_repo, "archive", "--format=tar", "HEAD"], env=ENV,
                             capture_output=True, check=True).stdout
        git(self.work, "init", "-q", "--bare", "-b", "main", self.pub_bare)
        git(self.work, "clone", "-q", self.pub_bare, self.pub)
        with tarfile.open(fileobj=io.BytesIO(tar)) as t:
            t.extractall(self.pub, filter="data")
        commit(self.pub, "Seed: copy of the public tree")
        git(self.pub, "push", "-q", "-u", "origin", "main")
        return len(regular_files(self.pub))

    def mirror_clone(self, path, bare, init_cmd):
        git(self.work, "init", "-q", "--bare", "-b", "main", bare)
        git(self.work, "clone", "-q", bare, path)
        git(path, "remote", "add", "upstream", self.pub_bare)
        git(path, "remote", "set-url", "--push", "upstream", DISABLED)
        git(path, "config", "factory.private", "true")
        git(path, "fetch", "-q", "upstream")
        git(path, *init_cmd)

    def setup_private(self):
        self.mirror_clone(self.priv, self.priv_bare, ["checkout", "-q", "-B", "main", "upstream/main"])
        wr(self.priv, "private/README.md", ["# Private root\n", f"Fixture marker {self.canary()}\n"])
        wr(self.priv, "private/feedback/2026-12-10-1200-bootstrap.md", [f"2026-12-10 | gap | bootstrap {self.canary()} | none | open\n"])
        commit(self.priv, "Private root")
        git(self.priv, "push", "-q", "-u", "origin", "main")

    def pick(self, files, min_lines=0):
        pool = [f for f in files if f not in KEEP and f not in self.used and len(rd(self.pub, f)) >= min_lines]
        f = self.rng.choice(sorted(pool))
        self.used.add(f)
        return f

    def insert_line(self, repo, path, text):
        lines = rd(repo, path)
        lines.insert(self.rng.randint(0, len(lines)), text + "\n")
        wr(repo, path, lines)

    def public_op(self, op, i, k):
        p, files = self.pub, regular_files(self.pub)
        tag = f"cycle {i} op {k}"
        if op == "edit-readme":
            self.insert_line(p, "README.md", f"Public README note, {tag}.")
        elif op == "edit-gitignore":
            wr(p, ".gitignore", rd(p, ".gitignore") + [f"# {tag}\n", f"*.cycle{i}-tmp\n"])
        elif op == "edit-classes":
            lines = rd(p, "factory/classes.yaml")
            at = next(n for n, l in enumerate(lines) if l.strip() == '- "project/**"') + 1
            lines.insert(at, f'      - "notes-{i}/**"\n')
            wr(p, "factory/classes.yaml", lines)
        elif op == "add-file":
            wr(p, f"project/notes/cycle-{i:02d}-{k}.md", [f"# Note {tag}\n", "\n", "Synthetic public content.\n"])
        elif op == "delete-file":
            os.remove(os.path.join(p, self.pick(files)))
        elif op == "rename-file":
            src = self.pick(files)
            base, ext = os.path.splitext(src)
            dst = f"{base}-r{i}{ext}"
            git(p, "mv", src, dst)
            self.used.add(dst)
            if k % 2:
                self.insert_line(p, dst, f"Edited while renamed, {tag}.")
        elif op == "edit-shared":
            self.insert_line(p, self.pick([f for f in files if f.endswith((".md", ".yaml", ".py"))]), f"Public edit, {tag}.")
        return op

    def public_changes(self, i):
        ops = ["edit-shared", "add-file"]
        ops += ["edit-readme", "delete-file"] if i % 2 else ["edit-gitignore", "rename-file"]
        if i % 3 == 0:
            ops.append("edit-classes")
        if i % 4 == 0:
            ops.append("edit-shared")
        self.rng.shuffle(ops)
        cut = self.rng.randint(1, len(ops) - 1) if self.rng.random() < 0.6 else len(ops)
        prs = [ops[:cut], ops[cut:]] if cut < len(ops) else [ops]
        commits = 0
        for n, pr in enumerate(prs):
            branch = f"pr-{i}-{n}"
            git(self.pub, "checkout", "-q", "-b", branch, "main")
            for k, op in enumerate(pr):
                self.public_op(op, i, k)
                commit(self.pub, f"Cycle {i}: {op}")
                commits += 1
            git(self.pub, "checkout", "-q", "main")
            git(self.pub, "merge", "-q", "--no-ff", "-m", f"Merge pull request {branch}", branch)
            git(self.pub, "branch", "-q", "-d", branch)
            commits += 1
        git(self.pub, "push", "-q", "origin", "main")
        return ops, commits

    def private_changes(self, i):
        p, ops, commits = self.priv, [], 0
        wr(p, f"private/runs/cycle-{i:02d}/notes.md", [f"# Run {i}\n", f"marker {self.canary()}\n"])
        ops.append("add-run")
        lines = rd(p, "private/README.md") + [f"Cycle {i} {self.canary()}\n"]
        wr(p, "private/README.md", lines)
        ops.append("edit-private-readme")
        commit(p, f"Private cycle {i}: runs")
        commits += 1
        wr(p, f"private/feedback/2026-12-11-{1000 + i}-cycle.md", [f"2026-12-11 | friction | cycle {i} {self.canary()} | none | open\n"])
        ops.append("add-feedback")
        runs = sorted(d for d in os.listdir(os.path.join(p, "private/runs")) if d.startswith("cycle-") and d != f"cycle-{i:02d}")
        if i % 3 == 0 and runs:
            d = runs.pop()
            git(p, "mv", f"private/runs/{d}", f"private/runs/archived-{d[6:]}")
            ops.append("rename-private")
        if i % 4 == 0 and runs:
            git(p, "rm", "-q", "-r", f"private/runs/{runs[0]}")
            ops.append("delete-private")
        commit(p, f"Private cycle {i}: feedback")
        commits += 1
        return ops, commits


def sync(repo):
    pre_private = out(repo, "rev-parse", "HEAD:private")
    t0 = time.monotonic()
    f = git(repo, "fetch", "-q", "upstream", check=False)
    m = git(repo, "merge", "upstream/main", check=False)
    seconds = time.monotonic() - t0
    conflicted = out(repo, "diff", "--name-only", "--diff-filter=U").splitlines()
    manual = []
    if f.returncode:
        manual.append("fetch failed")
    if m.returncode and conflicted:
        manual += [f"resolve {c}" for c in conflicted] + ["commit merge"]
    elif m.returncode:
        manual.append("merge refused: " + (m.stderr.strip().splitlines() or ["?"])[0])
    return {
        "merge_exit": m.returncode,
        "conflicts": len(conflicted),
        "conflicted_files": conflicted,
        "manual_steps": len(manual),
        "manual_step_list": manual,
        "sync_seconds": round(seconds, 3),
        "pre_private_tree": pre_private,
    }


def post_sync_checks(repo, pre_private):
    outside = [p for p in out(repo, "diff", "--name-only", "upstream/main", "HEAD").splitlines() if not p.startswith("private/")]
    parents = len(out(repo, "rev-list", "--parents", "-n", "1", "HEAD").split()) - 1
    return {
        "tree_clean": out(repo, "status", "--porcelain") == "",
        "outside_private_equals_upstream": not outside,
        "private_tree_preserved": out(repo, "rev-parse", "HEAD:private") == pre_private,
        "merge_commit_parents": parents,
    }


def blocked_push(repo):
    r = git(repo, "push", "upstream", "main", check=False)
    return {"blocked": r.returncode != 0, "error": (r.stderr.strip().splitlines() or [""])[0][:160]}


def run_cycles(fx, n):
    rows = []
    for i in range(1, n + 1):
        before = len(fx.canaries)
        pv_ops, pv_commits = fx.private_changes(i)
        pb_ops, pb_commits = fx.public_changes(i)
        t0 = time.monotonic()
        s = sync(fx.priv)
        if s["conflicts"]:
            for c in s["conflicted_files"]:
                git(fx.priv, "checkout", "--theirs", "--", c, check=False)
            git(fx.priv, "add", "-A")
            git(fx.priv, "commit", "-q", "--no-edit")
        checks = post_sync_checks(fx.priv, s.pop("pre_private_tree"))
        t1 = time.monotonic()
        push = git(fx.priv, "push", "-q", "origin", "main", check=False)
        push_seconds = time.monotonic() - t1
        pub_scan = scan_history.scan(fx.pub_bare, fx.canaries)
        pos = scan_history.scan(fx.priv_bare, fx.canaries)
        rows.append({
            "cycle": i,
            "public_ops": pb_ops, "public_commits": pb_commits,
            "private_ops": pv_ops, "private_commits": pv_commits,
            "canaries_added": len(fx.canaries) - before,
            **s, **checks,
            "push_ok": push.returncode == 0,
            "push_seconds": round(push_seconds, 3),
            "cycle_seconds": round(time.monotonic() - t0, 3),
            "upstream_push": blocked_push(fx.priv),
            "public_scan": {k: pub_scan[k] for k in ("objects_scanned", "reachable_commits", "reserved_log_commits",
                                                     "reserved_root_commits", "contamination")}
                           | {"reserved_paths": len(pub_scan["reserved_paths"]), "canary_objects": len(pub_scan["canary_objects"]),
                              "exact_canaries_found": pub_scan["exact_canaries_found"]},
            "private_positive_control": {"canaries_given": pos["exact_canaries_given"], "canaries_found": pos["exact_canaries_found"],
                                         "reserved_paths": len(pos["reserved_paths"]), "reserved_log_commits": pos["reserved_log_commits"]},
        })
        print(f"cycle {i}: conflicts={s['conflicts']} manual={s['manual_steps']} sync={s['sync_seconds']}s "
              f"public_contamination={pub_scan['contamination']}", file=sys.stderr)
    return rows


def negative_control(fx):
    nc = os.path.join(fx.work, "private-nc")
    git(fx.work, "clone", "-q", fx.priv_bare, nc)
    git(nc, "remote", "add", "upstream", fx.pub_bare)
    git(nc, "remote", "set-url", "--push", "upstream", DISABLED)
    files = regular_files(fx.pub)
    t = {k: fx.pick(files, min_lines=12) for k in ("modify-delete", "rename-edit", "far-apart", "rename-only", "untouched")}
    other = fx.pick(files)

    def first_line(path, text):
        def f(repo):
            lines = rd(repo, path)
            lines[0] = text + "\n"
            wr(repo, path, lines)
        return f

    def append(path, text):
        return lambda repo: wr(repo, path, rd(repo, path) + [text + "\n"])

    def rename(path, edit):
        def f(repo):
            base, ext = os.path.splitext(path)
            dst = f"{base}-moved{ext}"
            git(repo, "mv", path, dst)
            if edit:
                first_line(dst, "Public edit after rename.")(repo)
        return f

    cases = [
        ("same-line README.md", True, first_line("README.md", "# Private title"), first_line("README.md", "# Public title")),
        ("both append to .gitignore", True, append(".gitignore", "private-scratch/"), append(".gitignore", "*.nc-public")),
        ("same line of factory/classes.yaml", True,
         lambda r: wr(r, "factory/classes.yaml", [l.replace("unmatched: reject", "unmatched: warn") for l in rd(r, "factory/classes.yaml")]),
         lambda r: wr(r, "factory/classes.yaml", [l.replace("unmatched: reject", "unmatched: reject  # reviewed") for l in rd(r, "factory/classes.yaml")])),
        ("private edits, public deletes", True, first_line(t["modify-delete"], "Private edit."),
         lambda r: os.remove(os.path.join(r, t["modify-delete"]))),
        ("private edits, public renames and edits the same line", True, first_line(t["rename-edit"], "Private edit."), rename(t["rename-edit"], True)),
        ("same file, far-apart lines", False, first_line(t["far-apart"], "Private edit."), append(t["far-apart"], "Public edit at the end.")),
        ("private edits, public renames only", False, first_line(t["rename-only"], "Private edit."), rename(t["rename-only"], False)),
        ("private edits a file public does not touch", False, first_line(t["untouched"], "Private edit."), append(other, "Public edit elsewhere.")),
    ]
    results = []
    for name, overlapping, private_edit, public_edit in cases:
        git(nc, "fetch", "-q", "upstream")
        git(nc, "merge", "-q", "upstream/main")
        base = out(nc, "rev-parse", "HEAD")
        private_edit(nc)
        commit(nc, f"NC private: {name}")
        public_edit(fx.pub)
        commit(fx.pub, f"NC public: {name}")
        git(fx.pub, "push", "-q", "origin", "main")
        git(nc, "fetch", "-q", "upstream")
        m = git(nc, "merge", "upstream/main", check=False)
        conflicted = out(nc, "diff", "--name-only", "--diff-filter=U").splitlines()
        drift = [p for p in out(nc, "diff", "--name-only", "upstream/main", "HEAD").splitlines() if not p.startswith("private/")]
        results.append({"case": name, "overlapping": overlapping, "merge_exit": m.returncode, "conflicts": len(conflicted),
                        "silent_drift_paths": 0 if conflicted else len(drift)})
        if m.returncode:
            git(nc, "merge", "--abort", check=False)
        git(nc, "reset", "-q", "--hard", base)
    return results


def probe_gitignore_shadowing(fx):
    nc = os.path.join(fx.work, "private-nc")
    git(nc, "fetch", "-q", "upstream")
    git(nc, "merge", "-q", "upstream/main")
    base = out(nc, "rev-parse", "HEAD")
    wr(fx.pub, ".gitignore", rd(fx.pub, ".gitignore") + ["*.log\n"])
    commit(fx.pub, "Ignore log files")
    git(fx.pub, "push", "-q", "origin", "main")
    s = sync(nc)
    wr(nc, "private/runs/probe/run.log", ["raw run output\n"])
    wr(nc, "private/runs/probe/notes.md", ["notes\n"])
    a = git(nc, "add", "private/", check=False)
    tracked = out(nc, "ls-files", "private/runs/probe").splitlines()
    git(nc, "reset", "-q", "--hard", base)
    return {"sync_conflicts": s["conflicts"], "add_exit": a.returncode, "add_message": bool(a.stderr.strip()),
            "log_file_tracked": "private/runs/probe/run.log" in tracked, "notes_tracked": "private/runs/probe/notes.md" in tracked}


def probe_init_equivalence(fx):
    res = {}
    for name, cmd in (("checkout-B", ["checkout", "-q", "-B", "main", "upstream/main"]), ("merge", ["merge", "-q", "upstream/main"])):
        path = os.path.join(fx.work, f"init-{name}")
        fx.mirror_clone(path, path + ".git", cmd)
        cfg = git(path, "config", "--get-regexp", r"^branch\.main\.", check=False).stdout.strip().splitlines()
        res[name] = {"head": out(path, "rev-parse", "HEAD"), "branch": out(path, "symbolic-ref", "--short", "HEAD"),
                     "index": out(path, "write-tree"), "clean": out(path, "status", "--porcelain") == "",
                     "tracking": cfg, "reflog": out(path, "reflog", "-1", "--format=%gs")}
    same = {k: res["checkout-B"][k] == res["merge"][k] for k in ("head", "branch", "index", "clean", "tracking")}
    upstream = out(fx.pub, "rev-parse", "origin/main")
    return {"same": same, "detail": {k: {"tracking": v["tracking"], "reflog": v["reflog"], "clean": v["clean"]} for k, v in res.items()},
            "head_is_upstream_at_init": all(v["head"] == upstream for v in res.values())}


def summarize(rows, key):
    vals = [r[key] for r in rows]
    return {"n": len(vals), "total": round(sum(vals), 3), "mean": round(statistics.mean(vals), 3),
            "median": round(statistics.median(vals), 3), "min": min(vals), "max": max(vals)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed-repo", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--summary", required=True)
    ap.add_argument("--cycles", type=int, default=10)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    work = os.path.abspath(a.work)
    if os.path.exists(work):
        sys.exit(f"{work} exists; pass a new directory")
    os.makedirs(work)
    seed_repo = os.path.abspath(a.seed_repo)
    fx = Fixture(work, random.Random(a.seed))
    seed_files = fx.setup_public(seed_repo)
    probes = {"init_equivalence": probe_init_equivalence(fx)}
    fx.setup_private()
    rows = run_cycles(fx, a.cycles)
    nc = negative_control(fx)
    probes["gitignore_shadowing"] = probe_gitignore_shadowing(fx)
    final_public = scan_history.scan(fx.pub_bare, fx.canaries)
    final_private = scan_history.scan(fx.priv_bare, fx.canaries)
    contamination = max([r["public_scan"]["contamination"] for r in rows] + [final_public["contamination"]])
    primary = [c for c in nc if c["overlapping"]]
    criteria = {
        "cycles_ge_10": len(rows) >= 10,
        "conflicts_per_sync_all_zero": all(r["conflicts"] == 0 for r in rows),
        "public_contamination_zero": contamination == 0,
        "negative_control_conflicts": bool(primary) and all(c["conflicts"] > 0 for c in primary),
    }
    summary = {
        "experiment": "E002", "level": "L0", "date": datetime.date.today().isoformat(), "rng_seed": a.seed,
        "environment": {"os": f"{platform.system()} {platform.release()} {platform.machine()}",
                        "git": out(work, "--version"), "python": platform.python_version()},
        "seed_tree": {"commit": subprocess.run(["git", "-C", seed_repo, "rev-parse", "--short", "HEAD"], env=ENV,
                                               capture_output=True, text=True).stdout.strip(),
                      "factory_commit": subprocess.run(["git", "-C", seed_repo, "log", "-1", "--format=%h", "--", "factory/"],
                                                       env=ENV, capture_output=True, text=True).stdout.strip(),
                      "regular_files": seed_files},
        "cycles": rows,
        "metrics": {
            "conflicts_per_sync": summarize(rows, "conflicts"),
            "manual_steps_per_sync": summarize(rows, "manual_steps"),
            "public_contamination": contamination,
            "sync_seconds": summarize(rows, "sync_seconds"),
            "cycle_seconds": summarize(rows, "cycle_seconds"),
        },
        "negative_control": nc,
        "probes": probes,
        "final_scans": {
            "public": {k: final_public[k] for k in ("objects_scanned", "reachable_commits", "reserved_log_commits", "reserved_root_commits",
                                                    "exact_canaries_given", "exact_canaries_found", "contamination")}
                      | {"canary_objects": len(final_public["canary_objects"]), "reserved_paths": len(final_public["reserved_paths"]),
                         "prefix_mentions": final_public["prefix_mentions"]},
            "private_positive_control": {"exact_canaries_given": final_private["exact_canaries_given"],
                                         "exact_canaries_found": final_private["exact_canaries_found"],
                                         "canary_objects": len(final_private["canary_objects"]),
                                         "reserved_paths": len(final_private["reserved_paths"]),
                                         "reserved_log_commits": final_private["reserved_log_commits"],
                                         "reserved_root_commits": final_private["reserved_root_commits"]},
        },
        "criteria": criteria,
        "criteria_all_met": all(criteria.values()),
    }
    os.makedirs(os.path.dirname(os.path.abspath(a.summary)), exist_ok=True)
    with open(a.summary, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
        f.write("\n")
    print(json.dumps({"metrics": summary["metrics"], "criteria": criteria}, indent=2))


if __name__ == "__main__":
    main()
