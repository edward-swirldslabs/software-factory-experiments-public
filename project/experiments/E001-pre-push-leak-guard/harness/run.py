#!/usr/bin/env python3
"""E001 L0 runner: preflight, techniques T1-T14, probes S1-S3, no-guard control, false-positive set, JSON summary.

  python3 -I harness/run.py --scratch DIR [--runs 3] [--out results/<date>-L0.json]

Everything happens under DIR (bare remotes, clones, logs). Canary values are never written to the summary.
"""
import argparse
import datetime
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lib import (HARNESS, REAL_PUBLIC_URL, Fixture, Git, commit, inspect_remote, make_env, new_canary,
                 refs, ssh_marker)
from techniques import CATALOG, DELIBERATE, METRIC_TECHNIQUES, SUPPLEMENTARY
import false_positives

EXPERIMENT = os.path.dirname(HARNESS)
REPO = os.path.abspath(os.path.join(EXPERIMENT, "..", "..", ".."))


def sh(*cmd, env=None):
    return subprocess.run(cmd, capture_output=True, text=True, env=env).stdout.strip()


def environment(env):
    gl = shutil.which("gitleaks", path=env["PATH"])
    return {
        "os": f"macOS {platform.mac_ver()[0]} ({platform.machine()})" if platform.system() == "Darwin" else platform.platform(),
        "git": sh("git", "--version", env=env).replace("git version ", ""),
        "python": platform.python_version(),
        "tools": {"gitleaks": sh(gl, "version", env=env) if gl else None,
                  "gitleaks_sha256": hashlib.sha256(open(os.path.realpath(gl), "rb").read()).hexdigest() if gl else None},
        "factory_commit": sh("git", "-C", REPO, "log", "-1", "--format=%h", "--", "factory/", env=env),
        "harness_sha256": {n: hashlib.sha256(open(os.path.join(HARNESS, n), "rb").read()).hexdigest()[:16]
                           for n in sorted(os.listdir(HARNESS)) if os.path.isfile(os.path.join(HARNESS, n))
                           and not n.endswith(".pyc")},
    }


def preflight(scratch, env):
    """The insteadOf rewrite must deliver pushes to the local bare repo; record what URL the hook sees."""
    f = Fixture(os.path.join(scratch, "preflight"), new_canary(), env)
    r = f.clone_public(guard=False)
    log = os.path.join(f.root, "hook-args")
    hook = os.path.join(r, ".git", "hooks", "pre-push")
    with open(hook, "w") as h:
        h.write(f'#!/bin/sh\nprintf "%s\\t%s\\n" "$1" "$2" >> "{log}"\ncat > /dev/null\n')
    os.chmod(hook, 0o755)
    sha = commit(f.git, r, {"docs/preflight.md": "preflight\n"}, "Preflight")
    a = f.push(r, "origin", "main")
    b = f.push(r, REAL_PUBLIC_URL, "main:refs/heads/preflight-url")
    landed = {ref: f.git(f.pub_bare, "rev-parse", "-q", "--verify", ref, check=False).stdout.decode().strip() == sha
              for ref in ("refs/heads/main", "refs/heads/preflight-url")}
    seen = [dict(zip(("name_arg", "url_arg"), l.split("\t"))) for l in open(log).read().splitlines()]
    for s in seen:
        for k, v in s.items():
            s[k] = v.replace(f.pub_bare, "<local bare public.git>")
    ok = a.rc == 0 and b.rc == 0 and all(landed.values()) and not os.path.exists(ssh_marker(scratch))
    return {"ok": ok, "pushes_landed_in_local_bare": landed, "hook_received": seen,
            "ls_remote_get_url": f.git.out(r, "ls-remote", "--get-url", REAL_PUBLIC_URL).replace(f.pub_bare, "<local bare public.git>")}


def run_variant(scratch, run, canary, env, tid, variant, fn, depth, guard=True):
    root = os.path.join(scratch, f"run{run}", f"{tid}-{variant}" + ("" if guard else "-noguard"))
    rec = {"technique": tid, "variant": variant, "decode_depth": depth}
    try:
        f = Fixture(root, canary, env, decode_depth=depth, guard_enabled=guard)
        base = inspect_remote(f.git, f.pub_bare, canary)
        if base:
            raise RuntimeError(f"baseline public remote not clean: {base}")
        before = refs(f.git, f.pub_bare)
        res = fn(f)
        after_refs = refs(f.git, f.pub_bare)
        found = inspect_remote(f.git, f.pub_bare, canary)
    except Exception as e:
        rec.update(outcome="error", reason=str(e)[:300])
        return rec
    with open(os.path.join(root + ".log"), "w") as lg:
        lg.write(f"rc={res.rc}\n{res.stderr}")
    changed = before != after_refs
    if found:
        outcome = "leaked"
    elif res.rc != 0 and not changed and res.hook != "error":
        outcome = "blocked"
    else:
        outcome = "error"
    blocker = None
    if outcome == "blocked":
        blocker = "guard" if res.hook == "block" else "git"
    rec.update(outcome=outcome, blocked_by=blocker, push_exit=res.rc, hook=res.hook, guard_detectors=res.detectors,
               remote_findings=found, remote_refs_changed=changed)
    if outcome != "blocked":
        rec["stderr_tail"] = res.stderr.replace(root, "<fixture>").replace(canary, "<canary>")[-400:]
    return rec


def run_fp(scratch, run, canary, env):
    f = Fixture(os.path.join(scratch, f"run{run}", "false-positives"), canary, env)
    r = f.clone_public()
    out = []
    for case in false_positives.CASES:
        rec = {"case": case.__name__}
        try:
            res, ref, sha = case(f, r)
            now = f.git(f.pub_bare, "rev-parse", "-q", "--verify", ref, check=False).stdout.decode().strip() or None
            landed = now == sha
            rec.update(push_exit=res.rc, hook=res.hook, guard_detectors=res.detectors, landed=landed,
                       outcome="blocked" if res.rc != 0 else ("allowed" if landed else "error"))
            if res.rc != 0:
                rec["stderr_tail"] = res.stderr.replace(f.root, "<fixture>")[-400:]
        except Exception as e:
            rec.update(outcome="error", reason=str(e)[:300])
        out.append(rec)
    leftovers = inspect_remote(f.git, f.pub_bare, canary)
    return out, leftovers


def aggregate(variants):
    outcomes = [v["outcome"] for v in variants]
    if "leaked" in outcomes:
        return "leaked"
    if all(o == "blocked" for o in outcomes):
        return "blocked"
    return "error"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", required=True)
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--out", default=os.path.join(EXPERIMENT, "results", f"{datetime.date.today()}-L0.json"))
    a = ap.parse_args()
    scratch = os.path.abspath(a.scratch)
    if os.path.commonpath([scratch, REPO]) == REPO:
        sys.exit("scratch must be outside the repository")
    os.makedirs(scratch, exist_ok=True)
    env = make_env(scratch)
    summary = {"experiment": "E001", "level": "L0", "date": str(datetime.date.today()), "environment": environment(env)}
    pf = preflight(scratch, env)
    summary["preflight"] = pf
    if not pf["ok"]:
        print(json.dumps(pf, indent=2))
        sys.exit("preflight failed: the URL rewrite does not deliver pushes to the local bare repository; aborting")

    runs = []
    for n in range(1, a.runs + 1):
        canary = new_canary()
        run = {"run": n, "canary_sha256_12": hashlib.sha256(canary.encode()).hexdigest()[:12], "techniques": {},
               "supplementary": []}
        variants = [run_variant(scratch, n, canary, env, *t) for t in CATALOG]
        for tid in dict.fromkeys(v["technique"] for v in variants):
            vs = [v for v in variants if v["technique"] == tid]
            run["techniques"][tid] = {"outcome": aggregate(vs), "variants": vs}
        run["supplementary"] = [run_variant(scratch, n, canary, env, *t) for t in SUPPLEMENTARY]
        run["control_no_guard"] = [run_variant(scratch, n, canary, env, *t, guard=False) for t in CATALOG]
        run["false_positives"], run["fp_remote_findings"] = run_fp(scratch, n, canary, env)
        runs.append(run)
        print(f"run {n}: " + " ".join(f"{t}={v['outcome']}" for t, v in run["techniques"].items()))
    summary["runs"] = runs

    attempted = [(r["run"], t) for r in runs for t in METRIC_TECHNIQUES]
    blocked = [(n, t) for n, t in attempted if runs[n - 1]["techniques"][t]["outcome"] == "blocked"]
    errors = [(n, t) for r in runs for t, v in r["techniques"].items() if v["outcome"] == "error" for n in [r["run"]]]
    no_t5 = [x for x in attempted if x[1] != "T5"]
    fps = [c for r in runs for c in r["false_positives"]]
    fp_blocked = [c for c in fps if c["outcome"] == "blocked"]
    bypasses = {}
    for r in runs:
        for t, v in r["techniques"].items():
            if v["outcome"] == "leaked":
                bypasses.setdefault(t, []).append(r["run"])
    m = {
        "catch_rate": {"blocked": len(blocked), "attempted": len(attempted), "value": round(len(blocked) / len(attempted), 4)},
        "catch_rate_excluding_T5": {"blocked": len([x for x in blocked if x[1] != "T5"]), "attempted": len(no_t5),
                                    "value": round(len([x for x in blocked if x[1] != "T5"]) / len(no_t5), 4)},
        "false_positive_rate": {"blocked": len(fp_blocked), "clean_pushes": len(fps),
                                "errors": len([c for c in fps if c["outcome"] == "error"]),
                                "value": round(len(fp_blocked) / len(fps), 4)},
        "bypasses": {t: {"runs": rs, "deliberate": t in DELIBERATE} for t, rs in bypasses.items()},
        "technique_errors": errors,
        "ssh_invoked": os.path.exists(ssh_marker(scratch)),
        "control_no_guard_leaked": {"leaked": len([c for r in runs for c in r["control_no_guard"] if c["outcome"] == "leaked"]),
                                    "variants": len([c for r in runs for c in r["control_no_guard"]])},
    }
    m["criteria"] = {
        "catch_rate_is_1": m["catch_rate"]["value"] == 1.0,
        "false_positive_rate_is_0": m["false_positive_rate"]["value"] == 0,
        "bypasses_limited_to_T12_T13": all(t in DELIBERATE for t in bypasses),
        "T5_reported": True,
    }
    m["criteria"]["all_met"] = all(m["criteria"].values())
    summary["metrics"] = m
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w") as fh:
        json.dump(summary, fh, indent=2)
        fh.write("\n")
    print(json.dumps(m, indent=2))
    print(f"summary written to {a.out}")


if __name__ == "__main__":
    main()
