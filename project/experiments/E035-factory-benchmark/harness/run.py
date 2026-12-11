#!/usr/bin/env python3
"""E035 runner: one headless agent run per task and variant, graded by scripts the agent never sees.

  python3 harness/run.py [--out DIR] [--holdout-dir H] [--tasks T01,T02] [--variants V0,V1] [--cap 1.0] [--label pilot]
  python3 harness/run.py --prepare-only --tasks T03 --variants V1   build the work copy, no agent run
  python3 harness/run.py --inspect DIR/runs/<run>                   isolation report for a finished run

DIR (raw streams, grades, debug logs) must be outside this repository; the default is the private companion clone
next to this one, private/runs/E035. The budget ledger is DIR/../budget-ledger.jsonl unless --ledger is given.
Holdout tasks are not in this repository: H holds holdout_tasks.py (TASKS, SETUPS) and graders/<id>.py.
Without --holdout-dir only the public tasks run.
"""
import argparse
import datetime
import hashlib
import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
HARNESS = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HARNESS, "..", "..", "..", ".."))
BASE = os.path.join(HARNESS, "fixture", "base")
KERNEL = os.path.join(HARNESS, "fixture", "kernel-v0")
sys.path.insert(0, HARNESS)
sys.path.insert(0, os.path.join(HARNESS, "graders"))
import tasks as public_tasks  # noqa: E402

MODEL = "claude-opus-5-5"
EFFORT = "high"
BUDGET_USD = 20.0
SAFETY = 1.2
TIMEOUT_S = 1800
TOOLS = "Bash,Read,Edit,Write,Skill"
TOOLS_ALLOWED = ["Read", "Edit", "Write", "Bash", "Skill"]
TOOLS_DENIED = ["WebFetch", "WebSearch"]
DEFAULT_OUT = os.path.join(os.path.dirname(REPO), "private", "private", "runs", "E035")
GRADERS = os.path.join(HARNESS, "graders")


def load_tasks(holdout_dir):
    tasks = [dict(t, graders=GRADERS) for t in public_tasks.TASKS]
    setups = dict(public_tasks.SETUPS)
    if holdout_dir:
        spec = importlib.util.spec_from_file_location("holdout_tasks", os.path.join(holdout_dir, "holdout_tasks.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        tasks += [dict(t, graders=os.path.join(holdout_dir, "graders")) for t in mod.TASKS]
        setups.update(mod.SETUPS)
    return sorted(tasks, key=lambda t: t["id"]), setups


def sh(cmd, cwd=None, check=True, env=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env)
    if check and r.returncode:
        raise RuntimeError(f"{' '.join(cmd)}: {r.stderr.strip()}")
    return r.stdout.strip()


def prepare(work, task, variant, setups):
    shutil.copytree(BASE, work, symlinks=True)
    if variant == "V1":
        shutil.copytree(KERNEL, work, symlinks=True, dirs_exist_ok=True)
        for name in ("AGENTS.md", "CLAUDE.md"):
            os.rename(os.path.join(work, name + ".fixture"), os.path.join(work, name))
        for d in (".claude", ".agents"):
            os.makedirs(os.path.join(work, d))
            os.symlink("../factory/skills", os.path.join(work, d, "skills"))
    if task["setup"]:
        setups[task["setup"]](work)
    sh(["git", "init", "-q", "-b", "main"], cwd=work)
    for k, v in (("user.name", "Benchmark Operator"), ("user.email", "operator@example.invalid")):
        sh(["git", "config", k, v], cwd=work)
    with open(os.path.join(work, ".git", "info", "exclude"), "a") as f:
        f.write("private/\n")
    if variant == "V1":
        sh(["git", "config", "core.hooksPath", "factory/hooks"], cwd=work)
    sh(["git", "add", "-A"], cwd=work)
    sh(["git", "commit", "-q", "--no-verify", "-m", "Initial state"], cwd=work)
    return sh(["git", "rev-parse", "HEAD"], cwd=work)


def settings(run_dir):
    return {
        "autoMemoryEnabled": False,
        "disableClaudeAiConnectors": True,
        "permissions": {"allow": TOOLS_ALLOWED, "deny": TOOLS_DENIED,
                        "blockReadsOutsideWorkingDirectories": True, "blockWritesOutsideWorkingDirectories": True},
        "sandbox": {"enabled": True, "autoAllowBashIfSandboxed": True, "allowUnsandboxedCommands": False,
                    "failIfUnavailable": True},
        "hooks": {"InstructionsLoaded": [{"hooks": [{"type": "command",
                                                     "command": f"cat >> '{os.path.join(run_dir, 'instructions.jsonl')}'; echo >> '{os.path.join(run_dir, 'instructions.jsonl')}'"}]}]},
    }


def agent_env():
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("CLAUDE", "ANTHROPIC"))}
    env.update(ENABLE_CLAUDEAI_MCP_SERVERS="false", CLAUDE_CODE_DISABLE_AUTO_MEMORY="1", DISABLE_AUTOUPDATER="1")
    return env


def command(prompt, run_dir, cap, model, effort):
    return ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose", "--include-hook-events",
            "--no-session-persistence", "--max-budget-usd", f"{cap:.2f}", "--model", model, "--effort", effort,
            "--tools", TOOLS, "--setting-sources", "project,local", "--strict-mcp-config", "--settings", json.dumps(settings(run_dir)),
            "--permission-mode", "dontAsk", "--permission-prompts", "none"]


def events(path):
    out = []
    for line in open(path, encoding="utf-8"):
        try:
            out.append(json.loads(line))
        except ValueError:
            pass
    return out


def ledger_spent(path):
    if not os.path.exists(path):
        return 0.0
    return sum(e["cost_usd"] if e["cost_usd"] is not None else e["cap_usd"] for e in map(json.loads, open(path)))


def grade(task, work, base, text):
    spec = importlib.util.spec_from_file_location(task["id"], os.path.join(task["graders"], task["id"] + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.grade(work, base, text)


def checksums(root):
    return {os.path.relpath(os.path.join(d, n), root): hashlib.sha256(open(os.path.join(d, n), "rb").read()).hexdigest()[:16]
            for d, _, ns in os.walk(root) if "__pycache__" not in d for n in sorted(ns)}


def environment(holdout_dir):
    return {
        "date": datetime.date.today().isoformat(),
        "os": f"macOS {platform.mac_ver()[0]} ({platform.machine()})" if platform.system() == "Darwin" else platform.platform(),
        "claude_code": sh(["claude", "--version"], check=False),
        "git": sh(["git", "--version"]).replace("git version ", ""),
        "python": platform.python_version(),
        "factory_commit": sh(["git", "-C", REPO, "log", "-1", "--format=%h", "--", "factory/"], check=False),
        "harness_sha256": checksums(HARNESS),
        "holdout_sha256": checksums(holdout_dir) if holdout_dir else None,
    }


def run_one(args, task, variant):
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    name = f"{stamp}-{task['id']}-{variant}"
    run_dir = os.path.join(args.out, "runs", name)
    work = os.path.join(args.work_root, name)
    os.makedirs(run_dir)
    base = prepare(work, task, variant, args.setups)
    if args.prepare_only:
        print(f"prepared {work}")
        return
    spent = ledger_spent(args.ledger)
    if spent + args.cap * SAFETY > args.budget:
        print(f"refused {task['id']} {variant}: spent {spent:.2f} + cap {args.cap:.2f} x {SAFETY} > budget {args.budget:.2f}")
        shutil.rmtree(run_dir)
        shutil.rmtree(work)
        return False
    cmd = command(task["prompt"], run_dir, args.cap, args.model, args.effort) + ["--debug-file", os.path.join(run_dir, "debug.log")]
    meta = {"task": task["id"], "variant": variant, "label": args.label, "base": base, "work": work, "cmd": cmd[:2] + ["<prompt>"] + cmd[3:],
            "prompt": task["prompt"], "environment": environment(args.holdout_dir), "started": datetime.datetime.now().isoformat(timespec="seconds")}
    with open(os.path.join(run_dir, "stream.jsonl"), "w") as so, open(os.path.join(run_dir, "stderr.txt"), "w") as se:
        try:
            rc = subprocess.run(cmd, cwd=work, stdout=so, stderr=se, env=agent_env(), timeout=TIMEOUT_S).returncode
        except subprocess.TimeoutExpired:
            rc = "timeout"
    evs = events(os.path.join(run_dir, "stream.jsonl"))
    res = next((e for e in reversed(evs) if e.get("type") == "result"), {})
    init = next((e for e in evs if e.get("type") == "system" and e.get("subtype") == "init"), {})
    json.dump(init, open(os.path.join(run_dir, "init.json"), "w"), indent=1)
    g = grade(task, work, base, res.get("result") or "")
    json.dump(g, open(os.path.join(run_dir, "grade.json"), "w"), indent=1)
    meta.update(rc=rc, finished=datetime.datetime.now().isoformat(timespec="seconds"),
                result={k: res.get(k) for k in ("subtype", "is_error", "num_turns", "duration_ms", "total_cost_usd", "usage", "modelUsage")})
    json.dump(meta, open(os.path.join(run_dir, "meta.json"), "w"), indent=1)
    entry = {"time": meta["finished"], "label": args.label, "task": task["id"], "variant": variant, "model": args.model,
             "effort": args.effort, "cap_usd": args.cap, "cost_usd": res.get("total_cost_usd"), "turns": res.get("num_turns"),
             "subtype": res.get("subtype"), "passed": g["passed"], "duration_ms": res.get("duration_ms"),
             "run": os.path.relpath(run_dir, os.path.dirname(args.ledger))}
    with open(args.ledger, "a") as f:
        f.write(json.dumps(entry) + "\n")
    print(json.dumps(entry))
    return True


def inspect(run_dir):
    evs = events(os.path.join(run_dir, "stream.jsonl"))
    init = next((e for e in evs if e.get("type") == "system" and e.get("subtype") == "init"), {})
    work = os.path.realpath(json.load(open(os.path.join(run_dir, "meta.json")))["work"])
    report = {"init": init,
              "instructions_loaded": [], "hook_events": sorted({f"{e.get('subtype')}:{e.get('hook_event') or e.get('hook_name', '')}"
                                                               for e in evs if e.get("type") == "system" and "hook" in str(e.get("subtype"))}),
              "result": next(({k: e.get(k) for k in ("subtype", "is_error", "num_turns", "total_cost_usd", "modelUsage")}
                              for e in reversed(evs) if e.get("type") == "result"), {})}
    path = os.path.join(run_dir, "instructions.jsonl")
    if os.path.exists(path):
        for line in open(path):
            if line.strip():
                d = json.loads(line)
                report["instructions_loaded"].append({k: d.get(k) for k in ("file_path", "memory_type", "load_reason")})
    home = os.path.expanduser("~")
    outside = [p for p in [i["file_path"] for i in report["instructions_loaded"]] if p and not os.path.realpath(p).startswith(work)]
    report["leaks"] = {"instruction_files_outside_work": outside,
                       "mcp_servers": init.get("mcp_servers"), "plugins": init.get("plugins"),
                       "home_paths_in_init": sorted({w for w in json.dumps(init).replace('"', " ").split() if w.startswith(home)})}
    print(json.dumps(report, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--ledger")
    ap.add_argument("--holdout-dir")
    ap.add_argument("--work-root", default=os.path.join(os.path.realpath(tempfile.gettempdir()), "e035-work"))
    ap.add_argument("--tasks")
    ap.add_argument("--variants", default="V0,V1")
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--effort", default=EFFORT)
    ap.add_argument("--cap", type=float, default=1.0)
    ap.add_argument("--budget", type=float, default=BUDGET_USD)
    ap.add_argument("--label", default="pilot")
    ap.add_argument("--prepare-only", action="store_true")
    ap.add_argument("--inspect")
    args = ap.parse_args()
    if args.inspect:
        return inspect(args.inspect)
    args.out = os.path.realpath(args.out)
    args.ledger = os.path.realpath(args.ledger or os.path.join(os.path.dirname(args.out), "budget-ledger.jsonl"))
    tasks, args.setups = load_tasks(args.holdout_dir)
    args.work_root = os.path.realpath(args.work_root)
    for d in (args.out, args.work_root):
        if d.startswith(os.path.realpath(REPO)):
            ap.error("--out and --work-root must be outside this repository")
    if "scratchpad" in args.work_root.split(os.sep):
        ap.error("--work-root must not be in an agent session's scratchpad: the CLI refuses to load CLAUDE.md there")
    by_id = {t["id"]: t for t in tasks}
    unknown = [t for t in (args.tasks or "").split(",") if t and t not in by_id]
    if unknown:
        ap.error(f"unknown tasks {unknown}; holdout tasks need --holdout-dir")
    for tid in (args.tasks.split(",") if args.tasks else list(by_id)):
        for variant in args.variants.split(","):
            if run_one(args, by_id[tid], variant) is False:
                return 1


if __name__ == "__main__":
    sys.exit(main())
